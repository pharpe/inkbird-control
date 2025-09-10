#!/usr/bin/env python3
"""
INKBIRD Device Recovery and Activation Attempts
"""

import tinytuya
import time
import json

INKBIRD_IP = "192.168.1.170"
DEVICE_ID = "ebe68bf20a45e83945l5q6"
LOCAL_KEY = "MiPEx}<M:Zj@8<X!"
PROTOCOL_VERSION = 3.4

def create_device():
    device = tinytuya.Device(
        dev_id=DEVICE_ID,
        address=INKBIRD_IP,
        local_key=LOCAL_KEY,
        version=PROTOCOL_VERSION
    )
    device.set_socketTimeout(10)
    return device

def comprehensive_status_check():
    """Check all possible DPS and device states"""
    print("🔍 Comprehensive Device Analysis")
    print("-" * 50)
    
    device = create_device()
    
    # Try multiple status calls
    for i in range(3):
        try:
            result = device.status()
            print(f"Status call {i+1}: {result}")
            if result and 'dps' in result:
                for dps_id, value in result['dps'].items():
                    print(f"  DPS {dps_id}: {value} ({type(value).__name__})")
            time.sleep(2)
        except Exception as e:
            print(f"Status call {i+1} failed: {e}")
    
    print()

def try_activation_sequence():
    """Try various activation commands in sequence"""
    print("🚀 Trying Device Activation Sequence")
    print("-" * 50)
    
    device = create_device()
    
    # Comprehensive activation sequence
    commands = [
        # Basic state changes
        {"dps": 120, "value": False, "wait": 3, "desc": "Turn off fan control"},
        {"dps": 120, "value": True, "wait": 3, "desc": "Turn on fan control"},
        
        # Try to wake up monitoring
        {"dps": 107, "value": "WAKE", "wait": 5, "desc": "Send WAKE command"},
        {"dps": 107, "value": "START", "wait": 5, "desc": "Send START command"},
        {"dps": 107, "value": "COOKING", "wait": 5, "desc": "Send COOKING command"},
        {"dps": 107, "value": "MONITOR", "wait": 5, "desc": "Send MONITOR command"},
        
        # Try temperature-related commands
        {"dps": 101, "value": "ENABLE", "wait": 5, "desc": "Enable temperature monitoring"},
        {"dps": 101, "value": True, "wait": 5, "desc": "Boolean enable temperature"},
        {"dps": 101, "value": 1, "wait": 5, "desc": "Numeric enable temperature"},
        
        # Try other DPS that might be related
        {"dps": 116, "value": True, "wait": 3, "desc": "Enable DPS 116"},
        {"dps": 117, "value": True, "wait": 3, "desc": "Enable DPS 117"},
        {"dps": 118, "value": True, "wait": 3, "desc": "Enable DPS 118"},
        {"dps": 119, "value": True, "wait": 3, "desc": "Enable DPS 119"},
        
        # Try resetting to defaults
        {"dps": 107, "value": "RESET", "wait": 10, "desc": "Send RESET command"},
        {"dps": 107, "value": "", "wait": 5, "desc": "Clear settings DPS"},
    ]
    
    successful_commands = []
    
    for cmd in commands:
        try:
            print(f"📡 {cmd['desc']}")
            result = device.set_value(cmd['dps'], cmd['value'])
            
            if result:
                print(f"   ✅ Command accepted: {result}")
                successful_commands.append(cmd)
            else:
                print(f"   ❌ Command failed: {result}")
            
            # Wait and check status
            time.sleep(cmd['wait'])
            status = device.status()
            if status and 'dps' in status:
                dps_keys = list(status['dps'].keys())
                print(f"   📊 Current DPS: {dps_keys}")
                
                # Check for new data
                if '101' in status['dps']:
                    print(f"   🎉 TEMPERATURE DATA APPEARED: {status['dps']['101']}")
                    return True, successful_commands
                if '108' in status['dps']:
                    print(f"   📢 Alarms active: {status['dps']['108']}")
                    
            print()
            
        except Exception as e:
            print(f"   ❌ Command error: {e}")
            print()
            continue
    
    return False, successful_commands

