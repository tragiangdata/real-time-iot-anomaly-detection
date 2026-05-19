# EXPERIMENT PROTOCOL S1 – S2  
## Quy trình thực hiện chi tiết cho hai kịch bản thu dữ liệu

Tài liệu này mô tả theo kiểu **thao tác thực địa**: cần chuẩn bị gì, cắm nối thế nào, chạy script nào, kiểm tra gì và lưu file ra sao.  
Nếu `experiment_master_protocol.md` là tài liệu mang tính “hiến pháp”, thì file này là tài liệu “thực chiến” để trực tiếp chạy thí nghiệm.

---

## 1. Mục đích của tài liệu

Tài liệu này được dùng để:

- hướng dẫn chạy đúng kịch bản S1;
- hướng dẫn chạy đúng kịch bản S2;
- tránh mỗi lần chạy lại làm theo một kiểu khác nhau;
- tạo căn cứ để ghi log và kiểm tra dữ liệu.

---

## 2. Chuẩn bị chung trước khi chạy S1 hoặc S2

Trước mỗi lần chạy, cần kiểm tra các điều kiện chung sau:

### 2.1. Hạ tầng mạng
- máy chủ cục bộ đang hoạt động bình thường;
- MQTT broker Mosquitto đang chạy;
- thiết bị Tasmota kết nối được vào mạng;
- có thể nhận dữ liệu ở topic `tele/device1/SENSOR`.

### 2.2. Thiết bị
- ổ cắm Tasmota hoạt động bình thường;
- quạt 47W hoạt động bình thường;
- đèn LED 9W hoạt động bình thường;
- ổ cắm timer hoạt động bình thường.

### 2.3. Cấu hình Tasmota
- Topic: `device1`
- TelePeriod: `10`

### 2.4. Script
Phải dùng **đúng script đã chốt**, không chạy lẫn script cũ.

- S1: `s1_baseline_listener.py`
- S2: `s2_anomaly_listener.py`

---

## 3. Kịch bản S1 – Baseline continuous load

### 3.1. Mục tiêu

Thu dữ liệu nền khi hệ thống vận hành ổn định, không có anomaly.

### 3.2. Cấu hình vật lý

- cắm quạt 47W vào ổ Tasmota;
- bật quạt chạy liên tục;
- không cắm LED 9W qua timer vào kịch bản này.

### 3.3. Ý nghĩa của dữ liệu S1

Dữ liệu S1 dùng để trả lời câu hỏi:

> khi hệ thống chỉ chạy tải nền, tín hiệu năng lượng bình thường có hình dạng ra sao?

S1 sẽ là cơ sở để:
- so sánh với S2;
- kiểm tra false positive của mô hình;
- phân tích độ ổn định của tải nền.

### 3.4. Các bước chạy S1

**Bước 1.** Kiểm tra Tasmota đang publish đúng topic `tele/device1/SENSOR`

Có thể kiểm tra nhanh bằng:`mosquitto_sub -h 192.168.1.146 -t tele/device1/SENSOR`

**Bước 2. ** Làm sạch file dữ liệu .ndjson

Trước mỗi lần chạy thí nghiệm phải xóa nội dung file cũ để tránh trộn dữ liệu các run khác nhau.

Có thể làm theo một trong hai cách.

Cách 1 – xóa file `del data\\raw\\s1_baseline_raw.ndjson`

Cách 2 – tạo lại file rỗng `type nul > data\\raw\\s1_baseline_raw.ndjson`

Nguyên tắc:

> mỗi lần chạy thí nghiệm phải bắt đầu với file dữ liệu sạch.

**Bước 3.** Bật quạt 47W chạy liên tục

**Bước 4.** Mở terminal tại thư mục `scripts`

**Bước 5.** Chạy script:

```bash
python s1_baseline_listener.py
```

**Bước 6.** Để script chạy trong khoảng 30–60 phút

**Bước 7.** Kết thúc run và kiểm tra file raw đã được ghi

### 3.5. File đầu ra của S1

Khuyến nghị lưu:

`data/raw/s1_baseline_raw.ndjson`

### 3.6. Kết quả mong đợi của S1

- phase luôn là `baseline`;
- công suất quanh khoảng 47W;
- không xuất hiện các bậc tăng tải lớn như S2;
- sample xuất hiện gần đều theo nhịp 10 giây.

---

## 4. Kịch bản S2 – Controlled anomaly

### 4.1. Mục tiêu

Thu dữ liệu có bất thường được chèn có chủ đích vào nền.

### 4.2. Cấu hình vật lý

- quạt 47W chạy liên tục như tải nền;
- LED 9W đóng vai trò tải bất thường;
- LED được bật/tắt bởi ổ cắm timer.

### 4.3. Vai trò của timer

Timer chỉ có nhiệm vụ tạo anomaly theo lịch đã định.  
Script S2 **không điều khiển tải**.

### 4.4. Lịch anomaly đã chốt

| anomaly | bật | tắt |
|---|---|---|
| 1 | 00:05 | 00:08 |
| 2 | 00:13 | 00:16 |
| 3 | 00:22 | 00:25 |
| 4 | 00:34 | 00:37 |
| 5 | 00:43 | 00:46 |
| 6 | 00:54 | 00:57 |

### 4.5. Ý nghĩa của lịch này

- mỗi anomaly dài 3 phút;
- các khoảng baseline giữa các anomaly không đều nhau;
- run vẫn đủ ngắn để triển khai thực tế;
- giúp dataset bớt “đều giả tạo”.

