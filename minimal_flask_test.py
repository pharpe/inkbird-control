#!/usr/bin/env python3
"""
Minimal Flask app to test INKBIRD device - debug version
"""

from flask import Flask, jsonify
import tinytuya
import json
import traceback
from datetime import datetime

app = Flask(__name__)

# Device configuration - copied exactly from working test
INKBIRD_IP = "192.168.1.170"
DEVICE_ID = "ebe68bf20a45e83945l5q6"
LOCAL_KEY = "MiPEx}<M:Zj@8<X!"
PROTOCOL_VERSION = 3.4

@app.route('/')
def home():
    return """
    <h1>INKBIRD Test Dashboard</h1>
    <p><a href="/api/status">Test Device Status</a></p>
    <p><a href="/api/debug">Debug Info</a></p>
    <p><a href="/health">Health Check</a></p>
    """

@app.route('/api/debug')
def debug():
    """Debug endpoint to see what's happening"""
    debug_info = {
        'tinytuya_version': tinytuya.__version__,
        'device_config': {
            'device_id': DEVICE_ID,
            'ip': INKBIRD_IP,
            'protocol_version': PROTOCOL_VERSION,
            'local_key_length': len(LOCAL_KEY)
        }
    }
    
    try:
        # Try creating device
        device = tinytuya.Device(
            dev_id=DEVICE_ID,
            address=INKBIRD_IP,
            local_key=LOCAL_KEY,
            version=PROTOCOL_VERSION
        )
        debug_info['device_creation'] = 'SUCCESS'
        
        # Try setting timeout
        device.set_socketTimeout(10)
        debug_info['timeout_set'] = 'SUCCESS'
        
        # Try getting status
        result = device.status()
        debug_info['status_call'] = 'SUCCESS'
        debug_info['status_result'] = result
        
    except Exception as e:
        debug_info['error'] = {
            'message': str(e),
            'type': str(type(e)),
            'traceback': traceback.format_exc()
        }
    
    return jsonify(debug_info)

@app.route('/api/status')
def api_status():
    """Get current device status with detailed error handling"""
    try:
        # Create device exactly as in working test
        device = tinytuya.Device(
            dev_id=DEVICE_ID,
            address=INKBIRD_IP, 
            local_key=LOCAL_KEY,
            version=PROTOCOL_VERSION
        )
        device.set_socketTimeout(10)
        
        # Get status
        result = device.status()
        
        # Process result
        if result and isinstance(result, dict) and 'dps' in result:
            return jsonify({
                'success': True,
                'timestamp': datetime.now().isoformat(),
                'dps': result['dps'],
                'raw_result': result
            })
        else:
            return jsonify({
                'success': False,
                'error': f"Unexpected result format: {result}",
                'result_type': str(type(result))
            })
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'error_type': str(type(e)),
            'traceback': traceback.format_exc()
        })

@app.route('/health')
def health():
    return jsonify({'status': 'healthy'})

if __name__ == '__main__':
    print("🚀 Starting Minimal INKBIRD Flask Test")
    print(f"Device ID: {DEVICE_ID}")
    print(f"Device IP: {INKBIRD_IP}")
    print(f"TinyTuya Version: {tinytuya.__version__}")
    app.run(host='0.0.0.0', port=5001, debug=True)