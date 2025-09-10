#!/usr/bin/env python3
"""
Network Interception Guide for INKBIRD Local Key Discovery
Practical steps to capture the local key from app traffic
"""

import json
import subprocess
import os
from datetime import datetime

def create_interception_guide():
    """Create step-by-step guide for network traffic interception"""
    
    guide = {
        "title": "INKBIRD Local Key Network Interception Guide",
        "overview": "Since we've exhausted static analysis, we need to capture the local key from live app traffic",
        "current_status": {
            "device_communication": "✅ Working (device responds to Tuya protocol)",
            "device_id": "✅ Confirmed (d8c80ceb0832)",
            "tuya_credentials": "✅ Found (nyfyxycreykp7jp4e593)",
            "missing": "🔑 Tuya Local Key (16-character hex string)"
        },
        
        "methods": [
            {
                "method": "Charles Proxy (Recommended)",
                "difficulty": "Medium",
                "description": "Intercept HTTPS traffic from INKBIRD app",
                "steps": [
                    "1. Install Charles Proxy on your computer",
                    "2. Configure your phone to use Charles as HTTP proxy",
                    "3. Install Charles SSL certificate on your phone",
                    "4. Start recording in Charles",
                    "5. Open INKBIRD app and connect to device",
                    "6. Look for API calls containing 'localKey', 'local_key', or device configuration",
                    "7. The key will be in JSON responses from Tuya servers"
                ],
                "what_to_look_for": [
                    "API calls to *.tuyaeu.com, *.tuyaus.com, *.tuyacn.com",
                    "JSON responses containing device configuration",
                    "Fields named 'localKey', 'local_key', 'deviceKey', or similar",
                    "16-character hex strings in device data"
                ]
            },
            
            {
                "method": "Android ADB Logcat",
                "difficulty": "Easy", 
                "description": "Monitor Android debug logs while app runs",
                "steps": [
                    "1. Enable Developer Options and USB Debugging on your phone",
                    "2. Connect phone to computer via USB",
                    "3. Run: adb logcat | grep -i 'key\\|tuya\\|inkbird'",
                    "4. Open INKBIRD app and connect to device",
                    "5. Watch logs for local key values"
                ],
                "command": "adb logcat | grep -i 'key\\|tuya\\|inkbird\\|localkey'"
            },
            
            {
                "method": "Wireshark Network Capture",
                "difficulty": "Hard",
                "description": "Capture all network traffic during app connection",
                "steps": [
                    "1. Install Wireshark on your computer",
                    "2. Start packet capture on your network interface",
                    "3. Filter for traffic to/from your phone's IP",
                    "4. Open INKBIRD app and connect to device", 
                    "5. Stop capture and analyze HTTPS traffic",
                    "6. Look for TLS handshakes and encrypted payloads"
                ],
                "note": "HTTPS traffic will be encrypted, but you might see device IDs and endpoints"
            },
            
            {
                "method": "Android App Data Extraction",
                "difficulty": "Hard",
                "description": "Extract local key from app's stored data",
                "steps": [
                    "1. Root your Android device (requires unlocked bootloader)",
                    "2. Use adb shell to access /data/data/com.inkbird.inkbirdapp/",
                    "3. Look in shared_prefs/ for XML files containing device config",
                    "4. Check databases/ for SQLite files with device data",
                    "5. Search for local key in stored configuration"
                ],
                "paths_to_check": [
                    "/data/data/com.inkbird.inkbirdapp/shared_prefs/",
                    "/data/data/com.inkbird.inkbirdapp/databases/",
                    "/data/data/com.inkbird.inkbirdapp/files/"
                ]
            }
        ],
        
        "automation_scripts": {
            "adb_logging": "adb logcat | grep -i 'key\\|tuya\\|inkbird' | tee inkbird_logs.txt",
            "network_monitoring": "sudo tcpdump -i any host 192.168.1.170 -w inkbird_traffic.pcap",
            "charles_setup": "Configure proxy at 192.168.1.XXX:8888 in phone WiFi settings"
        },
        
        "expected_local_key_format": {
            "length": 16,
            "format": "hexadecimal",
            "example": "a1b2c3d4e5f6789a",
            "case": "usually lowercase",
            "context": "Will appear in device configuration JSON from Tuya API"
        },
        
        "once_key_found": [
            "1. Test key with: python test_single_key.py YOUR_KEY_HERE",
            "2. If successful, build MQTT client and web dashboard",
            "3. Implement continuous monitoring and logging",
            "4. Set up alerts and automation"
        ]
    }
    
    return guide

