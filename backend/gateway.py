import paho.mqtt.client as mqtt
import redis
import json

# Connect to Redis (Tier 1 Memory)
# Using localhost because Redis is on the same machine as this script
r = redis.Redis(host='localhost', port=6379, decode_responses=True)

def on_connect(client, userdata, flags, rc, properties=None):
    if rc == 0:
        print("✅ GATEWAY: Connected to Mosquitto Broker")
        # Subscribe to everything under the omnicabin namespace
        client.subscribe("omnicabin/telemetry/#")
        print("📡 GATEWAY: Subscribed and listening for Phone/VHAL data...")
    else:
        print(f"❌ GATEWAY: Connection failed (Error Code: {rc})")

def on_message(client, userdata, msg):
    try:
        topic = msg.topic
        payload = json.loads(msg.payload.decode())

        # Save to Redis for the Safety Agent to pull
        r.set(topic, json.dumps(payload))

        # --- CONSOLE LOGGING ---
        if "facemesh" in topic:
            # We only print this so you can see it working in the terminal
            status = "🚨 ALERT" if payload.get("drowsy") else "🟢 OK"
            print(f"[FACE] {status} | EAR: {payload.get('eye_gap')}")
        
        elif "vhal" in topic:
            # Periodic speed check
            print(f"[VHAL] Speed: {payload.get('speed_kmh')} km/h")

    except Exception as e:
        print(f"⚠️ Gateway Error: {e}")

def run_gateway():
    # CallbackAPIVersion.VERSION2 is required for latest paho-mqtt
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_connect = on_connect
    client.on_message = on_message

    print("🚀 Initializing OmniCabin Gateway Service...")
    # Connecting to localhost because Mosquitto is on this same laptop
    client.connect("localhost", 1883, 60)
    client.loop_forever()

if __name__ == "__main__":
    run_gateway()