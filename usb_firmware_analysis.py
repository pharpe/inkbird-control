#!/usr/bin/env python3
"""
INKBIRD USB-C Firmware Analysis Tool
Analyzes USB-C connection to extract firmware or find debug interfaces
"""

import subprocess
import time
import os
import serial
import serial.tools.list_ports

def check_usb_devices():
    """Check what USB devices are detected"""
    print("🔌 USB Device Detection")
    print("-" * 40)
    
    try:
        # List USB devices
        result = subprocess.run(['lsusb', '-v'], capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            print("USB Devices Found:")
            print(result.stdout)
        else:
            print("❌ lsusb failed or not available")
    except Exception as e:
        print(f"❌ USB detection error: {e}")
    
    try:
        # Check dmesg for recent USB events
        result = subprocess.run(['dmesg', '|', 'tail', '-20'], shell=True, capture_output=True, text=True)
        print(f"\nRecent kernel messages:")
        print(result.stdout)
    except Exception as e:
        print(f"❌ dmesg error: {e}")

def scan_serial_ports():
    """Scan for serial ports that might be the INKBIRD"""
    print("\n📡 Serial Port Scan")
    print("-" * 40)
    
    ports = serial.tools.list_ports.comports()
    inkbird_ports = []
    
    for port in ports:
        print(f"Found: {port.device}")
        print(f"  Description: {port.description}")
        print(f"  Hardware ID: {port.hwid}")
        
        # Look for potential INKBIRD identifiers
        description_lower = port.description.lower()
        hwid_lower = port.hwid.lower()
        
        if any(keyword in description_lower or keyword in hwid_lower for keyword in 
               ['cp210', 'ch340', 'ftdi', 'usb-serial', 'uart', 'inkbird']):
            inkbird_ports.append(port.device)
            print(f"  🎯 POTENTIAL INKBIRD PORT")
        print()
    
    return inkbird_ports

def test_serial_console(port, baud_rates=[9600, 19200, 38400, 57600, 115200]):
    """Test serial console access at different baud rates"""
    print(f"\n🖥️ Testing Serial Console: {port}")
    print("-" * 40)
    
    for baud in baud_rates:
        try:
            print(f"Testing {baud} baud...")
            ser = serial.Serial(port, baud, timeout=2)
            
            # Send common commands
            test_commands = [
                b'\r\n',  # Just enter
                b'help\r\n',
                b'?\r\n', 
                b'version\r\n',
                b'info\r\n',
                b'status\r\n',
                b'debug\r\n'
            ]
            
            for cmd in test_commands:
                ser.write(cmd)
                time.sleep(0.5)
                
                # Read response
                if ser.in_waiting > 0:
                    response = ser.read(ser.in_waiting)
                    if response:
                        print(f"  📨 Response to {cmd.decode().strip()}: {response}")
                        
                        # Look for bootloader/debug indicators
                        response_str = response.decode(errors='ignore').lower()
                        if any(keyword in response_str for keyword in 
                               ['boot', 'loader', 'debug', 'console', 'shell', 'cmd', 'version']):
                            print(f"  🎯 POTENTIAL DEBUG CONSOLE FOUND at {baud} baud!")
                            return (port, baud, response)
            
            ser.close()
            
        except Exception as e:
            print(f"  ❌ {baud} baud failed: {e}")
    
    return None

def try_firmware_commands(port, baud):
    """Try common firmware/bootloader commands"""
    print(f"\n💾 Firmware Command Testing")
    print("-" * 40)
    
    try:
        ser = serial.Serial(port, baud, timeout=5)
        
        # Common firmware/bootloader commands
        firmware_commands = [
            b'printenv\r\n',      # U-Boot environment
            b'md 0x0\r\n',        # Memory dump
            b'version\r\n',       # Version info  
            b'bdinfo\r\n',        # Board info
            b'flinfo\r\n',        # Flash info
            b'iminfo\r\n',        # Image info
            b'reset\r\n',         # Reset (be careful!)
            b'download\r\n',      # Download mode
            b'upload\r\n',        # Upload mode
        ]
        
        for cmd in firmware_commands:
            print(f"Trying: {cmd.decode().strip()}")
            ser.write(cmd)
            time.sleep(1)
            
            if ser.in_waiting > 0:
                response = ser.read(ser.in_waiting)
                print(f"  Response: {response.decode(errors='ignore')}")
                
                # Check for firmware dump capabilities
                response_str = response.decode(errors='ignore').lower()
                if any(keyword in response_str for keyword in 
                       ['flash', 'memory', 'dump', 'download', 'firmware']):
                    print(f"  🎯 POTENTIAL FIRMWARE ACCESS!")
            
            time.sleep(0.5)
        
        ser.close()
        
    except Exception as e:
        print(f"❌ Firmware command testing failed: {e}")

def main():
    print("💾 INKBIRD USB-C Firmware Analysis")
    print("=" * 50)
    print("This tool analyzes the USB-C connection for:")
    print("🔍 Debug interfaces")
    print("💾 Firmware access")
    print("🖥️ Serial consoles") 
    print("⚙️ Bootloader access")
    print()
    
    print("🔌 Connect INKBIRD via USB-C cable now...")
    input("Press Enter when connected...")
    
    # Step 1: Check USB devices
    check_usb_devices()
    
    # Step 2: Scan serial ports
    potential_ports = scan_serial_ports()
    
    if not potential_ports:
        print("❌ No potential INKBIRD serial ports found")
        print("💡 The USB-C might be power-only")
        return
    
    # Step 3: Test serial consoles
    debug_console = None
    for port in potential_ports:
        result = test_serial_console(port)
        if result:
            debug_console = result
            break
    
    if debug_console:
        port, baud, response = debug_console
        print(f"\n🎊 DEBUG CONSOLE FOUND!")
        print(f"Port: {port}")
        print(f"Baud: {baud}")
        print(f"Response: {response}")
        
        # Try firmware commands
        try_firmware_commands(port, baud)
        
    else:
        print("\n❌ No debug console found")
        print("💡 USB-C might be:")
        print("   - Power only")
        print("   - Requires special driver")
        print("   - Different protocol")
    
    print(f"\n📋 SUMMARY:")
    print("If debug console found:")
    print("✅ Can potentially extract firmware")
    print("✅ Can access bootloader") 
    print("✅ Much safer than protocol reverse engineering")
    print()
    print("If no console:")
    print("❓ USB-C might be power only")
    print("❓ May need different tools/drivers")

if __name__ == "__main__":
    main()