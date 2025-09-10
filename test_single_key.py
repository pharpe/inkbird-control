#!/usr/bin/env python3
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
        print(f"\n🚀 Ready to build web dashboard!")
        # Save successful config
        with open('working_config.json', 'w') as f:
            json.dump({
                'device_id': DEVICE_ID,
                'local_key': key,
                'ip': INKBIRD_IP,
                'timestamp': 'SUCCESS'
            }, f, indent=2)
    else:
        print(f"\n💡 Keep trying different keys from app traffic!")
