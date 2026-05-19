#s1_multi_run.py — FINAL VERSION (S1 protocol)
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

TOPIC_SENSOR = "tele/device1/SENSOR"
TOPIC_CMD = "cmnd/device1/Power"

RUNS = 5

BASELINE_OFF_SEC = 60
ON_DURATION_SEC = 600
FINAL_OFF_SEC = 60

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

# ==============================
# MQTT CALLBACKS
# ==============================

def on_connect(client, userdata, flags, rc):
    print("Connected:", rc)
    client.subscribe(TOPIC_SENSOR)
    print("Subscribed to:", TOPIC_SENSOR)


def on_message(client, userdata, msg):

    global sample_count, current_run, current_phase, phase_counts

    try:
        payload = json.loads(msg.payload.decode())

        energy = payload.get("ENERGY", {})
        current = energy.get("Current")
        voltage = energy.get("Voltage")
        power = energy.get("Power")

        if current is not None:

            record = {
                "run": current_run,
                "phase": current_phase,
                "timestamp": datetime.now().isoformat(),
                "current": current,
                "voltage": voltage,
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
# SAVE METADATA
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

        "teleperiod_expected_sec": 10,

        "samples_total": sample_count,
        "samples_baseline_off": phase_counts["baseline_off"],
        "samples_on": phase_counts["on"],
        "samples_final_off": phase_counts["final_off"],

        "topic_sensor": TOPIC_SENSOR,
        "topic_cmd": TOPIC_CMD,

        "load": "Panasonic fan 220V 52W",
        "scenario": "S1 baseline"

    }

    with open(META_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(metadata) + "\n")
        f.flush()

    print("\nRUN METADATA:", metadata)

# ==============================
# MQTT SETUP
# ==============================

client = mqtt.Client()

client.on_connect = on_connect
client.on_message = on_message

client.connect(BROKER, PORT, 60)
client.loop_start()

print("\n===== STARTING MULTI RUN S1 =====\n")

# ==============================
# MULTI RUN LOOP
# ==============================

for run in range(1, RUNS + 1):

    current_run = run
    sample_count = 0

    phase_counts = {"baseline_off":0, "on":0, "final_off":0}

    run_start = datetime.now()

    print(f"\n===== RUN {run}/{RUNS} =====")

    # ------------------------------
    # PHASE 1: OFF
    # ------------------------------

    current_phase = "baseline_off"

    print("Phase 1: FORCE OFF")

    client.publish(TOPIC_CMD, "OFF")

    time.sleep(BASELINE_OFF_SEC)

    # ------------------------------
    # PHASE 2: ON
    # ------------------------------

    current_phase = "on"

    print("Phase 2: TURN ON")

    client.publish(TOPIC_CMD, "ON")

    time.sleep(ON_DURATION_SEC)

    # ------------------------------
    # PHASE 3: OFF
    # ------------------------------

    current_phase = "final_off"

    print("Phase 3: TURN OFF")

    client.publish(TOPIC_CMD, "OFF")

    time.sleep(FINAL_OFF_SEC)

    run_end = datetime.now()

    print(f"RUN {run} collected {sample_count} samples")

    save_run_metadata(run, run_start, run_end)


print("\n===== ALL RUNS COMPLETE =====")

client.loop_stop()
client.disconnect()

print("Finished.")
