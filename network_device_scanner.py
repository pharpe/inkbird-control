#!/usr/bin/env python3
"""
Network scanner to find INKBIRD device in different states
"""

import socket
import threading
import time
from concurrent.futures import ThreadPoolExecutor

def scan_port(ip, port, timeout=2):
    """Check if a specific port is open"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((ip, port))
        sock.close()
        return port if result == 0 else None
    except:
        return None

def scan_device_ports(ip):
    """Scan common Tuya/IoT device ports"""
    ports = [
        6666, 6667, 6668,  # Common Tuya ports
        80, 443, 8080,     # HTTP/HTTPS
        1883, 8883,        # MQTT
        53, 5353,          # DNS/mDNS  
        23, 22, 21,        # Telnet/SSH/FTP
        502, 1024, 4001,   # Industrial protocols
        8000, 8001, 8888   # Common device webservers
    ]
    
    print(f"🔍 Scanning {ip} for open ports...")
    open_ports = []
    
    with ThreadPoolExecutor(max_workers=20) as executor:
        futures = [executor.submit(scan_port, ip, port) for port in ports]
        for future in futures:
            result = future.result()
            if result:
                open_ports.append(result)
    
    return sorted(open_ports)

def ping_device(ip):
    """Test basic ping connectivity"""
    import subprocess
    try:
        result = subprocess.run(['ping', '-c', '1', '-W', '2', ip], 
                               capture_output=True, text=True)
        return result.returncode == 0
    except:
        return False

def scan_network_range():
    """Scan network for devices that might be the INKBIRD"""
    print("🌐 Scanning Network for INKBIRD Device")
    print("=" * 50)
    
    # Get local network range
    hostname = socket.gethostname()
    local_ip = socket.gethostbyname(hostname)
    
    # Assume /24 subnet
    network_base = '.'.join(local_ip.split('.')[:-1]) + '.'
    print(f"Scanning network: {network_base}1-254")
    
    live_devices = []
    
    # Ping sweep
    print("📡 Ping sweep...")
    with ThreadPoolExecutor(max_workers=50) as executor:
        futures = []
        for i in range(1, 255):
            ip = f"{network_base}{i}"
            futures.append(executor.submit(ping_device, ip))
        
        for i, future in enumerate(futures, 1):
            ip = f"{network_base}{i}"
            if future.result():
                live_devices.append(ip)
                print(f"✅ {ip} - ALIVE")
    
    print(f"\n📋 Found {len(live_devices)} live devices")
    
    # Port scan live devices
    potential_inkbird = []
    for ip in live_devices:
        open_ports = scan_device_ports(ip)
        if open_ports:
            print(f"\n🔍 {ip} - Ports: {open_ports}")
            
            # Check if it looks like IoT device
            tuya_ports = [p for p in open_ports if p in [6666, 6667, 6668]]
            if tuya_ports:
                potential_inkbird.append((ip, open_ports))
                print(f"   🎯 POTENTIAL INKBIRD (Tuya ports: {tuya_ports})")
    
    return potential_inkbird

def main():
    print("🔍 INKBIRD Device Network Scanner")
    print("=" * 40)
    print("This will help find the device even if it's in error state")
    print()
    
    # First check known IP
    known_ip = "192.168.1.170"
    print(f"🎯 Checking known IP: {known_ip}")
    
    if ping_device(known_ip):
        print(f"✅ {known_ip} responds to ping")
        ports = scan_device_ports(known_ip)
        if ports:
            print(f"🔍 Open ports: {ports}")
            tuya_ports = [p for p in ports if p in [6666, 6667, 6668]]
            if tuya_ports:
                print(f"✅ Tuya protocol ports found: {tuya_ports}")
            else:
                print("❓ No Tuya ports open - device may be in error state")
        else:
            print("❌ No ports responding")
    else:
        print(f"❌ {known_ip} not responding to ping")
        print("🔍 Scanning network for device...")
        potential_devices = scan_network_range()
        
        if potential_devices:
            print(f"\n🎯 Potential INKBIRD devices found:")
            for ip, ports in potential_devices:
                print(f"   {ip} - Ports: {ports}")
        else:
            print("❌ No IoT devices found on network")
    
    print(f"\n💡 Next Steps:")
    print("1. If device found with different IP, update configuration")
    print("2. If no Tuya ports open, device needs factory reset")
    print("3. If device not found, check WiFi connection")

if __name__ == "__main__":
    main()