def create_test_key_script():
    """Create a script to quickly test a local key once found"""
    
    script_content = '''#!/usr/bin/env python3
"""
Quick test script for INKBIRD local key
Usage: python test_single_key.py YOUR_16_CHAR_KEY
"""

import sys
import tinytuya
import json

INKBIRD_IP = "192.168.1.170"
DEVICE_ID = "d8c80ceb0832"

def test_key(local_key):
    """Test a specific local key"""
    print(f"🔑 Testing local key: {local_key}")
    
    if len(local_key) != 16:
        print(f"❌ Key must be exactly 16 characters, got {len(local_key)}")
        return False
    
    try:
        device = tinytuya.Device(
            dev_id=DEVICE_ID,
            address=INKBIRD_IP,
            local_key=local_key,
            version=3.3
        )
        device.set_socketTimeout(5)
        
        print(f"📡 Attempting connection...")
        result = device.status()
        
        print(f"📊 Response: {json.dumps(result, indent=2)}")
        
        if isinstance(result, dict) and 'Error' not in result:
            print(f"🎉 SUCCESS! Local key works!")
            print(f"🔧 Device is controllable!")
            return True
        elif 'decrypt' in str(result).lower() or 'key' in str(result).lower():
            print(f"❌ Wrong key (decryption error)")
            return False
        else:
            print(f"❓ Unexpected response - check manually")
            return False
            
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python test_single_key.py YOUR_16_CHAR_KEY")
        print("Example: python test_single_key.py a1b2c3d4e5f67890")
        sys.exit(1)
    
    key = sys.argv[1].lower()
    success = test_key(key)
    
    if success:
        print(f"\\n🚀 Ready to build web dashboard!")
        # Save successful config
        with open('working_config.json', 'w') as f:
            json.dump({
                'device_id': DEVICE_ID,
                'local_key': key,
                'ip': INKBIRD_IP,
                'timestamp': 'SUCCESS'
            }, f, indent=2)
    else:
        print(f"\\n💡 Keep trying different keys from app traffic!")
'''
    
    return script_content

def create_charles_proxy_guide():
    """Create detailed Charles Proxy setup guide"""
    
    charles_guide = """
# Charles Proxy Setup for INKBIRD App

## 1. Install Charles Proxy
- Download from https://www.charlesproxy.com/
- Install on your computer

## 2. Configure Charles
1. Open Charles Proxy
2. Go to Proxy -> Proxy Settings
3. Set port to 8888 (default)
4. Check "Enable transparent HTTP proxying"

## 3. Install SSL Certificate
1. In Charles: Help -> SSL Proxying -> Install Charles Root Certificate on a Mobile Device
2. Follow instructions to install certificate on your phone
3. In Charles: Proxy -> SSL Proxying Settings -> Add Location
4. Host: *.tuyaeu.com, *.tuyaus.com, *.tuyacn.com (or use * for all)

## 4. Configure Phone
1. Go to WiFi settings on your phone
2. Long press your WiFi network -> Modify Network
3. Advanced Options -> Proxy -> Manual
4. Proxy hostname: [Your Computer's IP]
5. Proxy port: 8888

## 5. Capture INKBIRD Traffic
1. Clear Charles session (Session -> Clear)
2. Start recording (Record button)
3. Open INKBIRD app on phone
4. Connect to your ISC-027BW device
5. Watch Charles for API calls

## 6. What to Look For
- Requests to Tuya domains (*.tuyaeu.com, etc.)
- JSON responses containing device configuration
- Look for fields: "localKey", "local_key", "deviceKey"
- 16-character hex strings in device data

## 7. Common API Endpoints
- Device list: /v1.0/devices
- Device details: /v1.0/devices/{device_id}
- Device configuration: /v1.0/devices/{device_id}/specification

The local key will appear in the device configuration response!
"""
    
    return charles_guide

def main():
    print("🔍 INKBIRD Network Interception Guide Generator")
    print("=" * 60)
    
    # Generate comprehensive guide
    guide = create_interception_guide()
    with open('local_key_discovery_guide.json', 'w') as f:
        json.dump(guide, f, indent=2)
    
    # Generate test script
    test_script = create_test_key_script()
    with open('test_single_key.py', 'w') as f:
        f.write(test_script)
    os.chmod('test_single_key.py', 0o755)
    
    # Generate Charles guide
    charles_guide = create_charles_proxy_guide()
    with open('CHARLES_PROXY_GUIDE.md', 'w') as f:
        f.write(charles_guide)
    
    print("📄 Generated files:")
    print("   ✅ local_key_discovery_guide.json - Complete methodology")
    print("   ✅ test_single_key.py - Quick key testing script")
    print("   ✅ CHARLES_PROXY_GUIDE.md - Charles Proxy setup")
    
    print("\n🎯 RECOMMENDED NEXT STEPS:")
    print("1. Use Charles Proxy to intercept INKBIRD app traffic")
    print("2. Open INKBIRD app and connect to device")
    print("3. Look for Tuya API responses containing 'localKey'") 
    print("4. Test found key with: python test_single_key.py YOUR_KEY")
    
    print("\n📱 Quick ADB method (try first):")
    print("   adb logcat | grep -i 'key\\|tuya\\|localkey'")
    print("   Then open INKBIRD app and watch for local key in logs")

if __name__ == "__main__":
    main()