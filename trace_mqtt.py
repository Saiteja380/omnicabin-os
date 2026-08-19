import paho.mqtt.client as mqtt

def on_connect(client, userdata, flags, rc, props=None):
    print("🔎 MONITOR ONLINE: Subscribing to # (Everything)")
    client.subscribe("#")

def on_message(client, userdata, msg):
    print(f"📍 TOPIC: {msg.topic} | PAYLOAD: {msg.payload.decode()}")

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message
client.connect("localhost", 1883)
client.loop_forever()