##s1_baseline_listener.py (FINAL – dùng cho experiment)
# s1_baseline_listener.py
# Scenario S1: Baseline continuous load
# Quạt 47W chạy liên tục – không anomaly
# Script chỉ nghe MQTT và ghi dữ liệu NDJSON

import json
import os
import time
from datetime import datetime, timezone
import paho.mqtt.client as mqtt


# =====================================================
# CẤU HÌNH
# =====================================================

MQTT_BROKER = "192.168.1.146"
MQTT_PORT = 1883
MQTT_TOPIC = "tele/device1/SENSOR"

SCENARIO = "S1"
PHASE = "baseline"

RUN_DURATION = 30 * 60   # 30 phút baseline


# =====================================================
# XÁC ĐỊNH ĐƯỜNG DẪN DATASET (LUÔN Ở ROOT PROJECT)
# =====================================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

OUTPUT_FILE = os.path.join(BASE_DIR, "data", "raw", "s1_baseline_raw.ndjson")

os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)


# =====================================================
# BIẾN TOÀN CỤC
# =====================================================

start_time = None
sample_count = 0
last_sample_time = None


# =====================================================
# CALLBACK KHI KẾT NỐI MQTT
# =====================================================

def on_connect(client, userdata, flags, rc):

    if rc == 0:
        print("\nConnected to MQTT broker")
        client.subscribe(MQTT_TOPIC)
        print("Subscribed topic:", MQTT_TOPIC)

    else:
        print("MQTT connection failed:", rc)


# =====================================================
# CALLBACK KHI NHẬN MESSAGE
# =====================================================

def on_message(client, userdata, msg):

    global start_time
    global sample_count
    global last_sample_time

    now = time.time()

    # kiểm tra hết thời gian experiment
    if now - start_time > RUN_DURATION:
        print("\nRun duration reached. Stopping S1.")
        client.disconnect()
        return

    try:

        payload = json.loads(msg.payload.decode())

        timestamp = datetime.now(timezone.utc).isoformat()

        record = {
            "timestamp": timestamp,
            "scenario": SCENARIO,
            "phase": PHASE,
            "payload": payload
        }

        with open(OUTPUT_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(record) + "\n")

        sample_count += 1

        # kiểm tra khoảng cách sample (để xem TelePeriod có đúng 10s không)
        if last_sample_time is None:
            delta = 0
        else:
            delta = round(now - last_sample_time, 2)

        last_sample_time = now

        print(f"[{sample_count}] Δt={delta}s | {payload}")

    except Exception as e:

        print("Error:", e)


# =====================================================
# MAIN
# =====================================================

print("\n=========================================")
print("RUNNING S1 BASELINE EXPERIMENT")
print("Duration :", RUN_DURATION, "seconds")
print("Output   :", OUTPUT_FILE)
print("=========================================\n")

client = mqtt.Client()

client.on_connect = on_connect
client.on_message = on_message

client.connect(MQTT_BROKER, MQTT_PORT)

start_time = time.time()

client.loop_forever()

print("\nS1 experiment finished.")
