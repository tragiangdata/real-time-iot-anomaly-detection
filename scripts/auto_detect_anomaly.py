import json
import pandas as pd
import matplotlib.pyplot as plt

# =========================
# LOAD DATA
# =========================

file_path = "data/raw/s3_mode_raw.ndjson"

records = []

with open(file_path,"r",encoding="utf-8") as f:
    for line in f:
        records.append(json.loads(line))

df = pd.DataFrame(records)

df["timestamp"] = pd.to_datetime(df["timestamp"])
df = df.sort_values("timestamp")

# =========================
# BASELINE ESTIMATION
# =========================

baseline_mean = df["power"].mean()
baseline_std = df["power"].std()

threshold = 2 * baseline_std

print("Baseline mean:",baseline_mean)
print("Std:",baseline_std)
print("Threshold:",threshold)

# =========================
# ANOMALY DETECTION
# =========================

df["deviation"] = abs(df["power"] - baseline_mean)

df["anomaly"] = df["deviation"] > threshold

# =========================
# FIND ANOMALY SEGMENTS
# =========================

segments = []

start = None

for i,row in df.iterrows():

    if row["anomaly"] and start is None:
        start = row["timestamp"]

    if not row["anomaly"] and start is not None:
        end = row["timestamp"]
        segments.append((start,end))
        start = None

print("\nDetected anomaly segments:")

for s in segments:
    print(s)

# =========================
# PLOT
# =========================

plt.figure(figsize=(12,5))

plt.plot(df["timestamp"],df["power"],label="power")

anomaly_points = df[df["anomaly"]]

plt.scatter(
    anomaly_points["timestamp"],
    anomaly_points["power"],
    color="red",
    s=10,
    label="anomaly"
)

plt.legend()

plt.title("Automatic anomaly detection")

plt.xlabel("time")
plt.ylabel("power")

plt.show()
