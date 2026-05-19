#s2_anomaly_listener.py (FINAL – đồng bộ với S1)
# s2_anomaly_listener.py
# Scenario S2: Controlled anomaly
# Quạt 47W chạy liên tục
# LED 9W bật/tắt bằng timer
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

SCENARIO = "S2"

RUN_DURATION = 58 * 60   # ~58 phút theo timeline S2


# =====================================================
# TIMELINE ANOMALY (giây tính từ khi bắt đầu script)
# =====================================================

ANOMALY_WINDOWS = [

    (5 * 60, 8 * 60),
    (13 * 60, 16 * 60),
    (22 * 60, 25 * 60),
    (34 * 60, 37 * 60),
    (43 * 60, 46 * 60),
    (54 * 60, 57 * 60)

]


# =====================================================
# XÁC ĐỊNH ĐƯỜNG DẪN DATASET (LUÔN Ở ROOT PROJECT)
# =====================================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

OUTPUT_FILE = os.path.join(BASE_DIR, "data", "raw", "s2_anomaly_raw.ndjson")

os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)


# =====================================================
# BIẾN TOÀN CỤC
# =====================================================

start_time = None
sample_count = 0
last_sample_time = None


# =====================================================
# HÀM XÁC ĐỊNH PHASE
# =====================================================

def get_phase(elapsed):

    for start, end in ANOMALY_WINDOWS:
        if start <= elapsed <= end:
            return "anomaly"

    return "baseline"


# =====================================================
# CALLBACK KẾT NỐI MQTT
# =====================================================

def on_connect(client, userdata, flags, rc):

    if rc == 0:
        print("\nConnected to MQTT broker")
        client.subscribe(MQTT_TOPIC)
        print("Subscribed topic:", MQTT_TOPIC)

    else:
        print("MQTT connection failed:", rc)


# =====================================================
# CALLBACK NHẬN MESSAGE
# =====================================================

def on_message(client, userdata, msg):

    global start_time
    global sample_count
    global last_sample_time

    now = time.time()

    elapsed = now - start_time

    if elapsed > RUN_DURATION:
        print("\nRun duration reached. Stopping S2.")
        client.disconnect()
        return

    try:

        payload = json.loads(msg.payload.decode())

        phase = get_phase(elapsed)

        timestamp = datetime.now(timezone.utc).isoformat()

        record = {
            "timestamp": timestamp,
            "scenario": SCENARIO,
            "phase": phase,
            "payload": payload
        }

        with open(OUTPUT_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(record) + "\n")

        sample_count += 1

        if last_sample_time is None:
            delta = 0
        else:
            delta = round(now - last_sample_time, 2)

        last_sample_time = now

        print(f"[{sample_count}] t={int(elapsed)}s Δt={delta}s phase={phase} | {payload}")

    except Exception as e:

        print("Error:", e)


# =====================================================
# MAIN
# =====================================================

print("\n=========================================")
print("RUNNING S2 ANOMALY EXPERIMENT")
print("Duration :", RUN_DURATION, "seconds")
print("Output   :", OUTPUT_FILE)
print("=========================================\n")

print("Anomaly timeline:")

for start, end in ANOMALY_WINDOWS:
    print(f"  {start}s → {end}s")

print()

client = mqtt.Client()

client.on_connect = on_connect
client.on_message = on_message

client.connect(MQTT_BROKER, MQTT_PORT)

#start_time = time.time() thay dòng này bằng đoạn code sau:
# ======================================
# CHỜ TỚI PHÚT TRÒN
# ======================================

print("Waiting for next full minute to synchronize with timer...")

'''
now = datetime.now()
seconds_to_wait = (60 - now.second) % 60

time.sleep(seconds_to_wait)
'''
#Thay 3 dòng trên bằng đoạn code sau để đồng bộ chính xác hơn:
now = datetime.now()
seconds_to_wait = (60 - now.second) % 60

print(f"Waiting {seconds_to_wait} seconds for next full minute...")

for i in range(seconds_to_wait, 0, -1):
    print(f"Start in {i} sec", end="\r")
    time.sleep(1)

print("Synchronized start at full minute.")
print("Experiment start time:", datetime.now())

start_time = time.time()
#=========================================

client.loop_forever()

print("\nS2 experiment finished.")
