#!/usr/bin/env python3
"""
Test Tuya credentials and scan for INKBIRD device
Found credentials from APK AndroidManifest.xml analysis
"""

import tinytuya
import json

# Tuya credentials extracted from INKBIRD APK
TUYA_APPKEY = "nyfyxycreykp7jp4e593"
TUYA_SECRET = "vupma4jwux4e7m3jry7sspcqhvw3gwet"

# Known INKBIRD device info from network analysis
INKBIRD_IP = "192.168.1.170"
INKBIRD_MAC = "D8:C8:0C:EB:08:32"

def test_tuya_credentials():
    """Test if the extracted Tuya credentials work"""
    print("🔍 Testing Tuya credentials...")
    print(f"AppKey: {TUYA_APPKEY}")
    print(f"Secret: {TUYA_SECRET[:8]}...")
    
    # Try different regions
    regions = ["us", "eu", "cn", "in"]
    
    for region in regions:
        print(f"\n🌍 Trying region: {region}")
        try:
            # Try to create a cloud instance
            cloud = tinytuya.Cloud(
                apiRegion=region,
                apiKey=TUYA_APPKEY, 
                apiSecret=TUYA_SECRET
            )
            
            # Test the credentials by making a simple API call
            result = cloud.getdevices(verbose=False)
            if isinstance(result, list):
                devices = result
            elif isinstance(result, dict) and 'result' in result:
                devices = result.get('result', [])
            else:
                devices = []
                
            if devices:
                print(f"✅ Region {region} works! Found {len(devices)} devices")
                
                # Look for INKBIRD device
                for device in devices:
                    if isinstance(device, dict):
                        print(f"\n📱 Device: {device.get('name', 'Unknown')}")
                        print(f"   ID: {device.get('id')}")
                        print(f"   Category: {device.get('category')}")
                        print(f"   Product ID: {device.get('product_id')}")
                        print(f"   Online: {device.get('online')}")
                        print(f"   Local Key: {device.get('local_key', 'Not available')}")
                    else:
                        print(f"\n📱 Device data: {device}")
                        
                return True, result
            else:
                print(f"❌ Region {region} returned no devices or failed: {result}")
            
        except Exception as e:
            print(f"❌ Region {region} failed: {e}")
    
    print("❌ All regions failed")
    return False, None

def scan_local_devices():
    """Scan for local Tuya devices on the network"""
    print("\n🔍 Scanning for local Tuya devices...")
    
    try:
        devices = tinytuya.deviceScan(maxretry=1)
        print(f"Found {len(devices)} local devices:")
        
        for ip, device_info in devices.items():
            print(f"\n📍 Device at {ip}:")
            for key, value in device_info.items():
                print(f"   {key}: {value}")
                
        return devices
        
    except Exception as e:
        print(f"❌ Local scan failed: {e}")
        return {}

def test_inkbird_connection():
    """Try to connect directly to the known INKBIRD device"""
    print(f"\n🎯 Testing direct connection to INKBIRD at {INKBIRD_IP}...")
    
    # We'll need to get the device ID and local key from the cloud API first
    # For now, try a basic UDP discovery
    try:
        import socket
        import time
        
        # Try UDP broadcast on port 6667 (from packet analysis)
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        sock.settimeout(3)
        
        # Send discovery packet
        discovery_msg = b"tuyalink"  # Common Tuya discovery message
        sock.sendto(discovery_msg, (INKBIRD_IP, 6667))
        
        try:
            data, addr = sock.recvfrom(1024)
            print(f"✅ Got response from {addr}: {data}")
            return True
        except socket.timeout:
            print("⏰ No UDP response (this is normal for encrypted devices)")
            return False
            
    except Exception as e:
        print(f"❌ Direct connection test failed: {e}")
        return False
    finally:
        sock.close()

if __name__ == "__main__":
    print("🚀 INKBIRD Tuya Credential Test")
    print("=" * 50)
    
    # Test 1: Validate credentials
    creds_valid, cloud_devices = test_tuya_credentials()
    
    if creds_valid and cloud_devices:
        # Save cloud device info for analysis
        with open("cloud_devices.json", "w") as f:
            json.dump(cloud_devices, f, indent=2)
        print(f"\n💾 Cloud device data saved to cloud_devices.json")
    
    # Test 2: Scan local network
    local_devices = scan_local_devices()
    
    if local_devices:
        with open("local_devices.json", "w") as f:
            json.dump(local_devices, f, indent=2)
        print(f"\n💾 Local device data saved to local_devices.json")
    
    # Test 3: Try direct connection to INKBIRD
    test_inkbird_connection()
    
    print("\n🏁 Test complete!")
    if creds_valid:
        print("✅ Tuya credentials are working")
        print("✅ Ready for Phase 3: LocalKey Discovery")
    else:
        print("❌ Need to investigate credential issues")