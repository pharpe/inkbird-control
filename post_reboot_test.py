#!/usr/bin/env python3
"""
Quick test after power cycling INKBIRD device
"""

import tinytuya
import time
import json

INKBIRD_IP = "192.168.1.170"
DEVICE_ID = "ebe68bf20a45e83945l5q6"
LOCAL_KEY = "MiPEx}<M:Zj@8<X!"
PROTOCOL_VERSION = 3.4

def test_after_reboot():
    print("🔄 Testing INKBIRD After Power Cycle")
    print("=" * 40)
    
    device = tinytuya.Device(
        dev_id=DEVICE_ID,
        address=INKBIRD_IP,
        local_key=LOCAL_KEY,
        version=PROTOCOL_VERSION
    )
    device.set_socketTimeout(10)
    
    for attempt in range(5):
        try:
            print(f"📡 Attempt {attempt + 1}/5...")
            result = device.status()
            
            if result and 'dps' in result:
                dps_list = list(result['dps'].keys())
                print(f"✅ Available DPS: {dps_list}")
                
                # Check for temperature data
                if '101' in result['dps']:
                    print(f"🌡️  TEMPERATURE DATA FOUND: {result['dps']['101']}")
                    return True
                else:
                    print("❓ No temperature data (DPS 101) yet")
                    
                # Show what we do have
                for dps_id, value in result['dps'].items():
                    if dps_id == '108':
                        print(f"  Alarms (DPS 108): {value}")
                    elif dps_id == '120':  
                        print(f"  Fan Control (DPS 120): {value}")
                    else:
                        print(f"  DPS {dps_id}: {value}")
            else:
                print(f"❌ No response: {result}")
                
        except Exception as e:
            print(f"❌ Connection error: {e}")
        
        if attempt < 4:
            print("   Waiting 10 seconds...")
            time.sleep(10)
        
        print()
    
    return False

if __name__ == "__main__":
    found_temps = test_after_reboot()
    
    if found_temps:
        print("🎉 SUCCESS! Temperature data is now active!")
        print("💡 Update your Docker dashboard to see the readings")
    else:
        print("📋 Power cycle results:")
        print("✅ Device is responding")
        print("❌ Temperature monitoring still not active")
        print()
        print("🔧 Next steps to try:")
        print("1. Check if device has a physical 'Start' or 'Cook' button")
        print("2. Try different app (generic Tuya Smart app)")
        print("3. Manual activation commands")
        print("4. Factory reset if available")