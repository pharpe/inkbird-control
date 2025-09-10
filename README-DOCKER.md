# INKBIRD Monitor - Docker Deployment for Unraid

This Docker container provides a web dashboard for monitoring and controlling INKBIRD ISC-027BW BBQ smoker controllers using the Tuya IoT protocol.

## Features

- 🔥 Real-time device monitoring
- 📊 Web dashboard with live updates
- 🎛️ Remote device control (DPS 120 toggle)
- 🚨 Alarm status decoding and display
- 💾 SQLite database for data logging
- 📈 Historical data collection
- 🔄 Auto-refresh every 60 seconds
- ❤️ Built-in health checks

## Quick Start

### 1. Copy Files to Unraid

Upload these files to your Unraid server:
- `Dockerfile`
- `docker_app.py`
- `requirements.txt`
- `docker-compose.yml`

### 2. Update Device Configuration

Edit `docker-compose.yml` with your device details:

```yaml
environment:
  - INKBIRD_IP=YOUR_DEVICE_IP_HERE
  - DEVICE_ID=YOUR_DEVICE_ID_HERE
  - LOCAL_KEY=YOUR_LOCAL_KEY_HERE
```

### 3. Deploy Container

```bash
# Build and run
docker-compose up -d

# Or build manually
docker build -t inkbird-monitor .
docker run -d --name inkbird-monitor -p 8080:5000 -v $(pwd)/data:/app/data inkbird-monitor
```

### 4. Access Dashboard

Open http://YOUR_UNRAID_IP:8080 in your browser

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `INKBIRD_IP` | `192.168.1.170` | IP address of your INKBIRD device |
| `DEVICE_ID` | `ebe68bf20a45e83945l5q6` | Tuya device ID |
| `LOCAL_KEY` | `MiPEx}<M:Zj@8<X!` | Tuya local encryption key |
| `PROTOCOL_VERSION` | `3.4` | Tuya protocol version |
| `DATA_LOG_INTERVAL` | `60` | Data collection interval (seconds) |
| `SECRET_KEY` | `inkbird-secret-key` | Flask secret key |
| `DATABASE_PATH` | `/app/data/inkbird.db` | SQLite database path |

### Volume Mounts

- `/app/data` - Persistent storage for SQLite database

## Finding Your Device Credentials

If you need to find your own device credentials:

1. **Using the INKBIRD App + ADB Logs:**
   - Install ADB on a Windows machine
   - Connect Android device via USB with Developer Options enabled
   - Run: `adb logcat | grep -i tuya` while connecting the INKBIRD app
   - Look for device_id and local_key in the logs

2. **Network Analysis:**
   - Use Wireshark to capture network traffic
   - Connect INKBIRD app and look for UDP packets
   - Extract device credentials from packet data

3. **APK Analysis:**
   - Extract and decompile the INKBIRD APK
   - Search for hardcoded credentials in AndroidManifest.xml

## Device Data Points (DPS)

| DPS | Type | Description |
|-----|------|-------------|
| 108 | Integer | Alarm status bitmap |
| 120 | Boolean | Control switch |
| 101 | String | Temperature data (when probes connected) |
| 107 | String | Settings data |

### Alarm Status Decoding (DPS 108)

The alarm bitmap decodes as follows:
- Bit 0: Probe 1 High Temp
- Bit 1: Probe 2 High Temp  
- Bit 2: Probe 3 High Temp
- Bit 3: Probe 4 High Temp
- Bit 4: Probe 1 Low Temp
- Bit 5: Probe 2 Low Temp
- Bit 6: Probe 3 Low Temp
- Bit 7: Probe 4 Low Temp
- Bit 8: Probe 1 Lost
- Bit 9: Probe 2 Lost
- Bit 10: Probe 3 Lost
- Bit 11: Probe 4 Lost
- Bit 12: Internal High Temp
- Bit 13: Grill Open

## API Endpoints

- `GET /` - Web dashboard
- `GET /api/status` - Device status JSON
- `POST /api/control` - Send control commands
- `GET /health` - Health check

## Troubleshooting

### Container Won't Start
- Check Docker logs: `docker logs inkbird-monitor`
- Verify network connectivity to device IP
- Ensure correct device credentials

### Device Not Connecting
- Ping device IP from container: `docker exec inkbird-monitor ping DEVICE_IP`
- Verify device is on same network
- Check if device is already connected to official app

### Web Interface Not Loading
- Check container is running: `docker ps`
- Verify port mapping: container port 5000 → host port 8080
- Check firewall rules on Unraid

### No Data Logging
- Check database file creation: `ls -la data/`
- Verify volume mount: `docker inspect inkbird-monitor`
- Check application logs for errors

## Security Notes

- The local key is stored in environment variables
- Web interface has no authentication (add reverse proxy if needed)
- Container runs as non-root user for security
- Database is stored in persistent volume

## Development

To modify the application:

1. Edit `docker_app.py`
2. Rebuild container: `docker-compose build`
3. Restart: `docker-compose up -d`

## Health Monitoring

The container includes health checks that ping `/health` endpoint every 30 seconds. Monitor with:

```bash
docker inspect --format='{{json .State.Health}}' inkbird-monitor
```

## License

This is a reverse engineering project for educational purposes. Use responsibly and in accordance with your local laws.