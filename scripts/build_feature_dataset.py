"""
Build ML dataset from raw IoT NDJSON datasets (S1, S2, S3)

INPUT
-----
data/raw/s1_baseline_raw.ndjson
data/raw/s2_anomaly_raw.ndjson
data/raw/s3_fan_mode_anomaly.ndjson

OUTPUT
------
data/processed/ml_dataset.csv

Each row = sliding window feature
"""

import json
import pandas as pd
from pathlib import Path

# ==============================
# CONFIG
# ==============================

WINDOW_SIZE = 6

RAW_FILES = [
    "data/raw/s1_baseline_raw.ndjson",
    "data/raw/s2_anomaly_raw.ndjson",
    "data/raw/s3_fan_mode_anomaly.ndjson"
]

OUTPUT_FILE = "data/processed/ml_dataset.csv"


# ==============================
# PARSE RAW RECORD
# ==============================

def parse_record(data):
    """
    Normalize schema of S1/S2/S3
    """

    timestamp = data.get("timestamp")
    scenario = data.get("scenario")
    phase = data.get("phase")

    power = None
    voltage = None
    current = None

    # ---- S1 / S2 schema ----
    if "payload" in data:

        energy = data["payload"].get("ENERGY", {})

        power = energy.get("Power")
        voltage = energy.get("Voltage")
        current = energy.get("Current")

    # ---- S3 schema ----
    else:

        power = data.get("power")
        voltage = data.get("voltage")
        current = data.get("current")

    if power is None or voltage is None or current is None:
        return None

    return {
        "timestamp": timestamp,
        "scenario": scenario,
        "phase": phase,
        "power": power,
        "voltage": voltage,
        "current": current
    }


# ==============================
# LOAD NDJSON FILE
# ==============================

def load_ndjson(path):

    rows = []

    with open(path, "r", encoding="utf-8") as f:

        for line in f:

            data = json.loads(line)

            rec = parse_record(data)

            if rec:
                rows.append(rec)

    df = pd.DataFrame(rows)

    # chuẩn hóa timezone → UTC
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)

    return df


# ==============================
# LABEL RULE
# ==============================

def label_from_phase(phase):

    if phase is None:
        return 1

    # baseline*
    if phase.startswith("baseline"):
        return 0

    return 1


# ==============================
# SLIDING WINDOW FEATURE
# ==============================

def build_windows(df):

    rows = []

    for i in range(len(df) - WINDOW_SIZE + 1):

        w = df.iloc[i:i+WINDOW_SIZE]

        phase_mode = w["phase"].mode()[0]

        row = {

            "scenario": w["scenario"].iloc[0],
            "window_id": i,

            "window_start": w["timestamp"].iloc[0],
            "window_end": w["timestamp"].iloc[-1],

            "phase": phase_mode,

            "power_mean": w["power"].mean(),
            "power_std": w["power"].std(),
            "power_min": w["power"].min(),
            "power_max": w["power"].max(),
            "power_range": w["power"].max() - w["power"].min(),

            "current_mean": w["current"].mean(),
            "current_std": w["current"].std(),

            "voltage_mean": w["voltage"].mean(),
            "voltage_std": w["voltage"].std()
        }

        row["label"] = label_from_phase(phase_mode)

        rows.append(row)

    return rows


# ==============================
# MAIN PIPELINE
# ==============================

def main():

    all_rows = []

    for path in RAW_FILES:

        print("Processing:", path)

        df = load_ndjson(path)

        rows = build_windows(df)

        all_rows.extend(rows)

    dataset = pd.DataFrame(all_rows)

    dataset = dataset.dropna()

    dataset = dataset.sort_values("window_start")

    dataset.to_csv(OUTPUT_FILE, index=False)

    print("\nDataset saved:", OUTPUT_FILE)
    print("Shape:", dataset.shape)


# ==============================
# RUN
# ==============================

if __name__ == "__main__":
    main()
