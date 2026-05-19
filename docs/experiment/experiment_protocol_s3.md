# EXPERIMENT PROTOCOL S3
## Quy trình thực hiện chi tiết cho kịch bản S3 – Fan Mode Anomaly

Tài liệu này mô tả theo kiểu **thao tác thực địa** để chạy kịch bản S3.  
Nếu `experiment_master_protocol.md` là tài liệu mang tính nguyên tắc chung, thì file này là tài liệu **thực chiến** cho lần thu dữ liệu S3.

---

## 1. Mục đích của S3

S3 được thiết kế để tạo ra **anomaly dạng thay đổi cường độ tải** thay vì anomaly bật/tắt tải như S2.

Ý tưởng của S3 là:

- baseline của hệ thống là **quạt ở Level 2**;
- anomaly được tạo bởi việc đổi chế độ quạt:
  - giảm xuống Level 1;
  - tăng lên Level 3;
  - tăng lên Level 3 kết hợp Swing;
- dữ liệu S3 giúp mô hình học được **subtle anomaly**;
- S3 bổ sung cho S2 để bộ dữ liệu có cả:
  - load ON/OFF anomaly;
  - load intensity anomaly.

---

## 2. Vai trò của S3 trong project

Ở giai đoạn hiện tại của project, dữ liệu được tổ chức theo ba kịch bản chính:

- **S1**: baseline continuous load;
- **S2**: controlled anomaly bằng LED 9W bật/tắt theo timer;
- **S3**: fan mode anomaly – thay đổi cường độ tải bằng các mức quạt.

Ý nghĩa của S3 là:

- làm giàu dataset thực nghiệm cho KLTN;
- tạo thêm một loại anomaly khó hơn cho ML;
- phục vụ so sánh giữa các mô hình Isolation Forest, One-Class SVM và Autoencoder.

---

## 3. Cấu hình vật lý của S3

### 3.1. Thiết bị chính

- ổ cắm thông minh Athom Smart Plug ESP32-C3 chạy Tasmota;
- quạt điện dùng làm tải thực nghiệm;
- MQTT Broker Mosquitto trên máy cục bộ;
- script Python listener.

### 3.2. Tải nền và bất thường

Trong S3, **chỉ dùng quạt**, không dùng LED 9W và không dùng timer.

- baseline: quạt chạy ở **Level 2**;
- anomaly: quạt chuyển sang các mode khác.

### 3.3. Đặc điểm thực tế của quạt

Qua thực nghiệm, quạt có một ràng buộc vận hành quan trọng:

> khi đang ở chế độ Swing, muốn tắt Swing thì phải tắt quạt hoàn toàn rồi bật lại.

Do đó, protocol S3 phải ghi nhận một đoạn chuyển trạng thái riêng:

- `transition_reset`

thay vì giả định rằng quạt có thể chuyển trực tiếp từ `Level 3 + Swing` về `Level 2` một cách mượt mà.

---

## 4. Script chính thức của S3

Script được dùng cho S3 là:

`s3_mode_anomaly_listener.py`

Vai trò của script:

- subscribe MQTT ở topic `tele/device1/SENSOR`;
- đọc payload năng lượng từ Tasmota;
- gán `phase` theo timeline đã chốt của S3;
- ghi dữ liệu ra file NDJSON riêng của S3.

Script này chỉ đóng vai trò:

- **listener**;
- **logger**;
- **phase labeler**.

Script **không điều khiển quạt**.

---

## 5. File đầu ra của S3

Khuyến nghị lưu file raw chính thức của S3 tại:

`data/raw/s3_fan_mode_anomaly.ndjson`

Nguyên tắc:

- không trộn S3 vào file của S1 hoặc S2;
- không sửa tay file raw;
- nếu chạy lại một run mới, phải đổi tên file hoặc ghi chú rõ version.

---

## 6. Timeline chính thức của S3

Timeline cuối cùng của S3 được chốt như sau:

| Khoảng thời gian | Hành động thực tế | Phase |
|---|---|---|
| 00:00–05:00 | Level 2 | `baseline_L2` |
| 05:00–05:50 | Level 1 | `fan_L1` |
| 05:50–09:00 | Level 2 | `baseline_L2` |
| 09:00–09:40 | Level 3 | `fan_L3` |
| 09:40–13:00 | Level 2 | `baseline_L2` |
| 13:00–14:10 | Level 3 + Swing | `fan_L3_swing` |
| 14:10–14:20 | OFF → bật lại Level 2 | `transition_reset` |
| 14:20–18:00 | Level 2 | `baseline_L2` |
| 18:00–18:45 | Level 1 | `fan_L1` |
| 18:45–23:00 | Level 2 | `baseline_L2` |
| 23:00–23:35 | Level 3 | `fan_L3` |
| 23:35–30:00 | Level 2 | `baseline_L2` |

