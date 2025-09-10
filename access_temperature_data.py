#!/usr/bin/env python3
"""
Try to access temperature data (DPS 101) and settings (DPS 107) from INKBIRD
"""

import tinytuya
import json
import time
import struct

INKBIRD_IP = "192.168.1.170"
DEVICE_ID = "ebe68bf20a45e83945l5q6"
LOCAL_KEY = "MiPEx}<M:Zj@8<X!"
PROTOCOL_VERSION = 3.4

def create_device():
    """Create device instance"""
    device = tinytuya.Device(DEVICE_ID, INKBIRD_IP, LOCAL_KEY, PROTOCOL_VERSION)
    device.set_socketTimeout(10)
    return device

def try_direct_dps_queries():
    """Try to query specific DPS directly"""
    print("🔍 Trying Direct DPS Queries")
    print("-" * 40)
    
    device = create_device()
    
    # Try to query specific DPS
    dps_to_try = [101, 107, 108, 116, 117, 118, 119, 120]
    
    for dps_id in dps_to_try:
        try:
            print(f"📡 Querying DPS {dps_id}...")
            
            # Method 1: Try get_value
            try:
                value = device.get_value(dps_id)
                print(f"   get_value({dps_id}): {value}")
            except Exception as e:
                print(f"   get_value({dps_id}): Error - {e}")
            
            # Method 2: Try status with specific DPS
            try:
                status = device.status()
                if status and 'dps' in status and str(dps_id) in status['dps']:
                    print(f"   status DPS {dps_id}: {status['dps'][str(dps_id)]}")
                else:
                    print(f"   status DPS {dps_id}: Not present")
            except Exception as e:
                print(f"   status DPS {dps_id}: Error - {e}")
            
            print()
            
        except Exception as e:
            print(f"   ❌ DPS {dps_id} failed: {e}")

def try_wake_up_device():
    """Try to 'wake up' the device to get it to report more data"""
    print("🔄 Trying to Wake Up Device")
    print("-" * 40)
    
    device = create_device()
    
    # Try different approaches to wake up the device
    wake_up_commands = [
        {"dps": 120, "value": True, "description": "Enable DPS 120"},
        {"dps": 120, "value": False, "description": "Disable DPS 120"},
        {"dps": 116, "value": b"", "description": "Send empty data to DPS 116"},
        {"dps": 107, "value": b"wake", "description": "Send wake command to settings DPS"}
    ]
    
    for cmd in wake_up_commands:
        try:
            print(f"🔧 {cmd['description']}")
            
            result = device.set_value(cmd['dps'], cmd['value'])
            print(f"   Result: {result}")
            
            # Check if more DPS appeared
            time.sleep(2)
            status = device.status()
            if status and 'dps' in status:
                print(f"   Current DPS after command: {list(status['dps'].keys())}")
            
            print()
            
        except Exception as e:
            print(f"   ❌ {cmd['description']} failed: {e}")

def try_different_protocol_versions():
    """Try different protocol versions to see if we get more data"""
    print("🔄 Trying Different Protocol Versions")
    print("-" * 40)
    
    versions = [3.1, 3.2, 3.3, 3.4, 3.5]
    
    for version in versions:
        try:
            print(f"📡 Testing protocol version {version}")
            
            device = tinytuya.Device(DEVICE_ID, INKBIRD_IP, LOCAL_KEY, version)
            device.set_socketTimeout(5)
            
            status = device.status()
            if status and 'dps' in status:
                available_dps = list(status['dps'].keys())
                print(f"   Available DPS: {available_dps}")
                
                # Check if we got new DPS
                if len(available_dps) > 2:  # More than 108 and 120
                    print(f"   ✅ Version {version} shows more data!")
                    for dps_id, value in status['dps'].items():
                        print(f"      DPS {dps_id}: {value}")
                
            else:
                print(f"   ❌ Version {version}: {status}")
            
            print()
            
        except Exception as e:
            print(f"   ❌ Version {version} failed: {e}")

