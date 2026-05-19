# ==========================================
# S3 – Fan Mode Anomaly Listener
# Thu dữ liệu MQTT từ Tasmota và tự gán nhãn phase theo timeline S3
# ==========================================

import json
import time
import os
from datetime import datetime
import paho.mqtt.client as mqtt


# ==============================
# CẤU HÌNH
# ==============================

MQTT_BROKER = "192.168.1.146"
MQTT_PORT = 1883

MQTT_TOPIC = "tele/device1/SENSOR"

OUTPUT_FILE = "../data/raw/s3_fan_mode_anomaly.ndjson"

EXPERIMENT_DURATION = 30 * 60   # 30 phút


# ==============================
# TIMELINE PHASE (S3 protocol)
# ==============================

timeline = [

(0,300,"baseline_L2"),

(300,350,"fan_L1"),
(350,540,"baseline_L2"),

(540,580,"fan_L3"),
(580,780,"baseline_L2"),

(780,850,"fan_L3_swing"),

(850,860,"transition_reset"),

(860,1080,"baseline_L2"),

(1080,1125,"fan_L1"),
(1125,1380,"baseline_L2"),

(1380,1415,"fan_L3"),
(1415,1800,"baseline_L2")

]


start_time = None


# ==============================
# XÁC ĐỊNH PHASE
# ==============================

def get_phase(elapsed):

    for start,end,phase in timeline:

        if start <= elapsed < end:

            return phase

    return "baseline_L2"


# ==============================
# MQTT CALLBACK
# ==============================

def on_connect(client, userdata, flags, rc):

    if rc == 0:
        print("Connected to MQTT broker")
        client.subscribe(MQTT_TOPIC)

    else:
        print("Connection failed")


def on_message(client, userdata, msg):

    global start_time

    try:

        payload = json.loads(msg.payload)

    except:

        print("Invalid payload")

        return


    now = time.time()

    elapsed = now - start_time


    # ==========================
    # STOP EXPERIMENT
    # ==========================

    if elapsed > EXPERIMENT_DURATION:

        print("\nExperiment finished\n")

        client.disconnect()

        return


    # ==========================
    # GET PHASE
    # ==========================

    phase = get_phase(elapsed)


    # ==========================
    # EXTRACT ENERGY DATA
    # ==========================

    energy = payload.get("ENERGY",{})

    voltage = energy.get("Voltage")

    current = energy.get("Current")

    power = energy.get("Power")

    apparent = energy.get("ApparentPower")

    reactive = energy.get("ReactivePower")

    factor = energy.get("Factor")


    # ==========================
    # RECORD DATA
    # ==========================

    record = {

        "timestamp": datetime.utcnow().isoformat(),

        "scenario":"S3",

        "voltage": voltage,

        "current": current,

        "power": power,

        "apparent_power": apparent,

        "reactive_power": reactive,

        "power_factor": factor,

        "phase": phase

    }


    # ==========================
    # SAVE NDJSON
    # ==========================

    with open(OUTPUT_FILE,"a") as f:

        f.write(json.dumps(record)+"\n")


    # ==========================
    # LOG TERMINAL
    # ==========================

    print(f"{round(elapsed,1)}s | {phase} | P={power}W")



# ==============================
# MAIN
# ==============================

if __name__ == "__main__":

    print("\n===== S3 FAN MODE EXPERIMENT =====\n")

    print("MQTT broker:",MQTT_BROKER)

    print("Topic:",MQTT_TOPIC)

    print("Output:",OUTPUT_FILE)

    print("Duration:",EXPERIMENT_DURATION,"seconds\n")


    # tạo thư mục nếu chưa có

    os.makedirs(os.path.dirname(OUTPUT_FILE),exist_ok=True)


    client = mqtt.Client()

    client.on_connect = on_connect

    client.on_message = on_message


    client.connect(MQTT_BROKER, MQTT_PORT, 60)


    start_time = time.time()


    print("Experiment started...\n")


    client.loop_forever()
