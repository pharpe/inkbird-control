#!/usr/bin/env python3
"""
INKBIRD Temperature Data Troubleshooting
Test different scenarios to get temperature data (DPS 101)
"""

import tinytuya
import json
import time
from datetime import datetime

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
    """Check what we're currently getting"""
    print("🔍 Current Device Status")
    print("-" * 40)
    
    device = create_device()
    result = device.status()
    
    if result and 'dps' in result:
        print(f"Available DPS: {list(result['dps'].keys())}")
        for dps_id, value in result['dps'].items():
            print(f"  DPS {dps_id}: {value}")
        print()
        return result['dps']
    else:
        print(f"❌ No DPS data: {result}")
        return {}

def try_activation_commands():
    """Try commands that might activate temperature reporting"""
    print("🔄 Trying Activation Commands")
    print("-" * 40)
    
    device = create_device()
    
    # Commands to try
    activation_attempts = [
        {"dps": 107, "value": "start", "description": "Send start command to settings"},
        {"dps": 101, "value": "", "description": "Query temperature DPS directly"},
        {"dps": 116, "value": True, "description": "Enable DPS 116"},
        {"dps": 117, "value": True, "description": "Enable DPS 117"},
        {"dps": 118, "value": True, "description": "Enable DPS 118"},
        {"dps": 119, "value": True, "description": "Enable DPS 119"},
    ]
    
    for attempt in activation_attempts:
        try:
            print(f"📡 {attempt['description']}")
            result = device.set_value(attempt['dps'], attempt['value'])
            print(f"   Result: {result}")
            
            # Check if new DPS appeared
            time.sleep(2)
            status = device.status()
            if status and 'dps' in status:
                current_dps = list(status['dps'].keys())
                print(f"   DPS after command: {current_dps}")
                
                # Check for new temperature data
                if '101' in status['dps']:
                    print(f"   🎉 Temperature data appeared! DPS 101: {status['dps']['101']}")
                    
            print()
            
        except Exception as e:
            print(f"   ❌ Failed: {e}")

def monitor_for_changes():
    """Monitor device for 2 minutes to see if data appears"""
    print("👀 Monitoring Device for Data Changes")
    print("-" * 40)
    print("Monitoring for 2 minutes... (connect probes and start cooking mode if possible)")
    
    device = create_device()
    previous_dps = set()
    
    for i in range(24):  # 24 * 5 seconds = 2 minutes
        try:
            result = device.status()
            if result and 'dps' in result:
                current_dps = set(result['dps'].keys())
                
                # Check for new DPS
                new_dps = current_dps - previous_dps
                if new_dps:
                    print(f"🆕 New DPS appeared: {new_dps}")
                    for dps_id in new_dps:
                        print(f"   DPS {dps_id}: {result['dps'][dps_id]}")
                
                # Check for temperature data
                if '101' in result['dps']:
                    print(f"🌡️  Temperature Data: {result['dps']['101']}")
                
                previous_dps = current_dps
                
        except Exception as e:
            print(f"❌ Monitoring error: {e}")
        
        time.sleep(5)

def test_official_app_interference():
    """Instructions for testing app interference"""
    print("📱 Official App Interference Test")
    print("-" * 40)
    print("MANUAL TEST REQUIRED:")
    print("1. Make sure INKBIRD app is COMPLETELY closed on your phone")
    print("2. Ensure device is not connected to any other apps")
    print("3. Try connecting temperature probes to the physical device")
    print("4. Put device in 'cooking mode' if it has one")
    print("5. Run this script again after doing the above")
    print()

def decode_current_alarms():
    """Decode current alarm status for troubleshooting"""
    print("🚨 Current Alarm Analysis")
    print("-" * 40)
    
    device = create_device()
    result = device.status()
    
    if result and 'dps' in result and '108' in result['dps']:
        alarm_value = result['dps']['108']
        print(f"Alarm Value: {alarm_value}")
        
        # Decode alarms
        alarms = [
            "Probe 1 High Temp", "Probe 2 High Temp", "Probe 3 High Temp", "Probe 4 High Temp",
            "Probe 1 Low Temp", "Probe 2 Low Temp", "Probe 3 Low Temp", "Probe 4 Low Temp", 
            "Probe 1 Lost", "Probe 2 Lost", "Probe 3 Lost", "Probe 4 Lost",
            "Internal High Temp", "Grill Open"
        ]
        
        active_alarms = []
        for i in range(14):
            if alarm_value & (1 << i):
                active_alarms.append(f"Bit {i}: {alarms[i]}")
        
        if active_alarms:
            print("Active Alarms:")
            for alarm in active_alarms:
                print(f"  ⚠️  {alarm}")
        else:
            print("✅ No active alarms")
    
    print()

def main():
    print("🔧 INKBIRD Temperature Data Troubleshooting")
    print("=" * 50)
    print(f"Device: {DEVICE_ID}")
    print(f"IP: {INKBIRD_IP}")
    print(f"Time: {datetime.now()}")
    print()
    
    # Test 1: Current status
    current_dps = test_current_status()
    
    # Test 2: Alarm analysis
    decode_current_alarms()
    
    # Test 3: App interference info
    test_official_app_interference()
    
    # Test 4: Try activation commands
    try_activation_commands()
    
    # Test 5: Monitor for changes
    print("🤔 Do you want to monitor for 2 minutes? (Ctrl+C to skip)")
    try:
        monitor_for_changes()
    except KeyboardInterrupt:
        print("\n⏭️  Monitoring skipped")
    
    print("\n📋 TROUBLESHOOTING SUMMARY:")
    print("-" * 30)
    print("If temperature data (DPS 101) is still missing:")
    print()
    print("🔌 HARDWARE CHECKS:")
    print("  • Are temperature probes physically connected?")
    print("  • Is the device powered on and working?") 
    print("  • Are probes functional (test with official app)?")
    print()
    print("📱 SOFTWARE CHECKS:")
    print("  • Close INKBIRD app completely on phone")
    print("  • Disconnect device from all other apps")
    print("  • Try putting device in 'cooking mode'")
    print()
    print("⚙️  PROTOCOL CHECKS:")
    print("  • Device might need specific activation sequence")
    print("  • Temperature data might only appear during active cooking")
    print("  • Some Tuya devices require app-specific handshake")
    print()
    print("💡 NEXT STEPS:")
    print("  1. Connect probes and test with official app first")
    print("  2. Once working with app, close app and test this script")
    print("  3. Try running script while official app is getting temperatures")
    print("  4. Consider packet capture during official app usage")

if __name__ == "__main__":
    main()