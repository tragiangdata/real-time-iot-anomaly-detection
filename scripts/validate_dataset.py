# validate_dataset.py
# Kiểm tra nhanh chất lượng dataset NDJSON

import json
import statistics
from datetime import datetime
import sys


if len(sys.argv) < 2:
    print("Usage: python validate_dataset.py <dataset_file>")
    sys.exit()

file_path = sys.argv[1]


timestamps = []
power = []
current = []
voltage = []

with open(file_path, "r", encoding="utf-8") as f:

    for line in f:

        data = json.loads(line)

        ts = datetime.fromisoformat(data["timestamp"])
        timestamps.append(ts)

        payload = data["payload"]

        if "ENERGY" in payload:
            e = payload["ENERGY"]

            power.append(e.get("Power"))
            current.append(e.get("Current"))
            voltage.append(e.get("Voltage"))


print("\n==============================")
print("DATASET VALIDATION REPORT")
print("==============================\n")


sample_count = len(timestamps)

print("Sample count:", sample_count)


# ==================================================
# TelePeriod check
# ==================================================

intervals = []

for i in range(1, len(timestamps)):
    delta = (timestamps[i] - timestamps[i-1]).total_seconds()
    intervals.append(delta)

if intervals:

    mean_dt = statistics.mean(intervals)
    min_dt = min(intervals)
    max_dt = max(intervals)
    std_dt = statistics.stdev(intervals)

    print("\nSampling interval (seconds):")
    print("Mean :", round(mean_dt,3))
    print("Std  :", round(std_dt,3))
    print("Min  :", round(min_dt,3))
    print("Max  :", round(max_dt,3))


# ==================================================
# Power stats
# ==================================================

if power:

    print("\nPower stats (W):")
    print("Mean :", round(statistics.mean(power),2))
    print("Std  :", round(statistics.stdev(power),2))
    print("Min  :", min(power))
    print("Max  :", max(power))


# ==================================================
# Current stats
# ==================================================

if current:

    print("\nCurrent stats (A):")
    print("Mean :", round(statistics.mean(current),4))
    print("Std  :", round(statistics.stdev(current),4))


# ==================================================
# Voltage stats
# ==================================================

if voltage:

    print("\nVoltage stats (V):")
    print("Mean :", round(statistics.mean(voltage),2))
    print("Std  :", round(statistics.stdev(voltage),2))


print("\nValidation finished.")

#Hướng dẫn cách sử dụng:
'''
1. Lưu đoạn code trên vào file validate_dataset.py
2. Mở terminal và điều hướng đến thư mục chứa file validate_dataset.py
3. Chạy lệnh sau để kiểm tra dataset:
python validate_dataset.py <đường_dẫn_đến_file_dataset.ndjson>
#Ví dụ:
python validate_dataset.py data/raw/s1_baseline_raw.ndjson
'''
'''
==========================================
Output ví dụ khi chạy validate_dataset.py trên một file dataset mẫu:
==========================================
DATASET VALIDATION REPORT

Sample count: 180

Sampling interval (seconds)
Mean : 9.999
Std  : 0.021
Min  : 9.96
Max  : 10.04

Power stats
Mean : 43.0
Std  : 0.20
Min  : 42
Max  : 44
'''
