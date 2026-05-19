import json
import time
import threading
from datetime import datetime
from pathlib import Path

import paho.mqtt.client as mqtt

# ================= CONFIG =================

BROKER = "192.168.1.146"
PORT = 1883
DEVICE_TOPIC = "device1"

SUB_TOPIC = f"tele/{DEVICE_TOPIC}/#"
CMD_TOPIC = f"cmnd/{DEVICE_TOPIC}/Power"

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_FILE = BASE_DIR / "data" / "raw" / "iot_raw.ndjson"

OFF_BASELINE = 60      # seconds
ON_DURATION = 600      # seconds
OFF_AFTER = 60         # seconds

# ===========================================

running = True

print("Starting Controlled S1 Run")
print("Saving to:", RAW_FILE)


def on_connect(client, userdata, flags, rc):
    print("Connected:", rc)
    client.subscribe(SUB_TOPIC)
    print("Subscribed to:", SUB_TOPIC)


def on_message(client, userdata, msg):
    if not msg.topic.endswith("SENSOR"):
        return

    payload = json.loads(msg.payload.decode())
    energy = payload.get("ENERGY", {})

    record = {
        "timestamp": payload.get("Time"),
        "current": energy.get("Current"),
        "voltage": energy.get("Voltage"),
        "power": energy.get("Power")
    }

    with open(RAW_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")

    print("Saved:", record)


def scenario_runner(client):
    global running

    print("\nPhase 1: OFF baseline (60s)")
    time.sleep(OFF_BASELINE)

    print("\nPhase 2: TURN ON")
    client.publish(CMD_TOPIC, "ON")
    time.sleep(ON_DURATION)

    print("\nPhase 3: TURN OFF")
    client.publish(CMD_TOPIC, "OFF")
    time.sleep(OFF_AFTER)

    print("\nExperiment complete. Stopping...")
    running = False
    client.disconnect()


client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message

client.connect(BROKER, PORT, 60)

# Run scenario in separate thread
threading.Thread(target=scenario_runner, args=(client,)).start()

while running:
    client.loop()

print("S1 Controlled Run Finished.")
print("File absolute path:", RAW_FILE.resolve())
