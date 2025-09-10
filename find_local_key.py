#!/usr/bin/env python3
"""
Find the correct Tuya Local Key for INKBIRD device
"""

import tinytuya
import hashlib
import time
import json

INKBIRD_IP = "192.168.1.170"
DEVICE_ID = "d8c80ceb0832"  # We confirmed this works

def generate_local_keys():
    """Generate possible local key patterns"""
    keys = []
    
    # Common default keys
    keys.extend([
        "1234567890123456",
        "0123456789abcdef", 
        "abcdef1234567890",
        "1111111111111111",
        "0000000000000000",
        "fedcba0987654321"
    ])
    
    # Keys based on device information
    mac = "d8c80ceb0832"
    device_info = f"INKBIRD{mac}"
    
    # MD5 based keys (common in Tuya)
    for base in [mac, device_info, "INKBIRD", "ISC027BW"]:
        md5_key = hashlib.md5(base.encode()).hexdigest()[:16]
        keys.append(md5_key)
    
    # MAC address variations
    keys.extend([
        mac,
        mac.upper(),
        mac.zfill(16),
        mac.upper().zfill(16)
    ])
    
    return list(set(keys))  # Remove duplicates

def test_local_key(device_id, local_key, timeout=3):
    """Test a specific local key"""
    try:
        device = tinytuya.Device(
            dev_id=device_id,
            address=INKBIRD_IP,
            local_key=local_key,
            version=3.3
        )
        device.set_socketTimeout(timeout)
        
        # Try to get device status
        result = device.status()
        
        # Check if we got a valid response
        if isinstance(result, dict):
            if 'Error' in result:
                error_msg = result.get('Error', '')
                if 'decrypt' in error_msg.lower():
                    return False, "decrypt_error"
                elif 'connect' in error_msg.lower():
                    return False, "connection_error"  
                elif 'timeout' in error_msg.lower():
                    return False, "timeout"
                else:
                    return False, f"error: {error_msg}"
            else:
                # No error - we got data!
                return True, result
        
        return False, "unknown_response"
        
    except Exception as e:
        return False, f"exception: {e}"

def brute_force_local_key():
    """Try different local keys to find the correct one"""
    print(f"🔓 Trying to find correct Local Key for device {DEVICE_ID}...")
    
    local_keys = generate_local_keys()
    print(f"💡 Generated {len(local_keys)} possible keys to test")
    
    results = []
    
    for i, key in enumerate(local_keys):
        print(f"🔑 [{i+1:2d}/{len(local_keys)}] Testing key: {key[:8]}...", end="")
        
        success, response = test_local_key(DEVICE_ID, key)
        
        if success:
            print(f" ✅ SUCCESS!")
            print(f"🎉 Found working Local Key: {key}")
            print(f"📊 Device Response: {response}")
            
            # Save the working configuration
            config = {
                "device_id": DEVICE_ID,
                "local_key": key,
                "ip": INKBIRD_IP,
                "response": response,
                "timestamp": time.time()
            }
            
            with open("working_inkbird_config.json", "w") as f:
                json.dump(config, f, indent=2)
                
            return key, response
        else:
            print(f" ❌ {response}")
            results.append({"key": key, "result": response})
    
    print(f"\n❌ No working key found among {len(local_keys)} candidates")
    
    # Save failed attempts for analysis
    with open("failed_keys.json", "w") as f:
        json.dump(results, f, indent=2)
    
    return None, None

def analyze_app_data():
    """Look for local keys in the extracted APK"""
    print("\n🔍 Searching APK for potential local keys...")
    
    # Search for 16-character hex strings that could be keys
    import os
    import re
    
    patterns = [
        r'[0-9a-fA-F]{16}',  # 16 hex chars
        r'[0-9a-fA-F]{32}',  # 32 hex chars (might be split)
        r'localKey.*?["\']([^"\']{16})["\']',  # localKey assignments
        r'local_key.*?["\']([^"\']{16})["\']',  # local_key assignments
    ]
    
    potential_keys = set()
    
    # Search through Java source files
    source_dir = "/home/tom/inkbird-project/extracted/sources"
    
    try:
        for root, dirs, files in os.walk(source_dir):
            for file in files:
                if file.endswith('.java'):
                    file_path = os.path.join(root, file)
                    try:
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()
                            
                            for pattern in patterns:
                                matches = re.findall(pattern, content)
                                for match in matches:
                                    if len(match) == 16:
                                        potential_keys.add(match)
                    except:
                        continue
    except Exception as e:
        print(f"❌ Error searching APK: {e}")
    
    # Filter out obvious non-keys
    filtered_keys = []
    for key in potential_keys:
        # Skip keys that are clearly not local keys
        if not (key.isdigit() and len(set(key)) < 3):  # Skip things like "1111111111111111"
            if not key.startswith('00000'):  # Skip obvious padding
                filtered_keys.append(key)
    
    print(f"🔑 Found {len(filtered_keys)} potential keys in APK:")
    for key in sorted(filtered_keys)[:10]:  # Show first 10
        print(f"   {key}")
    
    return filtered_keys

if __name__ == "__main__":
    print("🚀 INKBIRD Local Key Discovery")
    print("=" * 50)
    
    # First, search the APK for potential keys
    apk_keys = analyze_app_data()
    
    # Add APK keys to our test list
    if apk_keys:
        print(f"\n🧪 Testing {len(apk_keys)} keys found in APK...")
        for key in apk_keys[:5]:  # Test first 5 APK keys
            print(f"🔑 Testing APK key: {key[:8]}...", end="")
            success, response = test_local_key(DEVICE_ID, key)
            if success:
                print(f" ✅ SUCCESS! APK key works!")
                print(f"🎉 Working Local Key: {key}")
                print(f"📊 Response: {response}")
                exit()
            else:
                print(f" ❌ {response}")
    
    # If APK keys don't work, try brute force
    print(f"\n🔓 APK keys failed, trying generated patterns...")
    key, response = brute_force_local_key()
    
    if key:
        print(f"\n🎉 SUCCESS! Working configuration found!")
        print(f"   Device ID: {DEVICE_ID}")
        print(f"   Local Key: {key}")
        print(f"   Response: {json.dumps(response, indent=2)}")
    else:
        print(f"\n💡 Next steps:")
        print("1. The device might be using a different protocol version")
        print("2. The local key might be dynamically generated")
        print("3. We might need to pair the device first")
        print("4. Try intercepting app communication when it connects")