# INKBIRD Control - Quick Start Guide

## Current Working Configuration (2025-09-10)

### Device Credentials
```json
{
  "device_id": "ebc0610b72579615a2k0tj",
  "local_key": "A98c$I}yH-S]T2f*",
  "ip_address": "192.168.1.130",
  "protocol_version": 3.4,
  "mac_address": "D8-C8-0C-EB-02-3C"
}
```

## Immediate Usage

### Test Device Connection
```bash
# Quick test
python3 -c "
import tinytuya
device = tinytuya.Device('ebc0610b72579615a2k0tj', '192.168.1.130', 'A98c\$I}yH-S]T2f*', 3.4)
print(device.status())
"
```

### Start Monitoring Dashboard
```bash
# Install dependencies
pip3 install flask tinytuya

# Run web dashboard
python3 app.py
# Access at http://localhost:5000
```

### Docker Deployment
```bash
# Build and run container
docker-compose up -d

# Check logs
docker-compose logs -f
```

## Key Discovery Process (If Needed for New Device)

### 1. Find Device ID and IP
```bash
python3 -c "import tinytuya; print(tinytuya.deviceScan())"
```

### 2. Capture Local Key via ADB
```bash
# Connect phone with INKBIRD app
adb connect [PHONE_IP]:[PORT]

# Start capture
adb logcat | grep -i "localkey" > capture.log &

# Use INKBIRD app for 60 seconds, then:
pkill -f "adb logcat"
grep "localkey" capture.log
```

### 3. Test Credentials
```bash
python3 test_single_key.py [DISCOVERED_KEY]
```

## Files Overview

- `CREDENTIAL_DISCOVERY_GUIDE.md` - Complete discovery methodology
- `CURRENT_WORKING_CREDENTIALS.json` - Current device config
- `app.py` - Flask web dashboard
- `docker-compose.yml` - Container deployment
- `test_single_key.py` - Credential testing

## Project Status: ✅ OPERATIONAL

Device credentials discovered and verified working. Dashboard ready for deployment.