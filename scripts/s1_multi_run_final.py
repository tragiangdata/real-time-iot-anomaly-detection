
# s1_multi_run_final.py — FINAL VERSION (S1 protocol with improvements)
# Improvements added:
# 1. Correct MQTT topic (tele/device1/SENSOR) để đảm bảo đọc đúng dữ liệu năng lượng từ cảm biến, tránh nhầm với trạng thái thiết bị
# 2. Phase transition event markers để đánh dấu rõ ràng khi nào chuyển giữa các pha baseline_off, on, final_off
# 3. Grid fluctuation feature (voltage_delta) để phát hiện sự thay đổi điện áp khi bật/tắt tải
# 4. Telemetry sanity check (expected vs actual samples) để đảm bảo dữ liệu thu thập đủ và ổn định

import time
import json
from datetime import datetime
from pathlib import Path

import paho.mqtt.client as mqtt

# ==============================
# CONFIG
# ==============================

BROKER = "192.168.1.146"
PORT = 1883

TOPIC_SENSOR = "tele/device1/SENSOR" #Đảm bảo đọc đúng ENERGY.Current, ENERGY.Power, ENERGY.Voltage. 08/03/26
TOPIC_CMD = "cmnd/device1/Power"

RUNS = 5

BASELINE_OFF_SEC = 60
ON_DURATION_SEC = 600
FINAL_OFF_SEC = 60

TELEPERIOD_EXPECTED = 10

# ==============================
# DATA PATH
# ==============================

BASE_DIR = Path(__file__).resolve().parents[1]

RAW_DIR = BASE_DIR / "data" / "raw"
META_DIR = BASE_DIR / "data" / "metadata"

RAW_DIR.mkdir(parents=True, exist_ok=True)
META_DIR.mkdir(parents=True, exist_ok=True)

RAW_FILE = RAW_DIR / "iot_raw.ndjson"
META_FILE = META_DIR / "s1_run_metadata.ndjson"

print("Saving raw data to:", RAW_FILE)
print("Saving metadata to:", META_FILE)

# ==============================
# GLOBAL STATE
# ==============================

sample_count = 0
phase_counts = {"baseline_off":0, "on":0, "final_off":0}

current_run = 0
current_phase = "unknown"

prev_voltage = None

# ==============================
# EVENT WRITER
# ==============================

def write_phase_event(phase):

    event = {
        "type": "event",
        "event": "phase_change",
        "run": current_run,
        "phase": phase,
        "timestamp": datetime.now().isoformat()
    }

    with open(RAW_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(event) + "\n")
        f.flush()

    print("EVENT:", event)


# ==============================
# MQTT CALLBACKS để xử lý dữ liệu từ cảm biến và lưu vào file
# ==============================

def on_connect(client, userdata, flags, rc):
    print("Connected:", rc)
    client.subscribe(TOPIC_SENSOR)
    print("Subscribed to:", TOPIC_SENSOR)


def on_message(client, userdata, msg):

    global sample_count, current_run, current_phase, phase_counts, prev_voltage

    try:
        payload = json.loads(msg.payload.decode())

        energy = payload.get("ENERGY", {})
        current = energy.get("Current")
        voltage = energy.get("Voltage")
        power = energy.get("Power")

        if current is not None:

            voltage_delta = None

            if prev_voltage is not None and voltage is not None:
                voltage_delta = voltage - prev_voltage

            prev_voltage = voltage

            record = {
                "type": "sample",
                "run": current_run,
                "phase": current_phase,
                "timestamp": datetime.now().isoformat(),
                "current": current,
                "voltage": voltage,
                "voltage_delta": voltage_delta,
                "power": power
            }

            with open(RAW_FILE, "a", encoding="utf-8") as f:
                f.write(json.dumps(record) + "\n")
                f.flush()

            sample_count += 1
            phase_counts[current_phase] += 1

            print(
                f"[RUN {current_run}] "
                f"{current_phase} | "
                f"{record['timestamp']} | "
                f"I={current}"
            )

    except Exception as e:
        print("Error parsing message:", e)


