# INKBIRD Device Credential Discovery Guide

## Overview
This guide documents the exact step-by-step process to discover all necessary credentials for INKBIRD ISC-027BW BBQ temperature controllers using the Tuya protocol.

## Required Credentials
To control an INKBIRD device, you need:
- **Device ID** - Unique identifier from Tuya cloud
- **Local Key** - 16-character encryption key
- **IP Address** - Local network address of device
- **Protocol Version** - Usually 3.4 for newer devices

## Method 1: ADB Logcat Capture (RECOMMENDED)

### Prerequisites
- Android phone with INKBIRD app installed
- Device already paired in INKBIRD app (NOT during initial setup)
- Developer Options enabled on phone
- USB Debugging or Wireless Debugging enabled
- ADB (Android Debug Bridge) installed on computer

### Step 1: Enable ADB Connection

#### Option A: USB Connection
```bash
# Connect phone via USB
adb devices
# Should show your device
```

#### Option B: Wireless Connection
1. On phone: Settings → Developer Options → Wireless debugging
2. Enable "Wireless debugging"
3. Tap "Pair device with pairing code"
4. Note the IP:port and pairing code
5. On computer:
```bash
adb pair [IP]:[PORT]
# Enter pairing code when prompted
adb connect [IP]:[PORT]
adb devices  # Verify connection
```

### Step 2: Start Network Device Scan
First, discover the device ID and IP address:

```bash
# Create Python script to scan network
cat > scan_devices.py << 'EOF'
#!/usr/bin/env python3
import tinytuya

print("🔍 Scanning for Tuya devices on network...")
devices = tinytuya.deviceScan(False, 20)

print(f"\n📡 Found {len(devices)} devices:")
for ip, device in devices.items():
    print(f"  IP: {ip}")
    print(f"  Device ID: {device['gwId']}")
    print(f"  Version: {device['version']}")
    print(f"  ---")
EOF

python3 scan_devices.py
```

**Example Output:**
```
📡 Found 1 devices:
  IP: 192.168.1.130
  Device ID: ebc0610b72579615a2k0tj
  Version: 3.4
```

### Step 3: Capture Local Key via ADB Logcat

#### Start Log Capture
```bash
# Start capturing logs that contain key information
adb logcat | grep -i "key\|tuya\|localkey\|inkbird\|[YOUR_DEVICE_ID]" > inkbird_key_capture.log &

# Alternative: More specific filter
adb logcat | grep -E "(localkey|localKey|local_key)" > inkbird_key_capture.log &
```

#### Trigger App Communication
1. **Open INKBIRD app** on your phone
2. **Navigate to your device** (should already be paired)
3. **Interact with device:**
   - View temperature readings
   - Check device settings
   - Pull down to refresh device list
   - Navigate between app screens
4. **Wait 30-60 seconds** for full sync with Tuya cloud

#### Stop and Analyze Logs
```bash
# Stop log capture (Ctrl+C or kill background process)
pkill -f "adb logcat"

# Search for local key
grep -i "localkey" inkbird_key_capture.log
```

**Expected Output:**
```
09-10 23:49:08.804 13295 13307 D Thing-Network: [ConnectDeviceWithHandShake:1072]localkey: A98c$I}yH-S]T2f*
```

### Step 4: Test Discovered Credentials

