#!/usr/bin/env python3
"""
Simple Flask app to test INKBIRD device integration
"""

from flask import Flask, jsonify, render_template_string
import tinytuya
import json
from datetime import datetime

app = Flask(__name__)

# Device configuration
INKBIRD_IP = "192.168.1.170"
DEVICE_ID = "ebe68bf20a45e83945l5q6" 
LOCAL_KEY = "MiPEx}<M:Zj@8<X!"
PROTOCOL_VERSION = 3.4

def get_device():
    """Create device instance"""
    device = tinytuya.Device(DEVICE_ID, INKBIRD_IP, LOCAL_KEY, PROTOCOL_VERSION)
    device.set_socketTimeout(10)
    return device

def decode_alarms(alarm_value):
    """Decode alarm bitmap into readable format"""
    alarms = [
        "Probe 1 High Temp", "Probe 2 High Temp", "Probe 3 High Temp", "Probe 4 High Temp",
        "Probe 1 Low Temp", "Probe 2 Low Temp", "Probe 3 Low Temp", "Probe 4 Low Temp", 
        "Probe 1 Lost", "Probe 2 Lost", "Probe 3 Lost", "Probe 4 Lost",
        "Internal High Temp", "Grill Open"
    ]
    
    active_alarms = []
    for i in range(14):
        if alarm_value & (1 << i):
            active_alarms.append(alarms[i])
    
    return active_alarms

