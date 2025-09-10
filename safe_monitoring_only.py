#!/usr/bin/env python3
"""
SAFE INKBIRD Monitoring Script
ONLY reads data - never sends commands that could corrupt device
"""

import tinytuya
import time
import json
from datetime import datetime

INKBIRD_IP = "192.168.1.170"  # Update this for new device
DEVICE_ID = "ebe68bf20a45e83945l5q6"  # May need to update
LOCAL_KEY = "MiPEx}<M:Zj@8<X!"  # May need to update
PROTOCOL_VERSION = 3.4

def safe_monitor_only():
    """
    SAFE MONITORING - Only reads device status
    Never sends any commands that could corrupt the device
    """
    print("🛡️  SAFE INKBIRD MONITORING MODE")
    print("=" * 50)
    print("⚠️  This script ONLY reads data - never sends commands")
    print("📱 Use official app for all control - we just monitor")
    print()
    
    device = tinytuya.Device(
        dev_id=DEVICE_ID,
        address=INKBIRD_IP,
        local_key=LOCAL_KEY,
        version=PROTOCOL_VERSION
    )
    device.set_socketTimeout(10)
    
    print("🔍 Starting safe monitoring session...")
    print("   Press Ctrl+C to stop")
    print()
    
    # Track what we see over time
    all_dps_seen = set()
    data_log = []
    
    try:
        while True:
            try:
                # ONLY read status - never send commands
                result = device.status()
                timestamp = datetime.now()
                
                if result and 'dps' in result:
                    # Track new DPS as they appear
                    current_dps = set(result['dps'].keys())
                    new_dps = current_dps - all_dps_seen
                    
                    if new_dps:
                        print(f"🆕 NEW DPS DISCOVERED: {sorted(new_dps)}")
                        all_dps_seen.update(new_dps)
                    
                    # Display current readings
                    display_line = f"[{timestamp.strftime('%H:%M:%S')}]"
                    
                    for dps_id, value in sorted(result['dps'].items()):
                        if dps_id == '101':  # Temperature data
                            display_line += f" 🌡️T:{value}"
                        elif dps_id == '102':  # Possible targets
                            display_line += f" 🎯Tgt:{value}"
                        elif dps_id == '108':  # Alarms  
                            display_line += f" 🚨Alm:{value}"
                        elif dps_id == '120':  # Fan
                            display_line += f" 💨Fan:{value}"
                        else:
                            display_line += f" DPS{dps_id}:{value}"
                    
                    print(display_line)
                    
                    # Log data
                    data_log.append({
                        'timestamp': timestamp.isoformat(),
                        'dps': result['dps'].copy()
                    })
                    
                else:
                    print(f"[{timestamp.strftime('%H:%M:%S')}] ❌ No response")
                
            except Exception as e:
                print(f"[{time.strftime('%H:%M:%S')}] ⚠️  Read error: {e}")
            
            time.sleep(30)  # Check every 30 seconds
            
    except KeyboardInterrupt:
        print(f"\n📊 MONITORING SESSION COMPLETE")
        print("-" * 40)
        print(f"Duration: {len(data_log)} readings")
        print(f"All DPS seen: {sorted(all_dps_seen)}")
        
        # Save data
        if data_log:
            filename = f"safe_monitor_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(filename, 'w') as f:
                json.dump({
                    'session_info': {
                        'script': 'safe_monitoring_only.py',
                        'device_ip': INKBIRD_IP,
                        'total_readings': len(data_log),
                        'unique_dps': sorted(list(all_dps_seen))
                    },
                    'data': data_log
                }, f, indent=2)
            print(f"📁 Data saved to: {filename}")
        
        return all_dps_seen

def main():
    print("🛡️  SAFE INKBIRD MONITORING")
    print("=" * 30)
    print("This script is designed to be SAFE for new devices:")
    print("✅ Only reads device status")
    print("❌ Never sends any commands")  
    print("❌ Never tries to change settings")
    print("❌ Never sends experimental data")
    print()
    print("💡 How to use:")
    print("1. Start this script")
    print("2. Use official INKBIRD app normally")
    print("3. Watch this script discover DPS as app activates features")
    print("4. Stop script and analyze data")
    print()
    
    input("Press Enter to start safe monitoring...")
    
    discovered_dps = safe_monitor_only()
    
    print(f"\n🎯 NEXT STEPS:")
    print("Once you have working temperature data in official app:")
    print("1. Run this script while using official app")
    print("2. Document what DPS appear during normal operation")
    print("3. Build read-only dashboard first")
    print("4. Only add control features after extensive testing")

if __name__ == "__main__":
    main()