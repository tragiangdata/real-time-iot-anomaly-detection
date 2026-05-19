# DATASET SCHEMA

## Chuẩn cấu trúc dữ liệu cho project IoT Anomaly Detection

Tài liệu này định nghĩa **cấu trúc chính thức của dataset raw** dùng
trong project:

IoT Real-Time Anomaly Detection.

Mục tiêu:

-   đảm bảo mọi thành viên hiểu đúng dữ liệu;
-   tránh suy diễn sai khi viết notebook;
-   đảm bảo dataset nhất quán giữa các scenario.

------------------------------------------------------------------------

# 1. Tổng quan dataset

Dataset được thu từ hệ thống:

Athom Smart Plug ESP32-C3 (Tasmota)

truyền dữ liệu qua MQTT topic:

tele/device1/SENSOR

Dữ liệu được ghi ra file:

NDJSON (Newline Delimited JSON)

Mỗi dòng là một sample.

------------------------------------------------------------------------

# 2. Các kịch bản dữ liệu (Scenarios)

Dataset gồm **3 kịch bản chính**.

  Scenario   Ý nghĩa                     Loại anomaly
  ---------- --------------------------- -------------------
  S1         Baseline continuous load    Không có
  S2         LED 9W bật/tắt theo timer   Step anomaly
  S3         Thay đổi chế độ quạt        Intensity anomaly

Ý nghĩa khoa học:

S2 giúp mô hình học anomaly dạng **bật/tắt tải**.

S3 giúp mô hình học anomaly dạng **thay đổi cường độ tải** (subtle
anomaly).

------------------------------------------------------------------------

# 3. Cấu trúc dữ liệu mỗi sample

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

# 4. Ý nghĩa các trường

  Field       Kiểu       Ý nghĩa
  ----------- ---------- ------------------------
  timestamp   datetime   thời điểm nhận dữ liệu
  scenario    string     S1, S2 hoặc S3
  phase       string     trạng thái hệ thống
  power       float      công suất tiêu thụ (W)
  voltage     float      điện áp (V)
  current     float      dòng điện (A)

------------------------------------------------------------------------

# 5. Phase theo từng scenario

## 5.1 Scenario S1

S1 là baseline continuous load.

Phase:

baseline

Không có anomaly.

------------------------------------------------------------------------

## 5.2 Scenario S2

S2 tạo anomaly bằng **LED 9W bật/tắt theo timer**.

Phase:

baseline\
anomaly_LED_ON

Đặc điểm:

-   anomaly xảy ra khi LED bật
-   power tăng rõ rệt so với baseline

------------------------------------------------------------------------

## 5.3 Scenario S3

S3 tạo anomaly bằng **thay đổi chế độ quạt**.

Baseline của S3:

Level 2

Các phase:

baseline_L2\
fan_L1\
fan_L3\
fan_L3_swing\
transition_reset

Ý nghĩa:

  Phase              Ý nghĩa
  ------------------ -----------------------
  baseline_L2        trạng thái nền
  fan_L1             tải thấp hơn baseline
  fan_L3             tải cao hơn baseline
  fan_L3_swing       tải cao + dao động
  transition_reset   reset trạng thái quạt

------------------------------------------------------------------------

# 6. Quy ước nhãn cho Machine Learning

Khi huấn luyện mô hình anomaly detection nên gộp nhãn như sau.

## Normal

baseline\
baseline_L2

## Anomaly

anomaly_LED_ON\
fan_L1\
fan_L3\
fan_L3_swing

## Special event (không dùng để train)

transition_reset

Phase này nên:

-   loại khỏi tập train
-   hoặc xử lý riêng.

------------------------------------------------------------------------

# 7. Kích thước dataset

Thời lượng thí nghiệm khác nhau giữa các scenario.

  Scenario   Duration    Sampling   Samples (xấp xỉ)
  ---------- ----------- ---------- ------------------
  S1         \~60 phút   \~10s      \~360
  S2         \~30 phút   \~10s      \~180
  S3         \~30 phút   \~10s      \~180

Giải thích:

S1 được thu dài hơn để mô hình học baseline ổn định.

S2 và S3 tập trung vào thu các đoạn anomaly.

------------------------------------------------------------------------

# 8. Lưu ý về sampling

Dữ liệu được gửi từ Tasmota với TelePeriod ≈ 10 giây.

Tuy nhiên:

-   MQTT
-   WiFi
-   hệ điều hành

có thể tạo **jitter nhỏ**.

Do đó khoảng cách timestamp **không hoàn toàn đều tuyệt đối**.

Trong bước xử lý dữ liệu nên:

-   kiểm tra khoảng cách thời gian
-   resample nếu cần.

------------------------------------------------------------------------

# 9. Quy tắc sử dụng dataset

Nguyên tắc bắt buộc:

1.  Không chỉnh sửa file raw bằng tay.
2.  Mỗi scenario lưu file riêng.
3.  Không trộn dữ liệu giữa các scenario.

Ví dụ:

data/raw/s1_baseline_raw.ndjson\
data/raw/s2_anomaly_raw.ndjson\
data/raw/s3_fan_mode_anomaly.ndjson

------------------------------------------------------------------------

# 10. Kết luận

Dataset gồm ba kịch bản S1, S2, S3 tạo thành bộ dữ liệu hoàn chỉnh cho
bài toán:

IoT Real-Time Anomaly Detection.

Dataset này cho phép nghiên cứu:

-   anomaly dạng bước (step anomaly)
-   anomaly dạng thay đổi cường độ tải (subtle anomaly)

và phục vụ trực tiếp cho các mô hình:

Isolation Forest\
One-Class SVM\
Autoencoder