```bash
# Create test script
cat > test_credentials.py << 'EOF'
#!/usr/bin/env python3
import tinytuya
import json

# Replace with your discovered values
DEVICE_ID = "ebc0610b72579615a2k0tj"
LOCAL_KEY = "A98c$I}yH-S]T2f*"  
IP_ADDRESS = "192.168.1.130"
VERSION = 3.4

print(f"🔑 Testing credentials...")
print(f"Device ID: {DEVICE_ID}")
print(f"Local Key: {LOCAL_KEY}")
print(f"IP: {IP_ADDRESS}")

device = tinytuya.Device(
    dev_id=DEVICE_ID,
    address=IP_ADDRESS,
    local_key=LOCAL_KEY,
    version=VERSION
)
device.set_socketTimeout(5)

try:
    response = device.status()
    if response and isinstance(response, dict) and 'dps' in response:
        print(f"✅ SUCCESS! Device responded correctly")
        print(f"📊 Status: {json.dumps(response, indent=2)}")
        
        # Save working config
        config = {
            'device_id': DEVICE_ID,
            'local_key': LOCAL_KEY,
            'ip': IP_ADDRESS,
            'version': VERSION,
            'status': 'SUCCESS',
            'response': response
        }
        
        with open('WORKING_CREDENTIALS.json', 'w') as f:
            json.dump(config, f, indent=2)
        print(f"💾 Saved to WORKING_CREDENTIALS.json")
    else:
        print(f"❌ Invalid response: {response}")
except Exception as e:
    print(f"❌ Connection failed: {e}")
EOF

python3 test_credentials.py
```

## Method 2: Charles Proxy (Alternative - Limited by Certificate Pinning)

### Prerequisites
- Charles Proxy installed
- Phone and computer on same network
- INKBIRD app may block this method due to certificate pinning

### Process
1. **Configure Charles:**
   - Enable SSL Proxying for `*.api-inkbird.com`
   - Install Charles certificate on phone
   
2. **Configure Phone:**
   - Set manual proxy to Charles IP:8888
   - Install Charles root certificate

3. **Capture Traffic:**
   - Use INKBIRD app
   - Look for JSON responses containing `localKey` field

**Note:** Modern INKBIRD apps use certificate pinning which blocks this method.

## Method 3: APK Analysis (Advanced)

### Prerequisites
- APK decompilation tools (jadx, apktool)
- Rooted Android device (optional)

### Process
1. Extract INKBIRD APK
2. Decompile with jadx
3. Search for hardcoded keys or key generation algorithms
4. Analyze Tuya SDK integration

**Note:** This method is complex and may not yield results if keys are server-generated.

## Successful Discovery Examples

### Example 1: Original Device
```json
{
  "device_id": "ebe68bf20a45e83945l5q6",
  "local_key": "MiPEx}<M:Zj@8<X!",
  "ip": "192.168.1.170",
  "version": 3.3,
  "mac": "d8c80ceb0832"
}
```

### Example 2: New Device (This Guide)
```json
{
  "device_id": "ebc0610b72579615a2k0tj",
  "local_key": "A98c$I}yH-S]T2f*",
  "ip": "192.168.1.130", 
  "version": 3.4,
  "mac": "D8-C8-0C-EB-02-3C"
}
```

## Troubleshooting

### ADB Connection Issues
```bash
# Kill ADB server and restart
adb kill-server
adb start-server
adb devices

# For wireless: Re-enable debugging on phone
# Settings → Developer Options → Wireless debugging (toggle off/on)
```

### No Local Key in Logs
- Ensure device is already paired (not during initial setup)
- Try different app interactions (settings, refresh, etc.)
- Increase capture time (2-3 minutes)
- Check for different log patterns: `localKey`, `local_key`, `deviceKey`

### Device Connection Fails
- Verify IP address with network scan
- Check device is on same network
- Confirm protocol version (3.3 vs 3.4)
- Validate 16-character local key format

## Important Notes

### Timing
- **Device must be pre-paired** - key appears during cloud sync, not initial pairing
- **Normal operation** - capture during regular app usage, not setup
- **Cloud sync** - key retrieved from Tuya servers, not generated locally

### Security
- Local keys are device-specific and tied to your Tuya account
- Keys change if device is factory reset and re-paired
- Keys are encrypted in transit but visible in Android logs

### Legal
- This method is for legitimate reverse engineering of your own devices
- Comply with local laws regarding device analysis
- Respect manufacturer terms of service

## Integration

Once credentials are discovered, use them with:
- TinyTuya Python library
- Custom monitoring dashboards
- Home automation systems
- Data logging applications

See `app.py` and `docker_app.py` for example implementations.