---

## 7. Ý nghĩa của các phase trong S3

### 7.1. `baseline_L2`

Đây là trạng thái nền chuẩn của S3.  
Mọi đánh giá anomaly trong S3 đều lấy `Level 2` làm mốc tham chiếu.

### 7.2. `fan_L1`

Anomaly theo hướng **giảm tải nhẹ** so với baseline.

### 7.3. `fan_L3`

Anomaly theo hướng **tăng tải nhẹ** so với baseline.  
Đây là anomaly khó hơn vì mức công suất khá gần baseline.

### 7.4. `fan_L3_swing`

Anomaly mạnh nhất trong S3.  
Vừa tăng tải, vừa có thêm dao động do Swing.

### 7.5. `transition_reset`

Đây không phải baseline và cũng không nên xem như anomaly chính thức.  
Nó là đoạn chuyển trạng thái bắt buộc do ràng buộc vận hành của quạt.

Trong bước ML về sau, phase này có thể:

- loại bỏ khỏi tập train;
- hoặc giữ riêng như một special event.

---

## 8. Các bước chạy S3

### Bước 1. Kiểm tra MQTT đang hoạt động

Mở terminal kiểm tra nhanh:

```bash
mosquitto_sub -h 192.168.1.146 -t tele/device1/SENSOR
```

Nếu thấy payload JSON từ Tasmota xuất hiện đều đặn, hệ thống đã sẵn sàng.

### Bước 2. Làm sạch file dữ liệu S3 cũ

Xóa file cũ trước khi chạy một run mới:

```bash
del data\raw\s3_fan_mode_anomaly.ndjson
```

hoặc tạo lại file rỗng nếu cần.

Nguyên tắc:

> mỗi run chính thức phải bắt đầu với file raw sạch.

### Bước 3. Bật quạt ở Level 2

Đây là baseline của S3.  
Cần đảm bảo quạt vào đúng Level 2 trước khi chạy script.

### Bước 4. Mở terminal tại thư mục `scripts`

### Bước 5. Chạy script

```bash
python s3_mode_anomaly_listener.py
```

### Bước 6. Theo dõi đồng hồ và thao tác quạt đúng timeline

Trong toàn bộ 30 phút, người chạy thí nghiệm thao tác quạt bằng tay theo timeline S3 đã chốt.

### Bước 7. Lưu ý đặc biệt tại mốc 14:10

Tại mốc này phải thực hiện đúng:

- tắt quạt hoàn toàn;
- đưa quạt ra khỏi trạng thái Swing;
- bật lại ở Level 2.

Không được giả định rằng chỉ cần giảm speed là Swing sẽ tự tắt.

### Bước 8. Chờ script tự dừng

Script S3 được thiết kế để tự dừng sau khoảng 30 phút thực nghiệm.

### Bước 9. Kiểm tra file raw sau khi kết thúc

File cần kiểm tra:

`data/raw/s3_fan_mode_anomaly.ndjson`

---

## 9. Kết quả mong đợi của S3

Nếu run S3 đạt yêu cầu, dữ liệu phải có các đặc điểm sau:

- `baseline_L2` tương đối ổn định;
- `fan_L1` thấp hơn baseline;
- `fan_L3` cao hơn baseline nhưng có thể khá gần baseline;
- `fan_L3_swing` cao hơn baseline rõ rệt;
- `transition_reset` xuất hiện ngắn và không phá hỏng run.

---

## 10. Nhận xét từ lần thu S3 đã chốt trong phiên này

Từ run S3 đã được chấp nhận trong phiên làm việc này, các nhận xét thực nghiệm quan trọng là:

- baseline Level 2 quanh khoảng **42W**;
- `fan_L1` quanh khoảng **39–40W**;
- `fan_L3` quanh khoảng **43–44W**;
- `fan_L3_swing` quanh khoảng **48W**;
- `fan_L3` là anomaly khó nhất vì khá gần baseline;
- run hiện tại đủ tốt để dùng tiếp cho EDA và ML.

---

## 11. Cách dùng dữ liệu S3 trong các bước sau

### Với EDA

Có thể dùng toàn bộ file S3 để:

- vẽ Power theo thời gian;
- kiểm tra sự khác biệt giữa các phase;
- trực quan hóa tính chất subtle anomaly.

### Với ML

Khuyến nghị:

- `baseline_L2` → normal;
- `fan_L1`, `fan_L3`, `fan_L3_swing` → anomaly;
- `transition_reset` → ignore / drop khỏi train.

---

## 12. Kết luận

Tài liệu này là hướng dẫn thực địa chính thức cho S3.  
Mọi lần chạy lại hoặc mọi notebook xử lý dữ liệu S3 về sau phải bám theo timeline, phase label và nguyên tắc đã chốt trong file này.
