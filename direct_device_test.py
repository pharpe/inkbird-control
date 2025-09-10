#!/usr/bin/env python3
"""
Direct INKBIRD device communication test
Try to communicate with the INKBIRD device without cloud credentials
"""

import tinytuya
import socket
import json
import time

# Known INKBIRD device info
INKBIRD_IP = "192.168.1.170"
INKBIRD_MAC = "D8:C8:0C:EB:08:32"

def test_direct_connection():
    """Try to connect directly using common device IDs and keys"""
    print(f"🎯 Testing direct connection to INKBIRD at {INKBIRD_IP}...")
    
    # Common default device IDs and keys for testing
    # These are typical patterns, we might need to sniff the actual values
    test_configs = [
        {"device_id": "d8c80ceb0832", "local_key": "1234567890123456"},  # MAC without colons
        {"device_id": "D8C80CEB0832", "local_key": "1234567890123456"},  # MAC uppercase
        {"device_id": "bf0000000000000000000000", "local_key": "0123456789abcdef"},  # Common test patterns
    ]
    
    for i, config in enumerate(test_configs):
        print(f"\n📡 Test {i+1}: ID={config['device_id']}, Key={config['local_key'][:8]}...")
        
        try:
            device = tinytuya.Device(
                dev_id=config['device_id'],
                address=INKBIRD_IP,
                local_key=config['local_key'],
                version=3.3
            )
            
            # Try to get status
            status = device.status()
            print(f"✅ Success! Status: {status}")
            return True, config, status
            
        except Exception as e:
            print(f"❌ Failed: {e}")
    
    return False, None, None

def sniff_tuya_packets():
    """Try to capture and analyze Tuya protocol packets"""
    print(f"\n🔍 Attempting to sniff Tuya packets from {INKBIRD_IP}...")
    
    try:
        # Create a raw socket to listen for packets
        # This requires running as root or with appropriate permissions
        import struct
        
        # Try UDP port 6667 (from network analysis)
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(('', 6667))
        sock.settimeout(10)
        
        print("👂 Listening for UDP packets on port 6667...")
        
        for i in range(5):  # Listen for 5 packets or timeout
            try:
                data, addr = sock.recvfrom(1024)
                if addr[0] == INKBIRD_IP:
                    print(f"📦 Packet from INKBIRD: {data.hex()}")
                    print(f"   Raw: {data}")
                    
                    # Try to decode as Tuya protocol
                    if len(data) > 20:
                        # Tuya packet structure: prefix(4) + seqno(4) + cmd(4) + length(4) + data + crc(4) + suffix(4)
                        if data.startswith(b'\x00\x00U\xaa'):  # Tuya prefix
                            print("✅ Looks like Tuya protocol!")
                            cmd = struct.unpack('>I', data[8:12])[0]
                            length = struct.unpack('>I', data[12:16])[0]
                            print(f"   Command: 0x{cmd:08x}")
                            print(f"   Length: {length}")
                            
                else:
                    print(f"📦 Packet from {addr[0]}: {data[:50]}...")
                    
            except socket.timeout:
                print("⏰ No packets received")
                break
        
        sock.close()
        return True
        
    except PermissionError:
        print("❌ Need root permissions for packet sniffing")
        return False
    except Exception as e:
        print(f"❌ Packet sniffing failed: {e}")
        return False

def probe_tuya_ports():
    """Probe common Tuya ports on the INKBIRD device"""
    print(f"\n🔍 Probing Tuya ports on {INKBIRD_IP}...")
    
    # Common Tuya ports
    ports = [6667, 6668, 1883, 8883, 80, 443, 8080]
    open_ports = []
    
    for port in ports:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2)
        
        try:
            result = sock.connect_ex((INKBIRD_IP, port))
            if result == 0:
                print(f"✅ Port {port} is OPEN")
                open_ports.append(port)
            else:
                print(f"❌ Port {port} is closed")
        except Exception as e:
            print(f"❌ Port {port} error: {e}")
        finally:
            sock.close()
    
    return open_ports

def analyze_tuya_protocol():
    """Try to understand the Tuya protocol used by INKBIRD"""
    print(f"\n🔬 Analyzing Tuya protocol for INKBIRD...")
    
    # From our packet analysis, we know:
    # - Device communicates with 50.112.167.160:8883 (MQTT)
    # - Local UDP on port 6667
    
    print("📋 Known protocol info from packet analysis:")
    print("   - MQTT server: 50.112.167.160:8883")
    print("   - Local UDP: port 6667")
    print("   - Device MAC: D8:C8:0C:EB:08:32")
    print("   - Device IP: 192.168.1.170")
    
    # Try to determine the device ID pattern
    # Tuya device IDs are often based on MAC address or other identifiers
    mac_no_colons = INKBIRD_MAC.replace(":", "").lower()
    mac_no_colons_upper = INKBIRD_MAC.replace(":", "").upper()
    
    print(f"\n🆔 Possible device ID patterns:")
    print(f"   - MAC based: {mac_no_colons}")
    print(f"   - MAC upper: {mac_no_colons_upper}")
    print(f"   - MAC with prefix: bf{mac_no_colons}")
    
    return {
        "mqtt_server": "50.112.167.160",
        "mqtt_port": 8883,
        "udp_port": 6667,
        "possible_device_ids": [mac_no_colons, mac_no_colons_upper, f"bf{mac_no_colons}"]
    }

if __name__ == "__main__":
    print("🚀 INKBIRD Direct Device Test")
    print("=" * 50)
    
    # Test 1: Analyze what we know
    protocol_info = analyze_tuya_protocol()
    
    # Test 2: Probe ports
    open_ports = probe_tuya_ports()
    
    # Test 3: Try direct connection
    success, config, status = test_direct_connection()
    
    if success:
        print(f"\n🎉 SUCCESS! Found working configuration:")
        print(f"   Device ID: {config['device_id']}")
        print(f"   Local Key: {config['local_key']}")
        print(f"   Status: {status}")
        
        # Save successful config
        with open("inkbird_config.json", "w") as f:
            json.dump({
                "device_id": config['device_id'],
                "local_key": config['local_key'],
                "ip": INKBIRD_IP,
                "status": status
            }, f, indent=2)
        print("💾 Configuration saved to inkbird_config.json")
    
    # Test 4: Try packet sniffing
    if not success:
        print("\n🔍 Trying packet analysis...")
        sniff_tuya_packets()
    
    print("\n🏁 Direct device test complete!")
    
    if not success:
        print("\n💡 Next steps:")
        print("1. We need the actual Device ID and Local Key")
        print("2. These might be in the app's local storage or config files")
        print("3. Or we need to intercept them during device communication")
        print("4. Try running the INKBIRD app and monitoring network traffic")