import paho.mqtt.client as mqtt
import redis
import sys

print("⚙️ Initializing MQTT-to-Redis Data Bridge...")

# 1. Test Redis Connection First
try:
    r = redis.Redis(host='localhost', port=6379, decode_responses=True)
    r.ping() 
    print("✅ Redis Cache: ONLINE")
except Exception as e:
    print(f"❌ [FATAL] Cannot connect to Redis. Is redis-server running? Error: {e}")
    sys.exit(1)

# 2. Paho-MQTT v2.0+ Compatibility Fix
try:
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1)
except AttributeError:
    client = mqtt.Client() # Fallback for older versions

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("🌉 Mosquitto Broker: ONLINE (Listening for Phone...)")
        client.subscribe("omnicabin/telemetry/facemesh")
    else:
        print(f"❌ [ERROR] MQTT Connection failed, code {rc}")

def on_message(client, userdata, msg):
    try:
        payload = msg.payload.decode()
        r.set(msg.topic, payload)
        # We print a tiny blip to the terminal so you KNOW data is flowing!
        print("🟢", end="", flush=True) 
    except Exception as e:
        print(f"❌ [DATA ERROR] {e}")

def on_disconnect(client, userdata, rc):
    print("\n⚠️ [WARNING] Lost connection to Mosquitto. Reconnecting...")

client.on_connect = on_connect
client.on_message = on_message
client.on_disconnect = on_disconnect

try:
    client.connect("localhost", 1883, 60)
    client.loop_forever()
except KeyboardInterrupt:
    print("\nShutting down bridge.")
except Exception as e:
    print(f"❌ [FATAL] {e}")