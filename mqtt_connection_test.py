#!/usr/bin/env python3
"""
Test MQTT connection to Tuya servers using discovered credentials
This might give us more insight into the device communication
"""

import json
import ssl
import time
import hashlib
import hmac
from datetime import datetime

try:
    import paho.mqtt.client as mqtt
except ImportError:
    print("⚠️  paho-mqtt not installed. Installing now...")
    import subprocess
    subprocess.check_call(["pip", "install", "paho-mqtt"])
    import paho.mqtt.client as mqtt

# Discovered Tuya information
MQTT_HOST = "50.112.167.160"
MQTT_PORT = 8883  # TLS/SSL port
TUYA_APPKEY = "nyfyxycreykp7jp4e593"
TUYA_SECRET = "vupma4jwux4e7m3jry7sspcqhvw3gwet"
DEVICE_ID = "d8c80ceb0832"
INKBIRD_IP = "192.168.1.170"

class TuyaMQTTClient:
    def __init__(self):
        self.client = None
        self.connected = False
        self.messages_received = []
        
    def on_connect(self, client, userdata, flags, rc):
        """Callback for when MQTT connection is established"""
        if rc == 0:
            self.connected = True
            print(f"✅ Connected to MQTT broker with result code {rc}")
            
            # Subscribe to potential device topics
            topics_to_subscribe = [
                f"smart/device/in/{DEVICE_ID}",
                f"smart/device/out/{DEVICE_ID}", 
                f"tuya/{DEVICE_ID}/command",
                f"tuya/{DEVICE_ID}/status",
                f"device/{DEVICE_ID}/#",
                f"+/{DEVICE_ID}/+",
                "#"  # Subscribe to all topics (for discovery)
            ]
            
            for topic in topics_to_subscribe:
                try:
                    client.subscribe(topic)
                    print(f"📡 Subscribed to: {topic}")
                except Exception as e:
                    print(f"❌ Failed to subscribe to {topic}: {e}")
                    
        else:
            print(f"❌ Failed to connect with result code {rc}")
            error_codes = {
                1: "Connection refused - incorrect protocol version",
                2: "Connection refused - invalid client identifier", 
                3: "Connection refused - server unavailable",
                4: "Connection refused - bad username or password",
                5: "Connection refused - not authorized"
            }
            if rc in error_codes:
                print(f"   {error_codes[rc]}")
    
    def on_disconnect(self, client, userdata, rc):
        """Callback for when MQTT connection is lost"""
        self.connected = False
        print(f"📴 Disconnected from MQTT broker (code: {rc})")
    
    def on_message(self, client, userdata, msg):
        """Callback for when a message is received"""
        try:
            topic = msg.topic
            payload = msg.payload.decode('utf-8', errors='ignore')
            print(f"📨 Message received:")
            print(f"   Topic: {topic}")
            print(f"   Payload: {payload}")
            
            # Try to parse as JSON
            try:
                json_payload = json.loads(payload)
                print(f"   JSON: {json.dumps(json_payload, indent=2)}")
            except:
                print(f"   Raw: {payload}")
                
            # Store for analysis
            self.messages_received.append({
                'timestamp': datetime.now().isoformat(),
                'topic': topic,
                'payload': payload
            })
            
        except Exception as e:
            print(f"❌ Error processing message: {e}")
    
    def generate_tuya_credentials(self):
        """Generate Tuya MQTT credentials"""
        # Tuya MQTT credentials are often based on device ID + app credentials
        timestamp = str(int(time.time()))
        
        # Try different username patterns
        username_patterns = [
            f"{TUYA_APPKEY}|{DEVICE_ID}",
            f"{DEVICE_ID}",
            f"{TUYA_APPKEY}",
            f"tuya_{DEVICE_ID}",
            f"device_{DEVICE_ID}"
        ]
        
        # Try different password patterns  
        password_patterns = []
        for username in username_patterns:
            # HMAC-SHA256 with secret
            password = hmac.new(TUYA_SECRET.encode(), username.encode(), hashlib.sha256).hexdigest()
            password_patterns.append(password)
            
            # MD5 combinations
            password_patterns.append(hashlib.md5(f"{username}{TUYA_SECRET}".encode()).hexdigest())
            
            # Simple combinations
            password_patterns.append(TUYA_SECRET)
            password_patterns.append(f"{TUYA_SECRET}_{timestamp}")
        
        return username_patterns, password_patterns
    
    def connect_to_tuya_mqtt(self):
        """Attempt to connect to Tuya MQTT server"""
        print(f"🔐 Generating Tuya MQTT credentials...")
        usernames, passwords = self.generate_tuya_credentials()
        
        print(f"🧪 Testing {len(usernames)} username patterns with {len(passwords)} password patterns...")
        
        for i, username in enumerate(usernames):
            for j, password in enumerate(passwords):
                print(f"🔑 [{i+1}/{len(usernames)}] Testing: {username[:20]}... / {password[:20]}...")
                
                try:
                    client = mqtt.Client(client_id=f"inkbird_test_{int(time.time())}")
                    client.on_connect = self.on_connect
                    client.on_disconnect = self.on_disconnect  
                    client.on_message = self.on_message
                    
                    client.username_pw_set(username, password)
                    
                    # Configure TLS
                    context = ssl.create_default_context()
                    context.check_hostname = False
                    context.verify_mode = ssl.CERT_NONE
                    client.tls_set_context(context)
                    
                    # Try to connect
                    client.connect(MQTT_HOST, MQTT_PORT, 60)
                    client.loop_start()
                    
                    # Wait for connection result
                    time.sleep(3)
                    
                    if self.connected:
                        self.client = client
                        print(f"🎉 Successfully connected!")
                        print(f"   Username: {username}")
                        print(f"   Password: {password[:8]}...")
                        return True
                    else:
                        client.loop_stop()
                        client.disconnect()
                        
                except Exception as e:
                    print(f"   ❌ Connection failed: {e}")
                    continue
        
        return False
    
    def listen_for_messages(self, duration=30):
        """Listen for MQTT messages for a specified duration"""
        print(f"👂 Listening for messages for {duration} seconds...")
        
        if not self.client or not self.connected:
            print("❌ Not connected to MQTT broker")
            return
        
        start_time = time.time()
        while time.time() - start_time < duration:
            self.client.loop()
            time.sleep(0.1)
        
        print(f"📊 Received {len(self.messages_received)} messages")
        
        # Save messages for analysis
        if self.messages_received:
            with open('mqtt_messages.json', 'w') as f:
                json.dump(self.messages_received, f, indent=2)
            print(f"💾 Messages saved to mqtt_messages.json")
    
    def disconnect(self):
        """Disconnect from MQTT broker"""
        if self.client and self.connected:
            self.client.loop_stop()
            self.client.disconnect()

