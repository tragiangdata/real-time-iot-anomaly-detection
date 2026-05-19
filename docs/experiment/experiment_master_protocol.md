# EXPERIMENT MASTER PROTOCOL

## Quy trình tổng thể thu dữ liệu IoT cho project anomaly detection

Tài liệu này mô tả **nguyên tắc chung của toàn bộ các thí nghiệm thu dữ
liệu**.

Các protocol chi tiết của từng kịch bản được mô tả ở các file riêng.

------------------------------------------------------------------------

# 1. Mục tiêu của hệ thống thí nghiệm

Mục tiêu của project:

-   thu dữ liệu IoT thực từ thiết bị điện;
-   tạo dataset phục vụ nghiên cứu anomaly detection;
-   kiểm chứng các mô hình ML:

Isolation Forest\
One-Class SVM\
Autoencoder.

------------------------------------------------------------------------

# 2. Kiến trúc hệ thống

Hệ thống thí nghiệm gồm:

Fan / LED\
↓\
Athom Smart Plug (Tasmota)\
↓\
MQTT Broker (Mosquitto)\
↓\
Python Listener\
↓\
NDJSON Dataset

Topic MQTT:

tele/device1/SENSOR

------------------------------------------------------------------------

# 3. Thiết bị sử dụng

Thiết bị chính:

-   Athom Smart Plug ESP32-C3
-   quạt điện
-   đèn LED 9W
-   máy tính chạy MQTT broker

Phần mềm:

-   Mosquitto MQTT
-   Python
-   paho-mqtt

------------------------------------------------------------------------

# 4. Sampling dữ liệu

Tasmota gửi dữ liệu định kỳ:

TelePeriod ≈ 10 giây

Do đó dataset có:

\~6 samples/phút

------------------------------------------------------------------------

# 5. Các kịch bản thí nghiệm

Dataset gồm 3 kịch bản.

------------------------------------------------------------------------

# 5.1 Scenario S1 -- Baseline

Mục tiêu:

thu dữ liệu baseline ổn định.

Cấu hình:

fan chạy liên tục\
không có tải phụ

Anomaly:

không có

Thời lượng thí nghiệm:

≈ 60 phút

------------------------------------------------------------------------

# 5.2 Scenario S2 -- LED ON/OFF anomaly

Mục tiêu:

tạo anomaly bằng cách bật/tắt tải phụ.

Cấu hình:

fan chạy liên tục\
LED 9W bật/tắt bằng timer

Đặc điểm anomaly:

step anomaly

Thời lượng:

≈ 30 phút

------------------------------------------------------------------------

# 5.3 Scenario S3 -- Fan mode anomaly

Mục tiêu:

tạo anomaly bằng cách thay đổi chế độ quạt.

Baseline:

fan Level 2

Các trạng thái anomaly:

fan_L1\
fan_L3\
fan_L3_swing

Đặc điểm:

-   anomaly tinh tế hơn S2
-   thay đổi cường độ tải

Thời lượng:

≈ 30 phút

------------------------------------------------------------------------

# 6. Phase đặc biệt

Trong S3 tồn tại phase:

transition_reset

Đây là đoạn:

Level3 + Swing\
→ OFF\
→ Level2

Phase này:

-   không phải baseline
-   không phải anomaly

Khi train ML nên loại khỏi tập train.

------------------------------------------------------------------------

# 7. Quy tắc ghi dữ liệu

Nguyên tắc:

-   mỗi scenario một file riêng
-   không trộn dữ liệu
-   không sửa tay dataset

Ví dụ:

data/raw/s1_baseline_raw.ndjson\
data/raw/s2_anomaly_raw.ndjson\
data/raw/s3_fan_mode_anomaly.ndjson

------------------------------------------------------------------------

# 8. Pipeline sau khi thu dữ liệu

Sau khi thu dataset, pipeline gồm:

1.  Dataset validation
2.  EDA
3.  Feature engineering
4.  Model training
5.  Evaluation

------------------------------------------------------------------------

# 9. Kết luận

Ba kịch bản S1, S2, S3 tạo thành dataset hoàn chỉnh cho project:

IoT Real-Time Anomaly Detection.

Dataset cho phép nghiên cứu:

-   anomaly dạng bước (step anomaly)
-   anomaly dạng thay đổi cường độ tải (subtle anomaly)
