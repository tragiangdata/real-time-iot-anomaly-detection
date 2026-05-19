# DATASET OVERVIEW

## IoT Real-Time Anomaly Detection Dataset

Tài liệu này cung cấp cái nhìn tổng quan về dataset được sử dụng trong
project:

**IoT Real-Time Anomaly Detection**.

Dataset được thu từ **thiết bị IoT thực** nhằm phục vụ nghiên cứu và
giảng dạy về:

-   anomaly detection
-   time-series analysis
-   machine learning trên dữ liệu IoT

------------------------------------------------------------------------

# 1. Nguồn dữ liệu

Dữ liệu được thu từ hệ thống:

Athom Smart Plug ESP32-C3 (firmware Tasmota)

Thiết bị đo các thông số điện:

-   Power (công suất)
-   Voltage (điện áp)
-   Current (dòng điện)

Dữ liệu được gửi qua MQTT topic:

tele/device1/SENSOR

và được ghi lại bằng Python listener.

------------------------------------------------------------------------

# 2. Định dạng dữ liệu

Dataset được lưu dưới dạng:

NDJSON (Newline Delimited JSON)

Mỗi dòng trong file là một sample dữ liệu.

Ví dụ một sample:

``` json
{
  "timestamp": "2026-03-09T20:15:10",
  "scenario": "S3",
  "phase": "fan_L3",
  "power": 44.2,
  "voltage": 224.6,
  "current": 0.19
}
```

------------------------------------------------------------------------

# 3. Các kịch bản thí nghiệm

Dataset được xây dựng từ **ba kịch bản thực nghiệm chính**.

  Scenario   Mô tả                      Loại anomaly
  ---------- -------------------------- -------------------
  S1         baseline continuous load   không có
  S2         LED bật/tắt theo timer     step anomaly
  S3         thay đổi chế độ quạt       intensity anomaly

Ba kịch bản này giúp dataset chứa nhiều trạng thái vận hành khác nhau
của hệ thống.

------------------------------------------------------------------------

# 4. Scenario S1 -- Baseline

Mục tiêu:

Thu dữ liệu baseline ổn định của hệ thống.

Cấu hình:

fan chạy liên tục

Thời lượng:

≈ 60 phút

Dữ liệu này được dùng để:

-   học baseline của hệ thống
-   phân tích độ ổn định của tín hiệu năng lượng

------------------------------------------------------------------------

# 5. Scenario S2 -- Step anomaly

Mục tiêu:

Tạo anomaly rõ ràng bằng cách bật/tắt tải phụ.

Cấu hình:

fan chạy liên tục\
LED 9W bật/tắt theo timer

Khi LED bật:

power tăng đột ngột.

Đây là **step anomaly**.

------------------------------------------------------------------------

# 6. Scenario S3 -- Intensity anomaly

Mục tiêu:

Tạo anomaly tinh tế hơn bằng cách thay đổi chế độ quạt.

Baseline:

fan Level 2

Các trạng thái khác:

fan_L1\
fan_L3\
fan_L3_swing

Đây là **load intensity anomaly**.

------------------------------------------------------------------------

# 7. Phase đặc biệt

Trong S3 tồn tại phase:

transition_reset

Đây là đoạn chuyển trạng thái:

Level3 + Swing\
→ OFF\
→ Level2

Phase này không nên dùng để train model.

------------------------------------------------------------------------

# 8. Quy mô dataset

  Scenario   Duration    Samples (xấp xỉ)
  ---------- ----------- ------------------
  S1         \~60 phút   \~360
  S2         \~30 phút   \~180
  S3         \~30 phút   \~180

Sampling trung bình:

≈ 10 giây / sample

------------------------------------------------------------------------

# 9. Vai trò của dataset trong project

Dataset này được dùng cho các bước:

1.  Exploratory Data Analysis (EDA)
2.  Feature engineering
3.  Training anomaly detection models

Các mô hình dự kiến sử dụng:

-   Isolation Forest
-   One-Class SVM
-   Autoencoder

------------------------------------------------------------------------

# 10. Cấu trúc thư mục dataset

Dataset được lưu tại thư mục:

data/raw/

Ví dụ:

data/raw/s1_baseline_raw.ndjson\
data/raw/s2_anomaly_raw.ndjson\
data/raw/s3_fan_mode_anomaly.ndjson

------------------------------------------------------------------------

# 11. Kết luận

Dataset của project gồm ba kịch bản:

S1 baseline\
S2 step anomaly\
S3 subtle anomaly

Cấu trúc này giúp nghiên cứu hai dạng anomaly phổ biến trong hệ thống
IoT:

-   anomaly dạng bước (step anomaly)
-   anomaly dạng thay đổi cường độ tải (subtle anomaly)