def decode_alarm_status():
    """Decode the alarm bitmap (DPS 108 = 3088)"""
    print("🔍 Decoding Alarm Status (DPS 108 = 3088)")
    print("-" * 40)
    
    alarm_value = 3088  # Current value from device
    
    # Convert to binary to see which bits are set
    binary = bin(alarm_value)[2:]  # Remove '0b' prefix
    print(f"Alarm value {alarm_value} in binary: {binary}")
    print(f"Binary padded to 16 bits: {binary.zfill(16)}")
    
    # Alarm bit meanings from the schema
    alarm_meanings = [
        "p1_temp_ah_alm",     # Probe 1 high temp alarm
        "p2_temp_ah_alm",     # Probe 2 high temp alarm  
        "p3_temp_ah_alm",     # Probe 3 high temp alarm
        "p4_temp_ah_alm",     # Probe 4 high temp alarm
        "p1_temp_al_alm",     # Probe 1 low temp alarm
        "p2_temp_al_alm",     # Probe 2 low temp alarm
        "p3_temp_al_alm",     # Probe 3 low temp alarm
        "p4_temp_al_alm",     # Probe 4 low temp alarm
        "p1_lost_alm",        # Probe 1 disconnected
        "p2_lost_alm",        # Probe 2 disconnected
        "p3_lost_alm",        # Probe 3 disconnected
        "p4_lost_alm",        # Probe 4 disconnected
        "in_temp_ah_alm",     # Internal temp high alarm
        "grill_open_alm"      # Grill open alarm
    ]
    
    # Check which alarms are active
    active_alarms = []
    for i, alarm_name in enumerate(alarm_meanings):
        if alarm_value & (1 << i):  # Check if bit i is set
            active_alarms.append(alarm_name)
    
    print(f"\n🚨 Active Alarms:")
    if active_alarms:
        for alarm in active_alarms:
            print(f"   ⚠️  {alarm}")
    else:
        print("   ✅ No active alarms")

def try_raw_data_requests():
    """Try to request raw temperature data directly"""
    print("\n🔍 Trying Raw Data Requests")
    print("-" * 40)
    
    device = create_device()
    
    # Try sending different types of requests
    requests = [
        {"command": "heartbeat", "description": "Send heartbeat"},
        {"command": "updatedps", "description": "Request DPS update"},
        {"command": "status", "description": "Request status"},
    ]
    
    for req in requests:
        try:
            print(f"📡 {req['description']}")
            
            if req['command'] == "heartbeat":
                result = device.heartbeat()
            elif req['command'] == "updatedps":
                result = device.updatedps()
            else:
                result = device.status()
            
            print(f"   Result: {result}")
            print()
            
        except Exception as e:
            print(f"   ❌ {req['description']} failed: {e}")

def main():
    print("🚀 INKBIRD Temperature Data Access Attempts")
    print("=" * 60)
    
    # Current known state
    print("📊 Current Known State:")
    print("   DPS 108 (alarms): 3088")
    print("   DPS 120 (boolean): False/True (controllable)")
    print("   Missing: DPS 101 (temperatures), DPS 107 (settings)")
    print()
    
    # Try 1: Direct DPS queries
    try_direct_dps_queries()
    
    # Try 2: Wake up device
    try_wake_up_device()
    
    # Try 3: Different protocol versions
    try_different_protocol_versions()
    
    # Try 4: Decode current alarm status
    decode_alarm_status()
    
    # Try 5: Raw data requests
    try_raw_data_requests()
    
    print("\n🎯 Summary:")
    print("If temperature data (DPS 101) is still not showing:")
    print("1. Device may need temperature probes connected")
    print("2. Device may need to be in 'cooking mode'")
    print("3. Temperature data might only appear during active use")
    print("4. We can still build dashboard with available data and add temperature support later")

if __name__ == "__main__":
    main()