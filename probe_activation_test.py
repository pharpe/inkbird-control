#!/usr/bin/env python3
"""
Test to activate temperature readings with probes connected
"""

import tinytuya
import time
import json

INKBIRD_IP = "192.168.1.170"
DEVICE_ID = "ebe68bf20a45e83945l5q6"
LOCAL_KEY = "MiPEx}<M:Zj@8<X!"
PROTOCOL_VERSION = 3.4

def create_device():
    """Create device instance"""
    device = tinytuya.Device(
        dev_id=DEVICE_ID,
        address=INKBIRD_IP,
        local_key=LOCAL_KEY,
        version=PROTOCOL_VERSION
    )
    device.set_socketTimeout(10)
    return device

def test_current_status():
    """Check what DPS are currently available"""
    print("🔍 Current Status with All Probes Connected")
    print("-" * 50)
    
    device = create_device()
    result = device.status()
    
    if result and 'dps' in result:
        print(f"Available DPS: {list(result['dps'].keys())}")
        for dps_id, value in result['dps'].items():
            print(f"  DPS {dps_id}: {value}")
            
            # Special handling for expected temperature data
            if dps_id == '101':
                print(f"  🌡️  TEMPERATURE DATA FOUND: {value}")
                # Try to parse it
                try:
                    if ',' in str(value):
                        temps = str(value).split(',')
                        labels = ['Dome Temp', 'Probe 1', 'Probe 2', 'Probe 3']
                        print("  Temperature breakdown:")
                        for i, temp in enumerate(temps[:4]):
                            if i < len(labels):
                                print(f"    {labels[i]}: {temp}")
                except Exception as e:
                    print(f"    Parse error: {e}")
        
        return result['dps']
    else:
        print(f"❌ No data received: {result}")
        return {}

def try_start_monitoring():
    """Try commands that might start temperature monitoring"""
    print("\n🚀 Trying to Start Temperature Monitoring")
    print("-" * 50)
    
    device = create_device()
    
    # Commands to try to activate temperature monitoring
    commands = [
        # Try to start monitoring/cooking mode
        {"dps": 107, "value": "start", "description": "Start monitoring mode"},
        {"dps": 120, "value": True, "description": "Enable fan control (might trigger temp monitoring)"},
        
        # Try to request temperature data directly
        {"dps": 101, "value": "request", "description": "Request temperature data"},
        {"dps": 101, "value": "", "description": "Query temperature DPS"},
        
        # Try other control DPS that might be related
        {"dps": 116, "value": "start", "description": "Try DPS 116 activation"},
        {"dps": 117, "value": "start", "description": "Try DPS 117 activation"},
    ]
    
    for cmd in commands:
        try:
            print(f"📡 {cmd['description']}")
            result = device.set_value(cmd['dps'], cmd['value'])
            print(f"   Command result: {result}")
            
            # Wait and check if DPS 101 appeared
            time.sleep(3)
            status = device.status()
            if status and 'dps' in status:
                if '101' in status['dps']:
                    print(f"   🎉 SUCCESS! DPS 101 appeared: {status['dps']['101']}")
                    return True
                else:
                    current_dps = list(status['dps'].keys())
                    print(f"   Current DPS: {current_dps}")
            
            print()
            
        except Exception as e:
            print(f"   ❌ Command failed: {e}")
            print()
    
    return False

def monitor_for_temperature_data():
    """Monitor device for 1 minute to see if temperature data appears"""
    print("\n👀 Monitoring for Temperature Data")
    print("-" * 50)
    print("Monitoring for 60 seconds...")
    print("💡 TIP: Try using the official INKBIRD app to start monitoring, then check this!")
    
    device = create_device()
    
    for i in range(12):  # 12 * 5 seconds = 1 minute
        try:
            result = device.status()
            timestamp = time.strftime("%H:%M:%S")
            
            if result and 'dps' in result:
                dps_keys = list(result['dps'].keys())
                
                if '101' in result['dps']:
                    temp_data = result['dps']['101']
                    print(f"[{timestamp}] 🌡️  TEMPERATURE DATA: {temp_data}")
                    
                    # Parse temperature data
                    if ',' in str(temp_data):
                        temps = str(temp_data).split(',')
                        labels = ['Dome', 'Probe1', 'Probe2', 'Probe3']
                        temp_display = ', '.join([f"{labels[i]}: {temps[i]}" for i in range(min(len(temps), len(labels)))])
                        print(f"[{timestamp}]     {temp_display}")
                else:
                    print(f"[{timestamp}] DPS: {dps_keys} (no temp data yet)")
                    
            else:
                print(f"[{timestamp}] ❌ No response")
                
        except Exception as e:
            print(f"[{timestamp}] ❌ Error: {e}")
        
        time.sleep(5)

def main():
    print("🌡️  INKBIRD Temperature Activation Test")
    print("="*60)
    print("With all probes connected, let's try to get temperature data!")
    print()
    
    # Test 1: Current status
    current_dps = test_current_status()
    
    if '101' in current_dps:
        print("✅ Temperature data (DPS 101) is already available!")
        print("✅ All probes connected and working!")
    else:
        print("❓ Temperature data (DPS 101) not found. Let's try to activate it...")
        
        # Test 2: Try activation commands
        success = try_start_monitoring()
        
        if not success:
            print("💡 Temperature data might require:")
            print("   1. Device to be in 'cooking mode' via official app")
            print("   2. Setting target temperatures in the official app")
            print("   3. Starting a monitoring session")
            print()
            print("🔄 Try this:")
            print("   1. Open official INKBIRD app")
            print("   2. Connect to device and start monitoring")
            print("   3. Set some target temperatures")
            print("   4. Leave app running and run this test again")
            print()
            
            # Test 3: Monitor for changes
            monitor_for_temperature_data()
    
    print("\n📋 SUMMARY:")
    print("-" * 30)
    print("Current DPS available:", list(current_dps.keys()) if current_dps else "None")
    
    if '101' in current_dps:
        print("✅ Temperature monitoring: WORKING")
    else:
        print("❌ Temperature monitoring: NOT ACTIVE")
        print("💡 Try starting monitoring in the official INKBIRD app first")

if __name__ == "__main__":
    main()