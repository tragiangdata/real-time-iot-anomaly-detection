DATASET_CARD.md
# DATASET CARD
## IoT Real-Time Anomaly Detection Dataset

This dataset was collected as part of the project:

**IoT Real-Time Anomaly Detection (KLTN + NSA2026)**

The purpose of this dataset is to study anomaly detection methods on electrical load signals collected from a real IoT smart plug device.

---

# 1. Motivation

Many anomaly detection studies rely solely on benchmark datasets.  
However, benchmark datasets often lack the noise, drift, and variability present in real-world IoT systems.

This dataset was created to provide:

- real IoT telemetry data
- controlled anomaly scenarios
- reproducible experimental conditions

It is intended for:

- machine learning research
- anomaly detection experiments
- IoT data analysis

---

# 2. Data Source

The dataset is collected from a **smart plug based on ESP32-C3** running **Tasmota firmware**.

Hardware setup:

- ESP32-C3 smart plug
- household electrical loads
- WiFi network
- MQTT broker (Mosquitto)

Telemetry messages are published to the MQTT topic:


tele/device1/STATE


---

# 3. Data Format

Raw data is stored in **NDJSON format**.

Example:


{"time":"2026-03-11T08:12:01","voltage":220,"current":0.21,"power":46,"state":"ON"}


Each line represents a single MQTT telemetry message.

Dataset files are located in:


data/raw/


Example files:


s1_baseline_raw.ndjson
s2_anomaly_raw.ndjson


---

# 4. Recorded Variables

The dataset includes the following fields.

| Variable | Description |
|--------|-------------|
time | timestamp of measurement |
voltage | measured voltage (V) |
current | measured current (A) |
power | electrical power (W) |
state | device state |

These measurements represent the electrical behavior of the connected load.

---

# 5. Data Collection Scenarios

The dataset contains several scenarios.

---

## Scenario S1 — Baseline

Normal operating condition.

Configuration:

- fan (47W) running continuously

Purpose:

- obtain stable baseline measurements.

File:


s1_baseline_raw.ndjson


---

## Scenario S2 — Controlled Anomaly

Controlled anomaly generated using a timer.

Configuration:

- fan 47W running continuously
- LED 9W connected to timer

The timer switches the LED ON/OFF periodically.

Example anomaly sequence:


baseline → anomaly → baseline → anomaly


File:


s2_anomaly_raw.ndjson


---

## Scenario S3 — Multi-State Load

Scenario S3 introduces multiple load states to create a richer dataset.

Purpose:

- simulate realistic load transitions
- generate more complex anomaly patterns

This dataset is used to test anomaly detection algorithms under more challenging conditions.

---

# 6. Dataset Structure

Repository layout:


data/
raw/
s1_baseline_raw.ndjson
s2_anomaly_raw.ndjson
processed/


Raw data should remain unchanged.

Processed datasets are stored separately.

---

# 7. Intended Use

This dataset is intended for:

- anomaly detection research
- time-series analysis
- machine learning experiments
- IoT data analytics

Typical tasks include:

- sliding window feature extraction
- unsupervised anomaly detection
- anomaly scoring
- time-series forecasting

---

# 8. Limitations

This dataset currently represents:

- a single IoT device
- a limited set of load types

Future work may include:

- additional IoT devices
- multiple households
- environmental sensors

---

# 9. Reproducibility

The dataset can be reproduced using:

- ESP32 smart plug with Tasmota
- MQTT broker
- data collection scripts in the repository

Scripts used:


scripts/s1_baseline_listener.py
scripts/s2_anomaly_listener.py


---

# 10. License

The dataset is released for academic research and educational purposes.

Please cite the associated project or publication when using the dataset.

