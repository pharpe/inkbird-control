#!/usr/bin/env python3
"""
INKBIRD Monitor - Production Docker Application
Web dashboard for INKBIRD ISC-027BW BBQ smoker controller
"""

import os
import sqlite3
import threading
import time
from datetime import datetime, timedelta
from flask import Flask, render_template_string, jsonify, request
import tinytuya

# Configuration from environment variables
INKBIRD_IP = os.getenv('INKBIRD_IP', '192.168.1.170')
DEVICE_ID = os.getenv('DEVICE_ID', 'ebe68bf20a45e83945l5q6')
LOCAL_KEY = os.getenv('LOCAL_KEY', 'MiPEx}<M:Zj@8<X!')
PROTOCOL_VERSION = float(os.getenv('PROTOCOL_VERSION', '3.4'))
DATA_LOG_INTERVAL = int(os.getenv('DATA_LOG_INTERVAL', '60'))  # seconds
DATABASE_PATH = os.getenv('DATABASE_PATH', './data/inkbird.db')

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'inkbird-secret-key')

# Global variables
current_data = {'timestamp': None, 'dps': {}, 'connected': False}
data_lock = threading.Lock()

def get_device():
    """Create device instance"""
    device = tinytuya.Device(
        dev_id=DEVICE_ID, 
        address=INKBIRD_IP, 
        local_key=LOCAL_KEY, 
        version=PROTOCOL_VERSION
    )
    device.set_socketTimeout(10)
    return device

def decode_alarms(alarm_value):
    """Decode alarm bitmap with proper sensor labels"""
    alarms = [
        "Dome High Temp", "Probe 1 High Temp", "Probe 2 High Temp", "Probe 3 High Temp",
        "Dome Low Temp", "Probe 1 Low Temp", "Probe 2 Low Temp", "Probe 3 Low Temp",
        "Dome Sensor Lost", "Probe 1 Lost", "Probe 2 Lost", "Probe 3 Lost",
        "Internal High Temp", "Grill Open"
    ]
    return [alarms[i] for i in range(14) if alarm_value & (1 << i)]

def parse_temperature_data(temp_string):
    """Parse DPS 101 temperature string into individual readings"""
    if not temp_string or temp_string == "":
        return {}
    
    try:
        # Expected format: "225.5,165.2,--,185.0" (Dome, Probe1, Probe2, Probe3)
        temps = str(temp_string).split(',')
        
        readings = {}
        labels = ['Dome Temp', 'Probe 1', 'Probe 2', 'Probe 3']
        
        for i, temp in enumerate(temps[:4]):  # Only take first 4 readings
            if i < len(labels):
                temp_clean = temp.strip()
                if temp_clean and temp_clean != '--' and temp_clean != 'null':
                    try:
                        readings[labels[i]] = float(temp_clean)
                    except ValueError:
                        readings[labels[i]] = temp_clean  # Keep as string if not numeric
                else:
                    readings[labels[i]] = "Not Connected"
        
        return readings
    except Exception:
        return {"Raw Data": temp_string}

def init_database():
    """Initialize SQLite database"""
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS device_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            dps_108 INTEGER,
            dps_120 BOOLEAN,
            connected BOOLEAN,
            raw_data TEXT
        )
    ''')
    conn.commit()
    conn.close()

def log_data(dps_data, connected):
    """Log data to database"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO device_logs (dps_108, dps_120, connected, raw_data)
            VALUES (?, ?, ?, ?)
        ''', (
            dps_data.get('108'),
            dps_data.get('120'),
            connected,
            str(dps_data)
        ))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Database error: {e}")

def data_collection_thread():
    """Background data collection"""
    global current_data
    
    while True:
        try:
            device = get_device()
            result = device.status()
            
            if result and 'dps' in result:
                # Parse temperature data if available
                temperatures = {}
                if '101' in result['dps']:
                    temperatures = parse_temperature_data(result['dps']['101'])
                
                with data_lock:
                    current_data = {
                        'timestamp': datetime.now().isoformat(),
                        'dps': result['dps'],
                        'temperatures': temperatures,
                        'connected': True,
                        'alarms': decode_alarms(result['dps'].get('108', 0)),
                        'fan_control': result['dps'].get('120', False)
                    }
                log_data(result['dps'], True)
            else:
                with data_lock:
                    current_data = {
                        'timestamp': datetime.now().isoformat(),
                        'dps': {},
                        'connected': False,
                        'alarms': []
                    }
                log_data({}, False)
                
        except Exception as e:
            print(f"Data collection error: {e}")
            with data_lock:
                current_data = {
                    'timestamp': datetime.now().isoformat(),
                    'dps': {},
                    'connected': False,
                    'alarms': [],
                    'error': str(e)
                }
        
        time.sleep(DATA_LOG_INTERVAL)