@app.route('/')
def dashboard():
    """Main dashboard"""
    html = """
<!DOCTYPE html>
<html>
<head>
    <title>INKBIRD Monitor</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body { 
            font-family: Arial, sans-serif; 
            margin: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            min-height: 100vh;
        }
        .container { 
            max-width: 800px; 
            margin: 0 auto;
            background: rgba(255,255,255,0.1);
            padding: 20px;
            border-radius: 15px;
            backdrop-filter: blur(10px);
        }
        .card { 
            background: rgba(0,0,0,0.2); 
            padding: 20px; 
            margin: 15px 0; 
            border-radius: 10px;
        }
        .metric { 
            display: flex; 
            justify-content: space-between; 
            margin: 10px 0; 
            padding: 10px;
            background: rgba(255,255,255,0.1);
            border-radius: 5px;
        }
        .btn { 
            padding: 10px 20px; 
            margin: 10px; 
            border: none; 
            border-radius: 5px; 
            cursor: pointer;
            background: #2196F3;
            color: white;
            font-weight: bold;
        }
        .btn:hover { background: #1976D2; }
        .alarm { color: #ffcdd2; }
        .status-ok { color: #4CAF50; }
        .status-error { color: #f44336; }
        h1 { text-align: center; text-shadow: 2px 2px 4px rgba(0,0,0,0.3); }
        h2 { color: #fff; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🔥 INKBIRD Monitor Dashboard</h1>
        
        <div class="card">
            <h2>📊 Device Status</h2>
            <div id="device-status">Loading...</div>
            <button class="btn" onclick="refreshData()">Refresh Data</button>
        </div>
        
        <div class="card">
            <h2>🎛️ Device Control</h2>
            <div id="control-status">DPS 120: Unknown</div>
            <button class="btn" onclick="toggleDevice()">Toggle DPS 120</button>
        </div>
        
        <div class="card">
            <h2>🚨 Alarm Status</h2>
            <div id="alarm-status">Loading...</div>
        </div>
        
        <div class="card">
            <h2>📋 Activity Log</h2>
            <div id="activity-log" style="max-height: 200px; overflow-y: auto; font-family: monospace; font-size: 14px;">
                <div>System started...</div>
            </div>
        </div>
    </div>
    
    <script>
        let currentData = {};
        
        function addLog(message) {
            const log = document.getElementById('activity-log');
            const timestamp = new Date().toLocaleTimeString();
            const entry = document.createElement('div');
            entry.textContent = timestamp + ' - ' + message;
            entry.style.margin = '5px 0';
            log.insertBefore(entry, log.firstChild);
            
            // Keep only last 20 entries
            while (log.children.length > 20) {
                log.removeChild(log.lastChild);
            }
        }
        
        async function refreshData() {
            try {
                const response = await fetch('/api/status');
                const data = await response.json();
                currentData = data;
                updateDisplay(data);
                addLog('Data refreshed');
            } catch (error) {
                addLog('Error refreshing data: ' + error);
            }
        }
        
        function updateDisplay(data) {
            // Device status
            const deviceStatus = document.getElementById('device-status');
            if (data.success) {
                deviceStatus.innerHTML = `
                    <div class="metric">
                        <span>Connection:</span>
                        <span class="status-ok">✅ Connected</span>
                    </div>
                    <div class="metric">
                        <span>DPS 108 (Alarms):</span>
                        <span>${data.dps['108'] || 'N/A'}</span>
                    </div>
                    <div class="metric">
                        <span>DPS 120 (Control):</span>
                        <span>${data.dps['120'] !== undefined ? data.dps['120'].toString() : 'N/A'}</span>
                    </div>
                    <div class="metric">
                        <span>Last Update:</span>
                        <span>${new Date(data.timestamp).toLocaleString()}</span>
                    </div>
                `;
                
                // Control status
                document.getElementById('control-status').textContent = 
                    `DPS 120: ${data.dps['120'] !== undefined ? data.dps['120'].toString() : 'Unknown'}`;
                
                // Alarm status
                const alarmDiv = document.getElementById('alarm-status');
                if (data.alarms && data.alarms.length > 0) {
                    alarmDiv.innerHTML = data.alarms.map(alarm => 
                        `<div class="alarm">⚠️ ${alarm}</div>`
                    ).join('');
                } else {
                    alarmDiv.innerHTML = '<div class="status-ok">✅ No active alarms</div>';
                }
                
            } else {
                deviceStatus.innerHTML = `<div class="status-error">❌ ${data.error}</div>`;
            }
        }
        
        async function toggleDevice() {
            try {
                const currentState = currentData.dps && currentData.dps['120'];
                const newState = !currentState;
                
                const response = await fetch('/api/toggle', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({value: newState})
                });
                
                const result = await response.json();
                
                if (result.success) {
                    addLog(`DPS 120 toggled to ${newState}`);
                    setTimeout(refreshData, 1000); // Refresh after 1 second
                } else {
                    addLog('Toggle failed: ' + result.error);
                }
                
            } catch (error) {
                addLog('Toggle error: ' + error);
            }
        }
        
        // Auto-refresh every 30 seconds
        setInterval(refreshData, 30000);
        
        // Initial load
        refreshData();
    </script>
</body>
</html>
    """
    return html

@app.route('/api/status')
def api_status():
    """Get current device status"""
    try:
        device = get_device()
        result = device.status()
        
        if result and 'dps' in result:
            # Decode alarms if present
            alarms = []
            if '108' in result['dps']:
                alarms = decode_alarms(result['dps']['108'])
            
            return jsonify({
                'success': True,
                'timestamp': datetime.now().isoformat(),
                'dps': result['dps'],
                'alarms': alarms
            })
        else:
            return jsonify({
                'success': False,
                'error': f"Invalid response: {result}"
            })
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/api/toggle', methods=['POST'])
def api_toggle():
    """Toggle DPS 120"""
    try:
        from flask import request
        data = request.get_json()
        new_value = data.get('value', True)
        
        device = get_device()
        result = device.set_value(120, new_value)
        
        return jsonify({
            'success': True,
            'result': result,
            'new_value': new_value
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})

if __name__ == '__main__':
    print("🚀 Starting INKBIRD Flask Test App")
    print(f"Device: {DEVICE_ID} at {INKBIRD_IP}")
    print("Visit: http://localhost:5000")
    
    app.run(host='0.0.0.0', port=5000, debug=True)