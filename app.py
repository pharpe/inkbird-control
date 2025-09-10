#!/usr/bin/env python3
"""
INKBIRD Monitor - Docker Web Application
Real-time monitoring and control for INKBIRD ISC-027BW
"""

import os
import json
import sqlite3
import threading
import time
from datetime import datetime, timedelta
from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
import tinytuya

# Configuration from environment variables
INKBIRD_IP = os.getenv('INKBIRD_IP', '192.168.1.170')
DEVICE_ID = os.getenv('DEVICE_ID', 'ebe68bf20a45e83945l5q6')
LOCAL_KEY = os.getenv('LOCAL_KEY', 'MiPEx}<M:Zj@8<X!')
PROTOCOL_VERSION = float(os.getenv('PROTOCOL_VERSION', '3.4'))
DATA_LOG_INTERVAL = int(os.getenv('DATA_LOG_INTERVAL', '30'))  # seconds
DATABASE_PATH = '/app/data/inkbird.db'

# Flask app setup
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'inkbird-secret-key-change-me')
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='eventlet')

# Global variables for device state
current_data = {}
device_connected = False
last_update = None

class INKBIRDController:
    """Controller for INKBIRD device communication"""
    
    def __init__(self, device_id, ip, local_key, version):
        self.device_id = device_id
        self.ip = ip
        self.local_key = local_key
        self.version = version
        self.device = None
        self.connected = False
        self.last_error = None
        
    def connect(self):
        """Connect to the INKBIRD device"""
        try:
            self.device = tinytuya.Device(
                dev_id=self.device_id,
                address=self.ip,
                local_key=self.local_key,
                version=self.version
            )
            self.device.set_socketTimeout(10)
            
            # Test connection
            status = self.device.status()
            if isinstance(status, dict) and 'Error' not in status:
                self.connected = True
                self.last_error = None
                return True
            else:
                self.connected = False
                self.last_error = f"Device error: {status}"
                return False
                
        except Exception as e:
            self.connected = False
            self.last_error = f"Connection error: {e}"
            return False
    
    def get_status(self):
        """Get current device status"""
        if not self.connected and not self.connect():
            return None
            
        try:
            status = self.device.status()
            if isinstance(status, dict) and 'dps' in status:
                return status['dps']
            else:
                self.connected = False
                return None
        except Exception as e:
            self.connected = False
            self.last_error = f"Status error: {e}"
            return None
    
    def send_command(self, dps_id, value):
        """Send command to device"""
        if not self.connected and not self.connect():
            return False
            
        try:
            result = self.device.set_value(dps_id, value)
            return result
        except Exception as e:
            self.connected = False
            self.last_error = f"Command error: {e}"
            return False

def init_database():
    """Initialize SQLite database"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS temperature_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            raw_data TEXT,
            processed_data TEXT,
            dps_108 INTEGER,
            dps_120 BOOLEAN,
            device_connected BOOLEAN,
            notes TEXT
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS device_commands (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            dps_id INTEGER,
            command_value TEXT,
            result TEXT,
            success BOOLEAN
        )
    ''')
    
    conn.commit()
    conn.close()

def log_data(data, connected):
    """Log data to database"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO temperature_logs 
        (raw_data, processed_data, dps_108, dps_120, device_connected)
        VALUES (?, ?, ?, ?, ?)
    ''', (
        json.dumps(data) if data else None,
        json.dumps(current_data),
        data.get('108') if data else None,
        data.get('120') if data else None,
        connected
    ))
    
    conn.commit()
    conn.close()

def data_collection_thread():
    """Background thread for continuous data collection"""
    global current_data, device_connected, last_update
    
    controller = INKBIRDController(DEVICE_ID, INKBIRD_IP, LOCAL_KEY, PROTOCOL_VERSION)
    
    while True:
        try:
            # Get device status
            status = controller.get_status()
            device_connected = controller.connected
            
            if status:
                current_data = {
                    'timestamp': datetime.now().isoformat(),
                    'dps': status,
                    'connected': True,
                    'error': None
                }
                last_update = datetime.now()
            else:
                current_data = {
                    'timestamp': datetime.now().isoformat(),
                    'dps': {},
                    'connected': False,
                    'error': controller.last_error
                }
            
            # Log to database
            log_data(status, device_connected)
            
            # Emit to web clients
            socketio.emit('data_update', current_data, namespace='/')
            
        except Exception as e:
            print(f"Data collection error: {e}")
            current_data = {
                'timestamp': datetime.now().isoformat(),
                'dps': {},
                'connected': False,
                'error': str(e)
            }
        
        time.sleep(DATA_LOG_INTERVAL)

# Flask routes
@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('dashboard.html')

@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'device_connected': device_connected,
        'last_update': last_update.isoformat() if last_update else None,
        'uptime': time.time()
    })

@app.route('/api/status')
def api_status():
    """Get current device status"""
    return jsonify(current_data)

@app.route('/api/history')
def api_history():
    """Get historical data"""
    hours = request.args.get('hours', 24, type=int)
    since = datetime.now() - timedelta(hours=hours)
    
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT timestamp, raw_data, device_connected 
        FROM temperature_logs 
        WHERE timestamp > ? 
        ORDER BY timestamp DESC
        LIMIT 1000
    ''', (since,))
    
    rows = cursor.fetchall()
    conn.close()
    
    history = []
    for row in rows:
        try:
            data = json.loads(row[1]) if row[1] else {}
            history.append({
                'timestamp': row[0],
                'data': data,
                'connected': row[2]
            })
        except:
            continue
    
    return jsonify(history)

@app.route('/api/command', methods=['POST'])
def api_command():
    """Send command to device"""
    data = request.get_json()
    dps_id = data.get('dps_id')
    value = data.get('value')
    
    if not dps_id or value is None:
        return jsonify({'error': 'Missing dps_id or value'}), 400
    
    controller = INKBIRDController(DEVICE_ID, INKBIRD_IP, LOCAL_KEY, PROTOCOL_VERSION)
    result = controller.send_command(dps_id, value)
    
    # Log command
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO device_commands (dps_id, command_value, result, success)
        VALUES (?, ?, ?, ?)
    ''', (dps_id, str(value), str(result), bool(result)))
    conn.commit()
    conn.close()
    
    return jsonify({
        'success': bool(result),
        'result': result,
        'error': controller.last_error if not result else None
    })

# SocketIO events
@socketio.on('connect')
def on_connect():
    """Handle client connection"""
    emit('data_update', current_data)

if __name__ == '__main__':
    print("🚀 Starting INKBIRD Monitor...")
    print(f"   Device ID: {DEVICE_ID}")
    print(f"   Device IP: {INKBIRD_IP}")
    print(f"   Data Interval: {DATA_LOG_INTERVAL}s")
    
    # Initialize database
    os.makedirs('/app/data', exist_ok=True)
    init_database()
    
    # Start data collection thread
    data_thread = threading.Thread(target=data_collection_thread, daemon=True)
    data_thread.start()
    
    # Start Flask app
    socketio.run(app, host='0.0.0.0', port=5000, debug=False)