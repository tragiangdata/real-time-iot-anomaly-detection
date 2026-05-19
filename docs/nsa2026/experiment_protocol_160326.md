
# GIAO THỨC THỰC NGHIỆM CHÍNH THỨC – 16/03/2026
## File: experiment_protocol_160326.md

Dự án: Phát hiện bất thường trong dữ liệu IoT thời gian thực bằng các mô hình học máy  
Liên quan: KLTN K16 + track bài báo NSA2026

---

# 1. Mục đích của tài liệu

Tài liệu này dùng để **chốt cấu hình thực nghiệm và pipeline dữ liệu chính thức** của dự án đến thời điểm 16/03/2026.

Mục tiêu:

- tránh lệch cấu hình giữa các phiên làm việc;
- thống nhất thiết bị, script, dữ liệu và tham số xử lý;
- tạo căn cứ chuẩn để tiếp tục EDA chuẩn hóa và giai đoạn ML.

---

# 2. Cấu hình phần cứng chính thức

## 2.1. Thiết bị đo

- Athom Smart Plug ESP32-C3
- Firmware: Tasmota

## 2.2. Tải nền dùng cho toàn bộ project

Tải nền duy nhất dùng cho cả ba scenario:

- **quạt 47W**

Lưu ý quan trọng:

- Không sử dụng quạt khác thay thế trong ba kịch bản S1, S2, S3.
- Mọi ghi chú cũ nhắc đến cấu hình quạt khác (ví dụ 52W) đều **không còn hiệu lực** trong protocol hiện hành.

## 2.3. Tải gây anomaly của S2

- đèn LED 9W
- điều khiển bằng công tắc / ổ cắm timer

---

# 3. Cấu hình MQTT chính thức

- Broker IP: `192.168.1.146`
- Port: `1883`

Topic dữ liệu:

- `tele/device1/SENSOR`

Topic điều khiển (nếu cần):

- `cmnd/device1/Power`

Chu kỳ gửi dữ liệu:

- TelePeriod xấp xỉ `10 giây`

---

# 4. Ba kịch bản thu dữ liệu chính thức

## 4.1. S1 – Baseline

File raw:

- `data/raw/s1_baseline_raw.ndjson`

Script thu:

- `s1_baseline_listener.py`

Mục tiêu:

- ghi nhận tín hiệu nền ổn định của hệ thống

Cấu hình:

- quạt 47W chạy liên tục
- không có anomaly

Thời lượng script:

- `30 phút`

---

## 4.2. S2 – Controlled anomaly

File raw:

- `data/raw/s2_anomaly_raw.ndjson`

Script thu:

- `s2_anomaly_listener.py`

Mục tiêu:

- tạo anomaly có kiểm soát bằng tải phụ

Cấu hình:

- quạt 47W chạy liên tục
- đèn LED 9W bật / tắt bằng timer

Thời lượng script:

- `58 phút`

Đặc điểm anomaly:

- anomaly dạng step change
- mỗi anomaly kéo dài khoảng `3 phút`

---

## 4.3. S3 – Fan mode anomaly

File raw:

- `data/raw/s3_fan_mode_anomaly.ndjson`

Script thu:

- `s3_mode_anomaly_listener.py`

Mục tiêu:

- ghi nhận bất thường / biến thiên do trạng thái vận hành của quạt

Cấu hình:

- vẫn dùng cùng quạt nền 47W
- thay đổi trạng thái vận hành theo timeline S3

Thời lượng script:

- `30 phút`

Đặc điểm anomaly:

- không phải bật thêm tải phụ như S2
- biểu hiện dưới dạng biến thiên chế độ vận hành

---

# 5. Dạng dữ liệu raw chính thức

Tất cả dữ liệu raw được lưu theo định dạng:

- `NDJSON`

Thư mục lưu:

- `data/raw/`

Các file raw chính thức hiện tại:

- `s1_baseline_raw.ndjson`
- `s2_anomaly_raw.ndjson`
- `s3_fan_mode_anomaly.ndjson`

---

# 6. Khác biệt schema giữa các dataset raw

## 6.1. S1 và S2

Các giá trị năng lượng nằm trong:

- `payload -> ENERGY`

Cần parse các trường:

- `Power`
- `Voltage`
- `Current`

## 6.2. S3

Các giá trị năng lượng nằm trực tiếp ở mức root:

- `power`
- `voltage`
- `current`

Điểm này là một khác biệt rất quan trọng và đã được xử lý trong script tạo feature dataset.

---

# 7. Cấu hình feature engineering chính thức

## 7.1. Script chuẩn

- `build_feature_dataset.py`

## 7.2. File đầu ra

- `data/processed/ml_dataset.csv`

## 7.3. Sliding window

- `WINDOW_SIZE = 6`

Với TelePeriod ≈ 10 giây:

- 1 window ≈ 60 giây

## 7.4. Feature được tạo

- `power_mean`
- `power_std`
- `power_min`
- `power_max`
- `power_range`
- `current_mean`
- `current_std`
- `voltage_mean`
- `voltage_std`

## 7.5. Metadata được giữ lại

- `scenario`
- `window_id`
- `window_start`
- `window_end`
- `phase`

---

# 8. Quy tắc gán nhãn

Cột `label` được sinh từ `phase` theo quy tắc:

- phase bắt đầu bằng `baseline...` → `label = 0`
- các phase còn lại → `label = 1`

Ý nghĩa:

- `0` = normal / baseline
- `1` = anomaly

---

# 9. Trạng thái hiện tại của `ml_dataset.csv`

Sau khi rebuild, dataset cuối cùng có:

- shape: `(692, 15)`

Schema:

- `scenario`
- `window_id`
- `window_start`
- `window_end`
- `phase`
- `power_mean`
- `power_std`
- `power_min`
- `power_max`
- `power_range`
- `current_mean`
- `current_std`
- `voltage_mean`
- `voltage_std`
- `label`

Phân bố theo scenario:

- `S1 = 175`
- `S2 = 342`
- `S3 = 175`

Phân bố label:

- `label 0 = 561`
- `label 1 = 131`

---

# 10. Kết quả kiểm định quan trọng đã xác nhận

## 10.1. Sampling interval

- xấp xỉ `9.88 giây`

## 10.2. Baseline stability

S1 có drift rất nhỏ:

- rolling mean khoảng `42.9 → 43.05`

## 10.3. Temporal anomaly clustering

Anomaly xuất hiện theo block, không phải điểm nhiễu đơn lẻ.

## 10.4. Hai mức độ anomaly

- S2: anomaly mạnh
- S3: anomaly nhẹ hơn

---

# 11. Ý nghĩa đối với giai đoạn ML

Dữ liệu hiện tại đã đủ điều kiện để chuyển sang:

- EDA chuẩn hóa trên `ml_dataset.csv`
- xây dựng baseline models
- đánh giá anomaly detection

Lưu ý:

- absolute timestamp giữa S1, S2, S3 không dùng để so sánh trực tiếp vì các experiment được thu vào các ngày / thời điểm khác nhau;
- timestamp chủ yếu dùng để truy vết và kiểm định nội bộ.

---

# 12. Chốt protocol hiện hành

Từ thời điểm này, pipeline chuẩn của project được hiểu là:

Thiết bị IoT (quạt nền 47W + Tasmota plug)  
→ MQTT  
→ raw NDJSON  
→ `build_feature_dataset.py`  
→ `ml_dataset.csv`  
→ EDA chuẩn hóa  
→ mô hình anomaly detection

Tài liệu này được dùng như **protocol chuẩn tham chiếu** cho các phiên làm việc tiếp theo.
