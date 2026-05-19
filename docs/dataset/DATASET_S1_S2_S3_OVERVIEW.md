# DATASET OVERVIEW – S1, S2, S3
## IoT Real-Time Anomaly Detection Project

Tài liệu này mô tả tổng quan các dataset được thu thập trong project
IoT Real-Time Anomaly Detection.

Ba kịch bản dữ liệu được thiết kế để mô phỏng các trạng thái hoạt động
khác nhau của thiết bị điện trong môi trường thực.

---

# 1. Kiến trúc thu dữ liệu

Luồng dữ liệu của hệ thống:

Smart Plug (ESP32-C3, Tasmota)
        │
        │ MQTT publish
        ▼
Mosquitto MQTT Broker
        │
        │ subscribe
        ▼
Python Listener Script
        │
        ▼
NDJSON Dataset

MQTT topic:

tele/device1/STATE

Chu kỳ gửi dữ liệu:

TelePeriod ≈ 10 seconds

---

# 2. Cấu trúc dữ liệu

Ví dụ một record:

{
  "timestamp": "2026-03-09T10:20:05",
  "voltage": 221,
  "current": 0.21,
  "power": 46,
  "phase": "baseline"
}

Các trường dữ liệu:

timestamp – thời điểm đo  
voltage – điện áp (V)  
current – dòng điện (A)  
power – công suất (W)  
phase – trạng thái hoạt động

---

# 3. Dataset S1 – Baseline

File:

data/raw/s1_baseline_raw.ndjson

Mục tiêu:

- thu dữ liệu tải ổn định
- tạo baseline cho hệ thống

Cấu hình:

- quạt Panasonic 220V ~52W chạy liên tục
- không có anomaly

Đặc điểm:

- power ổn định
- dao động nhỏ

---

# 4. Dataset S2 – Timer Anomaly

File:

data/raw/s2_anomaly_raw.ndjson

Mục tiêu:

- tạo anomaly bằng cách bật/tắt tải phụ

Cấu hình:

- quạt chạy liên tục
- LED 9W bật/tắt bằng timer

Đặc điểm anomaly:

LED ON  → power tăng  
LED OFF → power giảm

Loại anomaly:

step change anomaly

---

# 5. Dataset S3 – Fan Mode Anomaly

File:

data/raw/s3_fan_mode_anomaly.ndjson

Mục tiêu:

- mô phỏng anomaly khi thiết bị chạy nhiều mức công suất

Cấu hình:

quạt chạy các mode:

fan_mode_1  
fan_mode_2  
fan_mode_3

Ngoài ra có phase:

transition_reset

phase này xuất hiện khi chuyển tốc độ quạt.

Loại anomaly:

multi-state anomaly

---

# 6. So sánh ba dataset

Dataset | Mô tả | Loại anomaly
S1 | baseline | none
S2 | timer | step anomaly
S3 | fan mode | multi-state anomaly

---

# 7. Vai trò trong pipeline

S1 → học baseline  
S2 → phát hiện step anomaly  
S3 → phát hiện multi-state anomaly

Các dataset được dùng cho:

- EDA
- feature engineering
- huấn luyện model anomaly detection

---

# 8. Định dạng dataset

Tất cả dữ liệu được lưu dưới dạng:

NDJSON (Newline Delimited JSON)

Ưu điểm:

- ghi dữ liệu streaming
- dễ xử lý bằng Python
- mở rộng dataset dễ dàng

---

# 9. Kết luận

Ba dataset S1, S2, S3 tạo thành bộ dữ liệu hoàn chỉnh cho nghiên cứu
IoT anomaly detection trong môi trường thực.

Thiết kế ba kịch bản giúp:

- kiểm thử nhiều dạng anomaly
- đánh giá hiệu quả mô hình machine learning
- phục vụ khóa luận và bài báo khoa học.