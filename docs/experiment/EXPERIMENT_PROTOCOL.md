EXPERIMENT_PROTOCOL.md
# EXPERIMENT PROTOCOL
## IoT Real-Time Anomaly Detection Dataset

This document describes the protocol used to collect the IoT dataset for the project:

IoT Real-Time Anomaly Detection (KLTN + NSA2026)

The goal of this protocol is to ensure that the dataset can be **reproduced reliably**.

---

# 1. System Architecture

The data collection system consists of the following components:

IoT device  
ESP32-C3 smart plug running Tasmota firmware

Network infrastructure

WiFi network  
MQTT broker (Mosquitto)

Data collection computer

Python scripts subscribing to MQTT topics

---

# 2. MQTT Configuration

The ESP32 smart plug publishes telemetry data to the topic:


tele/device1/STATE


Example telemetry payload:


{
"time":"2026-03-11T08:12:01",
"Voltage":220,
"Current":0.21,
"Power":46
}


Sampling interval is controlled by the Tasmota parameter:


TelePeriod


---

# 3. Data Storage Format

All raw data is stored in **NDJSON format**.

Each line contains a single telemetry record.

Example:


{"time":"2026-03-11T08:12:01","voltage":220,"current":0.21,"power":46}


Files are stored in:


data/raw/


---

# 4. Scenario S1 — Baseline Data Collection

Purpose:

Collect stable baseline data without anomalies.

Hardware configuration:

Smart plug → fan 47W

Procedure:

1. Ensure the fan is connected and running continuously.
2. Start the MQTT data collection script.


python scripts/s1_baseline_listener.py


3. Record data for the desired duration.

Output file:


data/raw/s1_baseline_raw.ndjson


Expected behaviour:

- stable current
- stable power
- no sudden transitions

---

# 5. Scenario S2 — Controlled Anomaly

Purpose:

Introduce controlled anomaly events.

Hardware configuration:

Smart plug → fan 47W  
Timer → LED 9W

The LED load is switched ON and OFF by the timer.

Example timeline:

| Time | Action |
|-----|------|
00:05 | LED ON |
00:08 | LED OFF |
00:15 | LED ON |
00:18 | LED OFF |

Procedure:

1. Start the data collection script.


python scripts/s2_anomaly_listener.py


2. Ensure the timer schedule is configured.
3. Allow the experiment to run until all anomaly events occur.

Output file:


data/raw/s2_anomaly_raw.ndjson


Expected behaviour:

Power signal shows step changes during LED switching.

---

# 6. Scenario S3 — Multi-State Load

Purpose:

Generate a dataset with multiple electrical load states.

Possible loads:

- fan
- LED
- other small appliances

The experiment introduces multiple transitions between load states.

This scenario produces a richer dataset for anomaly detection.

Output file:


data/raw/s3_multistate_raw.ndjson


---

# 7. Data Validation

After each experiment, the dataset should be validated using the checklist:


docs/dataset_validation_checklist.md


Important checks:

- timestamp continuity
- no corrupted JSON
- expected anomaly events present

---

# 8. Reproducibility Notes

To reproduce the dataset:

Required components:

ESP32 smart plug  
Tasmota firmware  
MQTT broker (Mosquitto)  
Python environment  
MQTT listener scripts

All scripts are available in:


scripts/


---

# 9. Safety Notes

Ensure that all electrical loads are safe for the smart plug rating.

Avoid connecting high-power appliances.

Recommended loads:

- fan
- LED lamp