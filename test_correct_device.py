#!/usr/bin/env python3
"""
Test INKBIRD with the correct device ID from the logs
"""

import tinytuya
import json

INKBIRD_IP = "192.168.1.170"
# From the logs - this appears to be the real device ID
DEVICE_ID = "ebe68bf20a45e83945l5q6"
# From the logs - this is the local key
LOCAL_KEY = "MiPEx}<M:Zj@8<X!"

def test_with_correct_id():
    """Test with the device ID found in the app logs"""
    print(f"🔑 Testing with correct device ID from logs:")
    print(f"   Device ID: {DEVICE_ID}")
    print(f"   Local Key: {LOCAL_KEY}")
    print(f"   IP: {INKBIRD_IP}")
    
    try:
        device = tinytuya.Device(
            dev_id=DEVICE_ID,
            address=INKBIRD_IP,
            local_key=LOCAL_KEY,
            version=3.3
        )
        device.set_socketTimeout(10)
        
        print(f"📡 Attempting connection...")
        result = device.status()
        
        print(f"📊 Response: {json.dumps(result, indent=2)}")
        
        if isinstance(result, dict):
            if 'Error' not in result or result.get('Error') == '':
                print(f"🎉 SUCCESS! Device is responding with data!")
                return True, result
            elif 'decrypt' in str(result).lower():
                print(f"❌ Decryption error - wrong local key")
                return False, result
            elif 'connect' in str(result).lower():
                print(f"❌ Connection error - check device IP or availability")
                return False, result
            else:
                print(f"❓ Unexpected response type")
                return False, result
        else:
            print(f"❓ Non-dict response: {result}")
            return False, result
            
    except Exception as e:
        print(f"❌ Exception: {e}")
        return False, str(e)

def try_different_versions():
    """Try different Tuya protocol versions"""
    versions = [3.1, 3.2, 3.3, 3.4, 3.5]
    
    for version in versions:
        print(f"\n🧪 Trying version {version}...")
        try:
            device = tinytuya.Device(
                dev_id=DEVICE_ID,
                address=INKBIRD_IP,
                local_key=LOCAL_KEY,
                version=version
            )
            device.set_socketTimeout(5)
            
            result = device.status()
            print(f"   Version {version}: {result}")
            
            if isinstance(result, dict) and 'Error' not in result:
                print(f"✅ Version {version} worked!")
                return version, result
                
        except Exception as e:
            print(f"   Version {version}: Exception {e}")
    
    return None, None

if __name__ == "__main__":
    print("🚀 Testing INKBIRD with Correct Device ID")
    print("=" * 50)
    
    # Test 1: Try with correct device ID
    success, response = test_with_correct_id()
    
    if not success:
        print(f"\n🔄 Trying different protocol versions...")
        version, response = try_different_versions()
        
        if version:
            print(f"🎉 Success with version {version}!")
            success = True
    
    if success:
        print(f"\n🎊 BREAKTHROUGH! Device communication successful!")
        print(f"✅ Device ID: {DEVICE_ID}")
        print(f"✅ Local Key: {LOCAL_KEY}")
        print(f"✅ IP: {INKBIRD_IP}")
        
        # Save successful configuration
        with open('FINAL_WORKING_CONFIG.json', 'w') as f:
            json.dump({
                'device_id': DEVICE_ID,
                'local_key': LOCAL_KEY,
                'ip': INKBIRD_IP,
                'version': 3.3,
                'status': 'SUCCESS',
                'response': response
            }, f, indent=2)
        print(f"💾 Working config saved to FINAL_WORKING_CONFIG.json")
    else:
        print(f"\n🔍 Still troubleshooting - device may be using different protocol")