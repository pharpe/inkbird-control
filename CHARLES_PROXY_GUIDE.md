
# Charles Proxy Setup for INKBIRD App

## 1. Install Charles Proxy
- Download from https://www.charlesproxy.com/
- Install on your computer

## 2. Configure Charles
1. Open Charles Proxy
2. Go to Proxy -> Proxy Settings
3. Set port to 8888 (default)
4. Check "Enable transparent HTTP proxying"

## 3. Install SSL Certificate
1. In Charles: Help -> SSL Proxying -> Install Charles Root Certificate on a Mobile Device
2. Follow instructions to install certificate on your phone
3. In Charles: Proxy -> SSL Proxying Settings -> Add Location
4. Host: *.tuyaeu.com, *.tuyaus.com, *.tuyacn.com (or use * for all)

## 4. Configure Phone
1. Go to WiFi settings on your phone
2. Long press your WiFi network -> Modify Network
3. Advanced Options -> Proxy -> Manual
4. Proxy hostname: [Your Computer's IP]
5. Proxy port: 8888

## 5. Capture INKBIRD Traffic
1. Clear Charles session (Session -> Clear)
2. Start recording (Record button)
3. Open INKBIRD app on phone
4. Connect to your ISC-027BW device
5. Watch Charles for API calls

## 6. What to Look For
- Requests to Tuya domains (*.tuyaeu.com, etc.)
- JSON responses containing device configuration
- Look for fields: "localKey", "local_key", "deviceKey"
- 16-character hex strings in device data

## 7. Common API Endpoints
- Device list: /v1.0/devices
- Device details: /v1.0/devices/{device_id}
- Device configuration: /v1.0/devices/{device_id}/specification

The local key will appear in the device configuration response!