### 4.6. Đồng bộ thời gian trước khi chạy S2

Để phase mapping sạch và dễ kiểm tra, cần làm như sau:

**Bước 1.** Đặt thời gian hiện tại của timer về `0:00`

**Bước 2.** Cài đúng các mốc ON/OFF theo bảng đã chốt

**Bước 3.** Chạy script S2 và để script căn đến phút tròn nếu đã tích hợp logic này

**Bước 4.** Lấy `t0` tại phút tròn để gán phase về sau

### 4.7. Các bước chạy S2

**Bước 1.** Xóa dữ liệu từ lần chạy trước: `del data\raw\s2_anomaly_raw.ndjson`

**Bước 2.** Khởi động MQTT broker (cửa sổ terminal riêng) `mosquitto -v`
Đảm bảo broker đang chạy trước khi bắt đầu thu dữ liệu.

**Bước 3.** Bật quạt 47W chạy liên tục trong toàn bộ thí nghiệm.
Quạt đóng vai trò baseline load của hệ thống.

**Bước 4.** Cấu hình timer và LED 9W
Cắm timer + LED 9W vào ổ cắm Tasmota. 

 Đặt timer về `0:00`, Kiểm tra lại lịch bật/tắt anomaly:

| Program | Time  | Action |
| ------- | ----- | ------ |
| 1       | 00:05 | ON     |
| 1       | 00:08 | OFF    |
| 2       | 00:13 | ON     |
| 2       | 00:16 | OFF    |
| 3       | 00:22 | ON     |
| 3       | 00:25 | OFF    |
| 4       | 00:34 | ON     |
| 4       | 00:37 | OFF    |
| 5       | 00:43 | ON     |
| 5       | 00:46 | OFF    |
| 6       | 00:54 | ON     |
| 6       | 00:57 | OFF    |
----------------------------

**Bước 5 — Bật timer chạy

Timer bắt đầu đếm:
00:00 → 00:01 → 00:02 ...
Timer bắt đầu điều khiển việc bật/tắt LED theo lịch anomaly.

**Bước 6.** Mở terminal tại thư mục `scripts`

**Bước 7.** Chạy:

```bash
python s2_anomaly_listener.py
```
Script sẽ:
1. kết nối MQTT broker
2. căn chỉnh thời điểm bắt đầu tới phút tròn kế tiếp
3. bắt đầu thu dữ liệu

**Bước 8.** Theo dõi console của script

Script sẽ hiển thị các thông tin như:
Start time : 10:04:00
anomaly_1: 10:09:00 -> 10:12:00

Khi anomaly xảy ra, console sẽ hiển thị: 

[PHASE] anomaly_1

Đồng thời LED 9W sẽ bật.

Việc này giúp kiểm tra anomaly timeline hoạt động đúng.

**Bước 9.** Kết thúc run 

Script sẽ tự động:
* dừng listener MQTT
* in tổng số sample thu được
* gửi lệnh MQTT để tắt relay Tasmota

Thời gian chạy khoảng: ~58 phút

Bước 10. Kiểm tra dữ liệu

Kiểm tra file: data/raw/s2_anomaly_raw.ndjson
Các bước kiểm tra:

1. kiểm tra số dòng dữ liệu (~340–360 mẫu)

2. kiểm tra các phase baseline, anomaly_1 … anomaly_6

3. xác nhận anomaly trùng với lịch timer

### 4.8. File đầu ra của S2

Khuyến nghị lưu:

`data/raw/s2_anomaly_raw.ndjson`

### 4.9. Kết quả mong đợi của S2

- có phase baseline xen với anomaly_1 ... anomaly_6;
- baseline công suất quanh mức 47W;
- anomaly tạo mức công suất cao hơn baseline;
- mỗi anomaly có khoảng 18 sample nếu TelePeriod ổn định.

---

## 5. Những điểm phải kiểm tra ngay sau khi chạy

Sau khi kết thúc một run, cần kiểm tra nhanh:

### 5.1. File có được tạo không
- file raw có tồn tại không;
- có dữ liệu ghi vào hay không.

### 5.2. Timestamp có tăng đều không
- khoảng cách các sample có gần 10 giây không.

### 5.3. S1 có ổn định không
- power không được dao động quá bất thường.

### 5.4. S2 có nhìn thấy anomaly không
- power phải tăng tại các khoảng timer bật LED.

### 5.5. Phase có hợp lý không
- timeline thực có khớp với label được gán hay không.

---

## 6. Ghi log thực nghiệm

Mỗi lần chạy nên ghi vào bảng log tối thiểu các nội dung:

- mã run;
- scenario;
- ngày giờ chạy;
- thời lượng;
- tình trạng thiết bị;
- nhận xét sơ bộ.

Ví dụ:

| Run ID | Scenario | Ngày | Thời lượng | Ghi chú |
|---|---|---|---|---|
| S1-01 | S1 | ... | 60 phút | baseline ổn |
| S2-01 | S2 | ... | 60 phút | anomaly quan sát rõ |

---

## 7. Kết luận

Tài liệu này dùng để **thực thi trực tiếp** các run S1 và S2.  
Mỗi lần chuẩn bị chạy thí nghiệm, chỉ cần mở lại file này và làm đúng từng bước, không được tự ý đổi kịch bản nếu chưa cập nhật lại master protocol.
