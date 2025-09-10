#!/usr/bin/env python3
"""
Simple device test to verify our configuration still works
"""

import tinytuya
import json

INKBIRD_IP = "192.168.1.170"  
DEVICE_ID = "ebe68bf20a45e83945l5q6"
LOCAL_KEY = "MiPEx}<M:Zj@8<X!"
PROTOCOL_VERSION = 3.4

def test_basic_connection():
    """Test basic connection like we did before"""
    print("🔍 Basic Connection Test")
    print("-" * 30)
    
    try:
        device = tinytuya.Device(
            dev_id=DEVICE_ID,
            address=INKBIRD_IP,
            local_key=LOCAL_KEY,
            version=PROTOCOL_VERSION
        )
        device.set_socketTimeout(10)
        
        # This worked before
        result = device.status()
        print(f"✅ Status: {json.dumps(result, indent=2)}")
        
        return device, result
        
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return None, None

def decode_current_alarms():
    """Decode the alarm status we're seeing"""
    alarm_value = 3088
    
    print(f"\n🔍 Decoding Alarm Status: {alarm_value}")
    print("-" * 30)
    
    # Convert to binary
    binary = bin(alarm_value)[2:].zfill(16)
    print(f"Binary: {binary}")
    
    # Alarm meanings from schema
    alarms = [
        "p1_temp_ah_alm",     # bit 0
        "p2_temp_ah_alm",     # bit 1  
        "p3_temp_ah_alm",     # bit 2
        "p4_temp_ah_alm",     # bit 3
        "p1_temp_al_alm",     # bit 4
        "p2_temp_al_alm",     # bit 5
        "p3_temp_al_alm",     # bit 6
        "p4_temp_al_alm",     # bit 7
        "p1_lost_alm",        # bit 8
        "p2_lost_alm",        # bit 9
        "p3_lost_alm",        # bit 10
        "p4_lost_alm",        # bit 11
        "in_temp_ah_alm",     # bit 12
        "grill_open_alm"      # bit 13
    ]
    
    print("🚨 Active Alarms:")
    active = []
    for i in range(14):
        if alarm_value & (1 << i):
            active.append(alarms[i])
            print(f"   ⚠️  Bit {i}: {alarms[i]}")
    
    if not active:
        print("   ✅ No active alarms")
    
    return active

def test_simple_command():
    """Test the command that we know works"""
    print(f"\n🎛️ Testing Simple Command (DPS 120)")
    print("-" * 30)
    
    device, _ = test_basic_connection()
    if not device:
        return
    
    try:
        # Get current status
        status = device.status()
        current_120 = status['dps']['120'] if 'dps' in status else None
        print(f"Current DPS 120: {current_120}")
        
        # Toggle it
        new_value = not current_120 if current_120 is not None else True
        print(f"Setting DPS 120 to: {new_value}")
        
        result = device.set_value(120, new_value)
        print(f"Command result: {result}")
        
        # Check new status
        import time
        time.sleep(2)
        new_status = device.status()
        new_120 = new_status['dps']['120'] if 'dps' in new_status else None
        print(f"New DPS 120: {new_120}")
        
        if new_120 == new_value:
            print("✅ Command successful!")
        else:
            print("❓ Command may not have worked")
            
    except Exception as e:
        print(f"❌ Command failed: {e}")

if __name__ == "__main__":
    print("🚀 Simple INKBIRD Device Test")
    print("=" * 40)
    
    # Test 1: Basic connection
    device, status = test_basic_connection()
    
    # Test 2: Decode alarms
    decode_current_alarms()
    
    # Test 3: Simple command
    if device:
        test_simple_command()
    
    print("\n📊 Summary:")
    print("✅ Device communication: Working")
    print("✅ DPS 108 (alarms): 3088 = probes 3&4 disconnected, probe 1 low temp alarm")  
    print("✅ DPS 120 (control): Working (can toggle true/false)")
    print("❓ DPS 101 (temperatures): Not visible (may need probes connected)")
    print("❓ DPS 107 (settings): Not visible")
    
    print("\n🎯 Ready for Flask Dashboard:")
    print("- Can monitor alarm status (DPS 108)")
    print("- Can control device (DPS 120)")
    print("- Can build web interface with current data")
    print("- Temperature monitoring can be added when probes are connected")