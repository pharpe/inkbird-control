#!/bin/bash
# Script to copy updated files to Unraid
# Run this from your Unraid server

echo "🚀 Updating INKBIRD Monitor on Unraid"
echo "=================================="

# Check if build directory exists
if [ ! -d "/mnt/user/appdata/inkbird-monitor-build" ]; then
    echo "❌ Build directory not found. Creating it..."
    mkdir -p /mnt/user/appdata/inkbird-monitor-build
fi

# Stop existing container
echo "🛑 Stopping existing container..."
cd /mnt/user/appdata/inkbird-monitor-build
docker-compose down 2>/dev/null

# List of files to update
files=(
    "docker_app.py"
    "Dockerfile" 
    "docker-compose.yml"
    "requirements.txt"
    "probe_activation_test.py"
)

echo "📁 Files to copy to Unraid:"
for file in "${files[@]}"; do
    echo "  - $file"
done

echo ""
echo "📝 Manual steps needed:"
echo "1. Copy these files to /mnt/user/appdata/inkbird-monitor-build/ on Unraid"
echo "2. SSH to Unraid and run:"
echo "   cd /mnt/user/appdata/inkbird-monitor-build"  
echo "   docker-compose build --no-cache"
echo "   docker-compose up -d"
echo ""
echo "🌡️  Before testing:"
echo "1. Open INKBIRD app on phone"
echo "2. Connect to device and START MONITORING/COOKING session"
echo "3. Set target temperatures"  
echo "4. Test the dashboard - you should now see temperature data!"