# ==============================
# DATASET SANITY CHECK để kiểm tra số lượng mẫu thu thập được so với kỳ vọng dựa trên thời gian và teleperiod
# ==============================

def dataset_sanity_check(duration_sec):

    expected_samples = int(duration_sec / TELEPERIOD_EXPECTED)
    missing = expected_samples - sample_count

    print("\n--- DATASET CHECK ---")
    print("Expected samples:", expected_samples)
    print("Actual samples:", sample_count)
    print("Missing samples:", missing)

    if missing > 3:
        print("WARNING: Telemetry jitter detected")
    else:
        print("Telemetry OK")


# ==============================
# SAVE METADATA để lưu thông tin về mỗi lần chạy, bao gồm thời gian bắt đầu, kết thúc, số lượng mẫu, v.v.
# ==============================

def save_run_metadata(run_id, start_time, end_time):

    duration = (end_time - start_time).total_seconds()

    metadata = {

        "run": run_id,

        "start_time": start_time.isoformat(),
        "end_time": end_time.isoformat(),

        "duration_sec": duration,

        "baseline_off_sec": BASELINE_OFF_SEC,
        "on_duration_sec": ON_DURATION_SEC,
        "final_off_sec": FINAL_OFF_SEC,

        "teleperiod_expected_sec": TELEPERIOD_EXPECTED,

        "samples_total": sample_count,
        "samples_baseline_off": phase_counts["baseline_off"],
        "samples_on": phase_counts["on"],
        "samples_final_off": phase_counts["final_off"],

        "topic_sensor": TOPIC_SENSOR,
        "topic_cmd": TOPIC_CMD,

        "load": "Fan 220V 47W",
        "scenario": "S1 baseline"
    }

    with open(META_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(metadata) + "\n")
        f.flush()

    print("\nRUN METADATA:", metadata)


# ==============================
# MQTT SETUP để kết nối đến broker và bắt đầu vòng lặp MQTT
# ==============================

client = mqtt.Client()

client.on_connect = on_connect
client.on_message = on_message

client.connect(BROKER, PORT, 60)
client.loop_start()

print("\n===== STARTING MULTI RUN S1 =====\n")

# ==============================
# MULTI RUN LOOP để thực hiện nhiều lần chạy theo kịch bản S1, bao gồm các pha ON/OFF và thu thập dữ liệu
# ==============================

for run in range(1, RUNS + 1):

    current_run = run
    sample_count = 0
    prev_voltage = None

    phase_counts = {"baseline_off":0, "on":0, "final_off":0}

    run_start = datetime.now()

    print(f"\n===== RUN {run}/{RUNS} =====")

    # PHASE 1: OFF
    current_phase = "baseline_off"
    write_phase_event("baseline_off")

    print("Phase 1: FORCE OFF")
    client.publish(TOPIC_CMD, "OFF")
    time.sleep(BASELINE_OFF_SEC)

    # PHASE 2: ON
    current_phase = "on"
    write_phase_event("on")

    print("Phase 2: TURN ON")
    client.publish(TOPIC_CMD, "ON")
    time.sleep(ON_DURATION_SEC)

    # PHASE 3: OFF
    current_phase = "final_off"
    write_phase_event("final_off")

    print("Phase 3: TURN OFF")
    client.publish(TOPIC_CMD, "OFF")
    time.sleep(FINAL_OFF_SEC)

    run_end = datetime.now()

    total_duration = BASELINE_OFF_SEC + ON_DURATION_SEC + FINAL_OFF_SEC

    print(f"RUN {run} collected {sample_count} samples")

    dataset_sanity_check(total_duration)

    save_run_metadata(run, run_start, run_end)


print("\n===== ALL RUNS COMPLETE =====")

client.loop_stop()
client.disconnect()

print("Finished.")
