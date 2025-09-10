#!/usr/bin/env python3
"""
Test different Tuya protocol versions with INKBIRD device
"""

import tinytuya
import json

INKBIRD_IP = "192.168.1.170"
DEVICE_ID = "d8c80ceb0832"
TEST_KEY = "1234567890123456"  # Use a simple test key

def test_protocol_version(version, device_id, local_key):
    """Test a specific protocol version"""
    print(f"📡 Testing protocol version {version}...", end="")
    
    try:
        device = tinytuya.Device(
            dev_id=device_id,
            address=INKBIRD_IP,
            local_key=local_key,
            version=version
        )
        device.set_socketTimeout(3)
        
        # Try different commands
        commands_to_try = [
            ("status", lambda d: d.status()),
            ("detect_available_dps", lambda d: d.detect_available_dps()),
            ("generate_payload", lambda d: d.generate_payload(tinytuya.HEART_BEAT)),
        ]
        
        for cmd_name, cmd_func in commands_to_try:
            try:
                result = cmd_func(device)
                if isinstance(result, dict) and 'Error' in result:
                    error = result['Error']
                    if 'decrypt' in error.lower():
                        print(f" ❌ Decrypt error (wrong key)")
                        return False, f"decrypt_error: {error}"
                    elif 'version' in error.lower():
                        print(f" ❌ Version mismatch")
                        return False, f"version_error: {error}"
                    elif 'connect' in error.lower():
                        print(f" ❌ Connection error")
                        return False, f"connection_error: {error}"
                    else:
                        print(f" ❓ Other error: {error}")
                        return False, f"other_error: {error}"
                else:
                    print(f" ✅ SUCCESS! Got response: {result}")
                    return True, result
            except Exception as e:
                continue
        
        print(f" ❌ All commands failed")
        return False, "all_commands_failed"
        
    except Exception as e:
        print(f" ❌ Exception: {e}")
        return False, f"exception: {e}"

def comprehensive_protocol_test():
    """Test all common Tuya protocol versions"""
    print("🚀 Comprehensive Tuya Protocol Version Test")
    print("=" * 50)
    
    # Common Tuya protocol versions
    versions = [3.1, 3.2, 3.3, 3.4, 3.5]
    
    results = {}
    
    for version in versions:
        success, response = test_protocol_version(version, DEVICE_ID, TEST_KEY)
        results[version] = {"success": success, "response": response}
        
        if success:
            print(f"\n🎉 SUCCESS with version {version}!")
            print(f"Response: {json.dumps(response, indent=2)}")
            
            # Save working config
            config = {
                "device_id": DEVICE_ID,
                "local_key": TEST_KEY,
                "ip": INKBIRD_IP,
                "version": version,
                "response": response
            }
            
            with open(f"working_config_v{version}.json", "w") as f:
                json.dump(config, f, indent=2)
            
            return version, response
    
    # Save all results for analysis
    with open("protocol_test_results.json", "w") as f:
        json.dump(results, f, indent=2)
    
    print(f"\n❌ No protocol version worked")
    return None, None

def test_without_key():
    """Try to connect without encryption (some devices allow this)"""
    print(f"\n🔓 Testing connection without local key...")
    
    try:
        device = tinytuya.Device(
            dev_id=DEVICE_ID,
            address=INKBIRD_IP,
            local_key="",  # Empty key
            version=3.3
        )
        
        result = device.status()
        print(f"✅ No-key result: {result}")
        return True, result
        
    except Exception as e:
        print(f"❌ No-key failed: {e}")
        return False, e

def test_raw_socket():
    """Try raw socket communication to understand the protocol"""
    print(f"\n🔌 Testing raw socket communication...")
    
    import socket
    import struct
    
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        sock.connect((INKBIRD_IP, 6668))  # Port 6668 was open
        
        # Send a basic Tuya heartbeat packet
        # Tuya packet format: prefix(4) + seqno(4) + cmd(4) + length(4) + data + crc(4) + suffix(4)
        prefix = b'\x00\x00\x55\xaa'
        seqno = struct.pack('>I', 1)
        cmd = struct.pack('>I', 9)  # HEART_BEAT command
        length = struct.pack('>I', 0)  # No data
        suffix = b'\x00\x00\xaa\x55'
        
        packet = prefix + seqno + cmd + length + suffix
        
        print(f"📤 Sending: {packet.hex()}")
        sock.send(packet)
        
        # Try to receive response
        response = sock.recv(1024)
        print(f"📥 Received: {response.hex()}")
        print(f"   Raw: {response}")
        
        sock.close()
        return True, response
        
    except Exception as e:
        print(f"❌ Raw socket failed: {e}")
        return False, e

if __name__ == "__main__":
    print("🎯 INKBIRD Protocol Version Discovery")
    print("=" * 50)
    
    # Test 1: Try different protocol versions
    version, response = comprehensive_protocol_test()
    
    if version:
        print(f"\n🎉 Found working protocol version: {version}")
    else:
        # Test 2: Try without encryption
        print("\n🔓 Protocol versions failed, trying without encryption...")
        test_without_key()
        
        # Test 3: Try raw socket
        print("\n🔌 Trying raw socket communication...")
        test_raw_socket()
    
    print("\n📊 Analysis complete!")
    
    if not version:
        print("\n💡 Possible issues:")
        print("1. Device uses custom Tuya protocol variant")
        print("2. Local key is dynamically generated during pairing")
        print("3. Device requires specific initialization sequence")
        print("4. Device uses different encryption or protocol")
        print("\n🔍 Next: Try intercepting actual app communication")