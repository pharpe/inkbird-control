#!/bin/bash
# INKBIRD Project Session Restore Script
# Run this script to restore your exact working environment

echo "🚀 Restoring INKBIRD Reverse Engineering Session..."
echo "=================================================="

# Check if we're in the right directory
if [[ ! -f "PROGRESS_BACKUP.md" ]]; then
    echo "❌ Error: Run this script from /home/tom/inkbird-project"
    exit 1
fi

# Activate virtual environment
if [[ -d "inkbird-env" ]]; then
    echo "✅ Activating Python virtual environment..."
    source inkbird-env/bin/activate
else
    echo "⚠️  Creating new virtual environment..."
    python3 -m venv inkbird-env
    source inkbird-env/bin/activate
    echo "📦 Installing required packages..."
    pip install tinytuya pycryptodome flask requests
fi

# Verify key files exist
echo "📁 Checking project files..."
files=("test_tuya_credentials.py" "direct_device_test.py" "find_local_key.py" "final_summary.py")
for file in "${files[@]}"; do
    if [[ -f "$file" ]]; then
        echo "   ✅ $file"
    else
        echo "   ❌ Missing: $file"
    fi
done

# Check if APK and extraction exist
if [[ -f "inkbird.apk" ]]; then
    echo "   ✅ inkbird.apk (268MB)"
else
    echo "   ⚠️  inkbird.apk not found - may need re-extraction"
fi

if [[ -d "extracted" ]]; then
    echo "   ✅ extracted/ (decompiled APK)"
else
    echo "   ⚠️  extracted/ not found - may need re-decompilation"
fi

# Test device connectivity
echo ""
echo "🔍 Testing device connectivity..."
python -c "
import socket
try:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(2)
    result = sock.connect_ex(('192.168.1.170', 6668))
    sock.close()
    if result == 0:
        print('✅ INKBIRD device reachable at 192.168.1.170:6668')
    else:
        print('❌ Device not reachable - check IP or device status')
except Exception as e:
    print(f'❌ Connection test failed: {e}')
"

# Show current status
echo ""
echo "📊 Current Project Status:"
python final_summary.py

echo ""
echo "🎯 You are now ready to continue with Phase 3: Local Key Discovery"
echo ""
echo "💡 Next commands to try:"
echo "   python test_tuya_credentials.py    # Test Tuya API"
echo "   python direct_device_test.py       # Test direct device communication"
echo "   python find_local_key.py           # Try to find local key"
echo ""
echo "🔑 Focus on finding the Tuya Local Key - that's the last missing piece!"
echo ""