@app.route('/')
def dashboard():
    """Main dashboard"""
    return render_template_string('''
<!DOCTYPE html>
<html>
<head>
    <title>INKBIRD Monitor</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body { 
            font-family: Arial, sans-serif; 
            margin: 0; padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white; min-height: 100vh;
        }
        .container { 
            max-width: 1000px; margin: 0 auto;
            background: rgba(255,255,255,0.1);
            padding: 30px; border-radius: 15px;
            backdrop-filter: blur(10px);
        }
        .card { 
            background: rgba(0,0,0,0.2); 
            padding: 20px; margin: 20px 0; 
            border-radius: 10px;
            border: 1px solid rgba(255,255,255,0.2);
        }
        .metric { 
            display: flex; justify-content: space-between; 
            margin: 15px 0; padding: 15px;
            background: rgba(255,255,255,0.1);
            border-radius: 8px; font-size: 1.1em;
        }
        .btn { 
            padding: 12px 25px; margin: 10px; 
            border: none; border-radius: 8px; 
            cursor: pointer; background: #2196F3;
            color: white; font-weight: bold;
            transition: all 0.3s ease;
        }
        .btn:hover { background: #1976D2; transform: translateY(-2px); }
        .alarm { color: #ffcdd2; margin: 8px 0; }
        .status-ok { color: #4CAF50; }
        .status-error { color: #f44336; }
        h1 { text-align: center; font-size: 2.5em; margin-bottom: 10px; 
             text-shadow: 2px 2px 4px rgba(0,0,0,0.3); }
        h2 { color: #fff; border-bottom: 2px solid rgba(255,255,255,0.3); 
             padding-bottom: 10px; }
        .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); 
                gap: 20px; }
        .log-container { max-height: 300px; overflow-y: auto; 
                        background: rgba(0,0,0,0.3); padding: 15px; 
                        border-radius: 8px; font-family: monospace; }
        .chart-container { height: 200px; background: rgba(255,255,255,0.1); 
                          border-radius: 8px; padding: 20px; margin: 20px 0; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🔥 INKBIRD Monitor</h1>
        <div style="text-align: center; margin-bottom: 30px;">
            <span id="connection-status" class="status-error">Connecting...</span>
        </div>
        
        <div class="grid">
            <div class="card">
                <h2>📊 Device Status</h2>
                <div id="device-metrics">Loading...</div>
                <button class="btn" onclick="refreshData()">🔄 Refresh Data</button>
            </div>
            
            <div class="card">
                <h2>🎛️ Device Control</h2>
                <div id="control-info">DPS 120: Unknown</div>
                <button class="btn" onclick="toggleControl()">🔀 Toggle DPS 120</button>
                <div id="command-result" style="margin-top: 15px;"></div>
            </div>
        </div>
        
        <div class="card">
            <h2>🚨 Alarm Status</h2>
            <div id="alarm-display">Loading...</div>
        </div>
        
        <div class="card">
            <h2>📈 Data Trend (Last 24 Hours)</h2>
            <div class="chart-container">
                <div id="chart-placeholder" style="text-align: center; line-height: 160px; opacity: 0.7;">
                    📊 Chart will appear here when more data is collected
                </div>
            </div>
        </div>
        
        <div class="card">
            <h2>📋 System Log</h2>
            <div class="log-container" id="system-log">
                <div style="color: #4CAF50;">System initialized</div>
            </div>
        </div>
    </div>
    
    <script>
        let currentData = {};
        
        function addLog(message, isError = false) {
            const log = document.getElementById('system-log');
            const entry = document.createElement('div');
            entry.style.color = isError ? '#ffcdd2' : '#e8f5e8';
            entry.style.margin = '5px 0';
            entry.innerHTML = new Date().toLocaleTimeString() + ' - ' + message;
            log.insertBefore(entry, log.firstChild);
            
            while (log.children.length > 30) {
                log.removeChild(log.lastChild);
            }
        }
        
        async function refreshData() {
            try {
                const response = await fetch('/api/status');
                const data = await response.json();
                currentData = data;
                updateDisplay(data);
                addLog('Data refreshed successfully');
            } catch (error) {
                addLog('Failed to refresh data: ' + error, true);
            }
        }
        
        function updateDisplay(data) {
            // Connection status
            const statusEl = document.getElementById('connection-status');
            if (data.connected) {
                statusEl.textContent = '✅ Device Connected';
                statusEl.className = 'status-ok';
            } else {
                statusEl.textContent = '❌ Device Disconnected';
                statusEl.className = 'status-error';
            }
            
            // Device metrics
            const metricsEl = document.getElementById('device-metrics');
            if (data.connected && data.dps) {
                metricsEl.innerHTML = `
                    <div class="metric">
                        <span>Last Update:</span>
                        <span>${new Date(data.timestamp).toLocaleString()}</span>
                    </div>
                    <div class="metric">
                        <span>DPS 108 (Alarms):</span>
                        <span>${data.dps['108'] || 'N/A'}</span>
                    </div>
                    <div class="metric">
                        <span>DPS 120 (Control):</span>
                        <span class="status-ok">${data.dps['120'] !== undefined ? data.dps['120'] : 'N/A'}</span>
                    </div>
                `;
            } else {
                metricsEl.innerHTML = '<div class="status-error">No device data available</div>';
            }
            
            // Control info
            document.getElementById('control-info').textContent = 
                `DPS 120: ${data.dps && data.dps['120'] !== undefined ? data.dps['120'] : 'Unknown'}`;
            
            // Alarms
            const alarmEl = document.getElementById('alarm-display');
            if (data.alarms && data.alarms.length > 0) {
                alarmEl.innerHTML = data.alarms.map(alarm => 
                    `<div class="alarm">⚠️ ${alarm}</div>`
                ).join('');
            } else {
                alarmEl.innerHTML = '<div class="status-ok">✅ No active alarms</div>';
            }
        }
        
        async function toggleControl() {
            try {
                const current = currentData.dps && currentData.dps['120'];
                const newValue = !current;
                
                const response = await fetch('/api/control', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({dps: 120, value: newValue})
                });
                
                const result = await response.json();
                const resultEl = document.getElementById('command-result');
                
                if (result.success) {
                    resultEl.innerHTML = '<div class="status-ok">✅ Command successful</div>';
                    addLog(`DPS 120 toggled to ${newValue}`);
                    setTimeout(refreshData, 2000);
                } else {
                    resultEl.innerHTML = `<div class="status-error">❌ ${result.error}</div>`;
                    addLog('Control command failed: ' + result.error, true);
                }
                
                setTimeout(() => resultEl.innerHTML = '', 5000);
                
            } catch (error) {
                addLog('Control error: ' + error, true);
            }
        }
        
        // Auto-refresh every 60 seconds
        setInterval(refreshData, 60000);
        refreshData(); // Initial load
    </script>
</body>
</html>
    ''')

@app.route('/api/status')
def api_status():
    """Get current device status"""
    with data_lock:
        return jsonify(current_data)

@app.route('/api/control', methods=['POST'])
def api_control():
    """Send control command"""
    try:
        data = request.get_json()
        dps_id = data.get('dps', 120)
        value = data.get('value')
        
        device = get_device()
        result = device.set_value(dps_id, value)
        
        return jsonify({
            'success': True,
            'result': result,
            'dps': dps_id,
            'value': value
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/health')
def health():
    """Health check"""
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})

if __name__ == '__main__':
    print("🚀 INKBIRD Monitor Starting...")
    print(f"Device: {DEVICE_ID} at {INKBIRD_IP}")
    print(f"Data logging interval: {DATA_LOG_INTERVAL}s")
    
    # Initialize database
    init_database()
    
    # Start data collection thread
    data_thread = threading.Thread(target=data_collection_thread, daemon=True)
    data_thread.start()
    
    # Start Flask app
    app.run(host='0.0.0.0', port=5000, debug=False)