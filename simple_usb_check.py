#!/usr/bin/env python3
"""
Simple USB-C analysis for INKBIRD device
"""

import os
import glob
import serial.tools.list_ports

def check_usb_devices():
    """Check for USB devices in /dev"""
    print("🔌 USB/Serial Device Check")
    print("-" * 40)
    
    # Check for serial devices
    serial_devices = []
    
    for pattern in ['/dev/ttyUSB*', '/dev/ttyACM*', '/dev/ttyS*']:
        devices = glob.glob(pattern)
        serial_devices.extend(devices)
    
    if serial_devices:
        print(f"Found serial devices: {serial_devices}")
        return serial_devices
    else:
        print("No serial devices found in /dev/")
        return []

def check_serial_ports():
    """Use pyserial to detect ports"""
    print("\n📡 PySerial Port Detection")
    print("-" * 40)
    
    try:
        ports = serial.tools.list_ports.comports()
        
        if not ports:
            print("No serial ports detected")
            return []
        
        detected_ports = []
        for port in ports:
            print(f"Port: {port.device}")
            print(f"  Description: {port.description}")
            print(f"  Hardware ID: {port.hwid}")
            detected_ports.append(port.device)
            print()
        
        return detected_ports
        
    except Exception as e:
        print(f"Error detecting ports: {e}")
        return []

def main():
    print("💾 Simple INKBIRD USB Analysis")
    print("=" * 40)
    print("Looking for USB-C connection to INKBIRD device...")
    print()
    
    # Method 1: Check /dev for devices
    dev_devices = check_usb_devices()
    
    # Method 2: Use pyserial
    serial_ports = check_serial_ports()
    
    all_ports = list(set(dev_devices + serial_ports))
    
    if all_ports:
        print(f"🎯 Found potential devices: {all_ports}")
        print("\nNext steps:")
        print("1. Connect via screen or minicom:")
        for port in all_ports[:3]:  # Show first 3
            print(f"   screen {port} 115200")
        print("2. Try common baud rates: 9600, 19200, 38400, 57600, 115200")
        print("3. Send commands: help, version, info, status")
    else:
        print("❌ No USB/serial devices found")
        print("💡 The USB-C port might be:")
        print("   - Power only") 
        print("   - Not connected")
        print("   - Requires special driver")

if __name__ == "__main__":
    main()