def test_direct_mqtt_connection():
    """Test direct MQTT connection without credentials (sometimes works)"""
    print("🔓 Testing anonymous MQTT connection...")
    
    try:
        client = mqtt.Client()
        
        def on_connect(client, userdata, flags, rc):
            if rc == 0:
                print("✅ Anonymous connection successful!")
                client.subscribe("#")  # Subscribe to all topics
            else:
                print(f"❌ Anonymous connection failed: {rc}")
        
        def on_message(client, userdata, msg):
            print(f"📨 Anonymous message: {msg.topic} -> {msg.payload}")
        
        client.on_connect = on_connect
        client.on_message = on_message
        
        # Try without TLS first
        client.connect(MQTT_HOST, 1883, 60)
        client.loop_start()
        time.sleep(5)
        client.loop_stop()
        client.disconnect()
        
    except Exception as e:
        print(f"❌ Anonymous connection failed: {e}")

def main():
    print("🚀 INKBIRD MQTT Connection Test")
    print("=" * 50)
    
    # Test 1: Try anonymous connection
    test_direct_mqtt_connection()
    
    # Test 2: Try with Tuya credentials
    print("\n🔐 Testing with Tuya credentials...")
    mqtt_client = TuyaMQTTClient()
    
    if mqtt_client.connect_to_tuya_mqtt():
        print("\n✅ MQTT connection established!")
        
        # Listen for messages
        mqtt_client.listen_for_messages(30)
        
        # Try sending a test message
        if mqtt_client.connected:
            test_topic = f"smart/device/in/{DEVICE_ID}"
            test_message = json.dumps({
                "protocol": 4,
                "t": int(time.time()),
                "data": {"1": True}  # Common Tuya command format
            })
            
            print(f"📤 Sending test message to {test_topic}")
            mqtt_client.client.publish(test_topic, test_message)
            
            # Listen for response
            time.sleep(5)
        
        mqtt_client.disconnect()
        
    else:
        print("❌ Could not establish MQTT connection with any credential combination")
    
    print("\n📊 MQTT test complete!")
    print("\n💡 If MQTT connection fails:")
    print("1. The device might use a different MQTT server")
    print("2. Credentials might be dynamically generated")
    print("3. Try monitoring real app traffic with Wireshark/tcpdump")

if __name__ == "__main__":
    main()