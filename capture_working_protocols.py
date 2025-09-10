#!/usr/bin/env python3
"""
Protocol Capture Script - Run this once INKBIRD app is working again
This will capture the commands needed for:
- Dome temperature reading
- Target temperature setting  
- Meat probe monitoring
- Fan control automation
"""

import tinytuya
import time
import json
from datetime import datetime

INKBIRD_IP = "192.168.1.170"
DEVICE_ID = "ebe68bf20a45e83945l5q6"
LOCAL_KEY = "MiPEx}<M:Zj@8<X!"
PROTOCOL_VERSION = 3.4

def capture_full_protocol():
    """Monitor device for 5 minutes to capture all DPS data when app is working"""
    print("📡 INKBIRD Protocol Capture Session")
    print("=" * 50)
    print("🎯 Goal: Capture temperature monitoring protocols")
    print("📱 Instructions:")
    print("   1. Start this script")
    print("   2. Open working INKBIRD app")
    print("   3. Set dome target temperature")
    print("   4. Monitor meat probes")
    print("   5. Let this run for 5 minutes")
    print()
    
    device = tinytuya.Device(
        dev_id=DEVICE_ID,
        address=INKBIRD_IP,
        local_key=LOCAL_KEY,
        version=PROTOCOL_VERSION
    )
    device.set_socketTimeout(10)
    
    captured_data = []
    unique_dps_seen = set()
    
    print("🕐 Starting 5-minute capture session...")
    print("   (Use Ctrl+C to stop early)")
    print()
    
    start_time = time.time()
    try:
        while time.time() - start_time < 300:  # 5 minutes
            try:
                result = device.status()
                timestamp = datetime.now().isoformat()
                
                if result and 'dps' in result:
                    # Check for new DPS
                    current_dps = set(result['dps'].keys())
                    new_dps = current_dps - unique_dps_seen
                    
                    if new_dps:
                        print(f"🆕 [{timestamp}] New DPS found: {new_dps}")
                        unique_dps_seen.update(new_dps)
                    
                    # Log important data
                    data_entry = {
                        'timestamp': timestamp,
                        'dps': result['dps'].copy()
                    }
                    captured_data.append(data_entry)
                    
                    # Display current status
                    status_line = f"[{timestamp[-8:]}]"  # Just time part
                    
                    for dps_id, value in result['dps'].items():
                        if dps_id == '101':  # Temperature data
                            status_line += f" 🌡️Temps: {value}"
                        elif dps_id == '102':  # Target temps?
                            status_line += f" 🎯Targets: {value}"
                        elif dps_id == '108':  # Alarms
                            status_line += f" 🚨Alarms: {value}"
                        elif dps_id == '120':  # Fan
                            status_line += f" 💨Fan: {value}"
                        else:
                            status_line += f" DPS{dps_id}: {value}"
                    
                    print(status_line)
                    
                else:
                    print(f"[{timestamp[-8:]}] ❌ No response")
                    
            except Exception as e:
                print(f"[{time.strftime('%H:%M:%S')}] ❌ Error: {e}")
            
            time.sleep(10)  # Check every 10 seconds
            
    except KeyboardInterrupt:
        print("\n⏹️  Capture stopped by user")
    
    # Save captured data
    output_file = f"protocol_capture_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(output_file, 'w') as f:
        json.dump({
            'session_info': {
                'start_time': datetime.fromtimestamp(start_time).isoformat(),
                'duration_minutes': (time.time() - start_time) / 60,
                'total_samples': len(captured_data)
            },
            'unique_dps_found': list(unique_dps_seen),
            'captured_data': captured_data
        }, f, indent=2)
    
    print(f"\n📊 CAPTURE SUMMARY")
    print("-" * 30)
    print(f"Duration: {(time.time() - start_time)/60:.1f} minutes")
    print(f"Data points: {len(captured_data)}")
    print(f"Unique DPS found: {sorted(list(unique_dps_seen))}")
    print(f"Data saved to: {output_file}")
    
    # Analyze the data
    analyze_captured_data(captured_data, unique_dps_seen)
    
    return output_file

def analyze_captured_data(data, dps_set):
    """Analyze captured data to understand protocols"""
    print(f"\n🔍 PROTOCOL ANALYSIS")
    print("-" * 30)
    
    if not data:
        print("❌ No data captured")
        return
    
    # Analyze each DPS
    for dps_id in sorted(dps_set):
        print(f"\n📡 DPS {dps_id} Analysis:")
        
        values = []
        for entry in data:
            if dps_id in entry['dps']:
                values.append(entry['dps'][dps_id])
        
        unique_values = list(set(str(v) for v in values))[:10]  # First 10 unique
        print(f"   Sample values: {unique_values}")
        
        if dps_id == '101':
            print("   🌡️ Likely: Temperature readings (dome + meat probes)")
        elif dps_id == '102':
            print("   🎯 Likely: Target temperature settings")
        elif dps_id == '108':
            print("   🚨 Likely: Alarm status")
        elif dps_id == '120':
            print("   💨 Likely: Fan control")
        elif dps_id == '107':
            print("   ⚙️ Likely: Settings/configuration")

def main():
    print("🎯 INKBIRD Protocol Capture Tool")
    print("=" * 40)
    print("This tool captures the protocols we need to implement:")
    print("- Dome temperature monitoring")
    print("- Target temperature setting")
    print("- Meat probe readings") 
    print("- Fan control automation")
    print()
    
    print("🔧 Prerequisites:")
    print("1. ✅ INKBIRD device reset and working with official app")
    print("2. ✅ All temperature probes connected")
    print("3. ✅ Official app can set targets and read temperatures")
    print()
    
    input("Press Enter when official INKBIRD app is working again...")
    
    # Capture the protocols
    output_file = capture_full_protocol()
    
    print(f"\n🎊 SUCCESS!")
    print("Protocol capture complete. Now we can build a proper dashboard with:")
    print("✅ Dome temperature monitoring")
    print("✅ Target temperature setting") 
    print("✅ Meat probe monitoring")
    print("✅ Fan control automation")
    print(f"📁 Data saved to: {output_file}")

if __name__ == "__main__":
    main()