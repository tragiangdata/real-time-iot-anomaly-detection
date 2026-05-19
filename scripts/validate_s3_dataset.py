import json
import pandas as pd
import matplotlib.pyplot as plt

# ==========================
# LOAD DATA
# ==========================

file_path = "data/raw/s3_mode_raw.ndjson"

records = []

with open(file_path, "r", encoding="utf-8") as f:
    for line in f:
        records.append(json.loads(line))

df = pd.DataFrame(records)

# ==========================
# TIME PROCESSING
# ==========================

df["timestamp"] = pd.to_datetime(df["timestamp"])
df = df.sort_values("timestamp")

df["delta"] = df["timestamp"].diff().dt.total_seconds()

# ==========================
# BASIC INFO
# ==========================

print("\n===== DATASET INFO =====")

print("Total samples:", len(df))
print("Start time:", df["timestamp"].min())
print("End time:", df["timestamp"].max())

print("\nSampling interval stats (seconds):")
print(df["delta"].describe())

# ==========================
# PHASE COUNT
# ==========================

print("\n===== PHASE DISTRIBUTION =====")

print(df["phase"].value_counts())

# ==========================
# POWER STATISTICS
# ==========================

print("\n===== POWER BY PHASE =====")

print(df.groupby("phase")["power"].describe())

# ==========================
# QUICK PLOT
# ==========================

plt.figure(figsize=(12,5))

plt.plot(df["timestamp"], df["power"])

plt.title("S3 Power Timeline")
plt.xlabel("Time")
plt.ylabel("Power (W)")

plt.show()