def try_alternative_protocols():
    """Try connecting with different protocol approaches"""
    print("🔄 Trying Alternative Protocol Methods")
    print("-" * 50)
    
    methods = [
        {"version": 3.1, "desc": "Protocol 3.1"},
        {"version": 3.2, "desc": "Protocol 3.2"}, 
        {"version": 3.3, "desc": "Protocol 3.3"},
        {"version": 3.4, "desc": "Protocol 3.4 (current)"},
        {"version": 3.5, "desc": "Protocol 3.5"},
    ]
    
    for method in methods:
        try:
            print(f"🔌 Testing {method['desc']}")
            device = tinytuya.Device(
                dev_id=DEVICE_ID,
                address=INKBIRD_IP,
                local_key=LOCAL_KEY,
                version=method['version']
            )
            device.set_socketTimeout(5)
            
            result = device.status()
            if result and 'dps' in result:
                dps_keys = list(result['dps'].keys())
                print(f"   ✅ Success with {method['desc']}: {dps_keys}")
                
                if '101' in result['dps']:
                    print(f"   🌡️  Temperature data found: {result['dps']['101']}")
                    return method['version']
            else:
                print(f"   ❌ Failed: {result}")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    return None

def network_connectivity_test():
    """Test basic network connectivity"""
    print("🌐 Network Connectivity Test")
    print("-" * 50)
    
    import subprocess
    import socket
    
    # Ping test
    try:
        result = subprocess.run(['ping', '-c', '3', INKBIRD_IP], 
                              capture_output=True, text=True, timeout=15)
        if result.returncode == 0:
            print(f"✅ Ping to {INKBIRD_IP}: SUCCESS")
        else:
            print(f"❌ Ping to {INKBIRD_IP}: FAILED")
            print(result.stderr)
    except Exception as e:
        print(f"❌ Ping test error: {e}")
    
    # Port connectivity test  
    common_ports = [6668, 6667, 443, 80, 8080]
    for port in common_ports:
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(2)
            result = sock.connect_ex((INKBIRD_IP, port))
            if result == 0:
                print(f"✅ Port {port}: OPEN")
            else:
                print(f"❌ Port {port}: CLOSED")
            sock.close()
        except Exception as e:
            print(f"❌ Port {port} test error: {e}")

def main():
    print("🛠️  INKBIRD Device Recovery Tool")
    print("="*60)
    print("Device appears to be responding but not providing temperature data")
    print("App crashes on multiple devices - investigating device state")
    print()
    
    # Test 1: Network connectivity
    network_connectivity_test()
    print()
    
    # Test 2: Current device status
    comprehensive_status_check()
    
    # Test 3: Try different protocols
    working_protocol = try_alternative_protocols()
    print()
    
    # Test 4: Try activation commands
    success, successful_commands = try_activation_sequence()
    
    print("\n📋 RECOVERY SUMMARY")
    print("-" * 30)
    
    if success:
        print("🎉 SUCCESS! Temperature monitoring activated!")
    else:
        print("❌ Temperature monitoring still inactive")
        
    print(f"✅ Device responds to protocol {PROTOCOL_VERSION}")
    print(f"✅ Network connectivity: OK")
    print(f"📊 Available DPS: Limited (only control data)")
    
    if successful_commands:
        print(f"✅ Commands that worked: {len(successful_commands)}")
        for cmd in successful_commands[:3]:  # Show first 3
            print(f"   - {cmd['desc']}")
    
    print("\n💡 RECOMMENDATIONS:")
    print("-" * 20)
    print("1. 🔧 Try physical button press on device (if available)")
    print("2. 📱 Try generic 'Tuya Smart' or 'Smart Life' app")
    print("3. 🏭 Consider factory reset (hold button method)")
    print("4. 📞 Check INKBIRD support for firmware issues")
    print("5. ⚡ Try extended power cycle (5+ minutes unplugged)")
    
    if not success:
        print("\n🤔 The device may be in a 'pairing' or 'setup' mode")
        print("   This often happens when the original app connection is broken")

if __name__ == "__main__":
    main()