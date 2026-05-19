import json
import paho.mqtt.client as mqtt
from datetime import datetime
from pathlib import Path

BROKER = "192.168.1.146"
PORT = 1883
#TOPIC = "tele/device1/STATE"
TOPIC = "tele/device1/#"

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_FILE = BASE_DIR / "data" / "raw" / "iot_raw.ndjson"

print("Starting MQTT listener...")
print("Saving to:", RAW_FILE)

def on_connect(client, userdata, flags, rc):
    print("Connected to broker with result code:", rc)
    client.subscribe(TOPIC)
    print("Subscribed to:", TOPIC)

'''def on_message(client, userdata, msg):
    try:
        payload = json.loads(msg.payload.decode())

        current = payload.get("ENERGY", {}).get("Current", None)

        if current is not None:
            record = {
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "current": current
            }

            with open(RAW_FILE, "a", encoding="utf-8") as f:
                f.write(json.dumps(record) + "\n")

            print("Saved:", record)

    except Exception as e:
        print("Error:", e)
'''
#-------------------------------------------------------------
def on_message(client, userdata, msg):

    # 🔴 1. LỌC CHỈ TOPIC SENSOR
    if not msg.topic.endswith("SENSOR"):
        return

    # 🔵 2. CHỈ ĐẾN ĐÂY MỚI PARSE JSON
    payload = json.loads(msg.payload.decode())

    energy = payload.get("ENERGY", {})
    current = energy.get("Current")

    if current is not None:
        record = {
            "timestamp": payload.get("Time"),
            "current": current,
            "voltage": energy.get("Voltage"),
            "power": energy.get("Power")
        }

        with open(RAW_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(record) + "\n")

        print("Saved:", record)
#--------------------------------------------------------------

client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message

client.connect(BROKER, PORT, 60)
client.loop_forever()
