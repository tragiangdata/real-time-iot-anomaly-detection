# EXPERIMENT MASTER PROTOCOL  
## Dự án phát hiện bất thường trong dữ liệu IoT thời gian thực

Tài liệu này là **bản chuẩn gốc** dùng để thống nhất toàn bộ hoạt động thực nghiệm của dự án.  
Mọi phiên thảo luận, mọi lần chạy thử, mọi script thu dữ liệu và mọi notebook xử lý dữ liệu về sau **đều phải bám theo tài liệu này**.

Nếu có mâu thuẫn giữa các ghi chú rời rạc trong các phiên làm việc với nội dung của tài liệu này, thì **tài liệu này được xem là phiên bản đúng để thực hiện**.

---

## 1. Mục tiêu của phần thực nghiệm

Phần thực nghiệm của dự án được thiết kế để xây dựng **dataset IoT thực tế** từ ổ cắm thông minh Tasmota, phục vụ cho các bước:

- thu dữ liệu năng lượng theo thời gian thực;
- xây dựng dữ liệu nền (baseline);
- chủ động tạo bất thường có kiểm soát;
- kiểm tra chất lượng dữ liệu trước khi đưa vào pipeline học máy;
- phục vụ phân tích cho khóa luận và bài báo.

Trọng tâm của giai đoạn hiện tại **không phải** là để sinh viên tự dựng hạ tầng IoT từ đầu, mà là:

1. thầy thiết kế được **hạ tầng thực nghiệm ổn định**;
2. từ hạ tầng đó sinh viên sẽ thực hiện phần **khoa học dữ liệu** như:
   - parsing dữ liệu;
   - tạo cửa sổ trượt;
   - trích chọn đặc trưng;
   - huấn luyện mô hình phát hiện bất thường;
   - đánh giá kết quả.

---

## 2. Kiến trúc tổng thể của hệ thống

Hệ thống thực nghiệm hiện tại gồm các thành phần sau:

| Thành phần | Vai trò |
|---|---|
| Ổ cắm thông minh Athom Smart Plug ESP32-C3 chạy Tasmota | đo điện áp, dòng điện, công suất |
| Quạt điện khoảng 47W | tải nền (baseline load) |
| Đèn LED 9W | tải phụ dùng để gây bất thường |
| Ổ cắm timer | bật/tắt đèn LED theo lịch định trước |
| Mosquitto MQTT Broker | nhận dữ liệu từ Tasmota |
| Script Python listener | lắng nghe MQTT và ghi dữ liệu ra file NDJSON |
| Máy tính cục bộ | nơi chạy broker, script, notebook xử lý |

Luồng dữ liệu được thống nhất như sau:

**Tasmota → MQTT Broker → Python listener → NDJSON dataset → Pandas / ML pipeline**

Điểm cần chốt rất rõ:

- Tasmota trong giai đoạn này được dùng **chủ yếu để đo và publish dữ liệu**, không bắt buộc phải dùng để đóng/cắt tải.
- Tải bất thường trong S2 được sinh ra bởi **timer + LED 9W**, chứ không phải bởi lệnh ON/OFF do script gửi qua MQTT.
- Toàn bộ dataset thô được ghi ở định dạng **NDJSON** để dễ append và dễ tái sử dụng.

---

## 3. Cấu hình MQTT và Tasmota

### 3.1. MQTT Broker

Cấu hình broker hiện tại:

- **IP**: `192.168.1.146`
- **Port**: `1883`

### 3.2. Topic được sử dụng

Topic chuẩn để lắng nghe dữ liệu:

`tele/device1/SENSOR`

Đây là topic đã được thống nhất sau khi rà lại script S1 cũ.  
Lưu ý: trong giai đoạn hiện tại, script listener phải đọc đúng topic này để lấy dữ liệu năng lượng.

### 3.3. TelePeriod

TelePeriod đã được chốt cho **toàn bộ dự án** là:

`10 giây`

Lý do giữ TelePeriod = 10 giây:

- Tasmota trong thực tế đang không cho chỉnh ổn định xuống thấp hơn;
- 10 giây vẫn đủ để quan sát biến thiên công suất trong thực nghiệm hiện tại;
- phù hợp để xây dựng cửa sổ trượt và trích đặc trưng trong các bước ML tiếp theo.

Từ cấu hình này, có thể quy đổi gần đúng:

- **1 phút ≈ 6 sample**
- **3 phút ≈ 18 sample**
- **60 phút ≈ 360 sample**

---

## 4. Cấu hình phần cứng thực nghiệm

### 4.1. Tải nền

Tải nền được sử dụng thống nhất ở giai đoạn hiện tại là:

- **quạt điện khoảng 47W**

Quạt được xem là tải **vận hành bình thường** của hệ thống.

### 4.2. Tải gây bất thường

Tải gây bất thường được sử dụng là:

- **đèn LED 9W**

Đèn LED không chạy tự do, mà được đóng/cắt bởi:

- **ổ cắm timer**

### 4.3. Vai trò của timer trong S2

Ổ cắm timer **không phải thiết bị đo**, cũng **không phải logger**.  
Vai trò duy nhất của timer trong S2 là:

> **tạo ra các sự kiện ON/OFF có lịch cố định để sinh anomaly có kiểm soát.**

Nói cách khác, timer là **bộ phát sinh bất thường (anomaly generator)**.

---

## 5. Hai kịch bản thực nghiệm chính thức

Toàn bộ phần thu dữ liệu hiện tại được thống nhất theo **2 kịch bản**: S1 và S2.

---

## 5.1. Kịch bản S1 – Baseline Continuous Load

### 5.1.1. Mục tiêu

S1 dùng để thu **dữ liệu nền ổn định** khi hệ thống hoạt động bình thường, không có tác nhân bất thường.

### 5.1.2. Cấu hình

- Quạt 47W chạy liên tục.
- Không dùng timer.
- Không có LED 9W tạo bất thường.
- Script chỉ có nhiệm vụ lắng nghe MQTT và ghi dữ liệu.

### 5.1.3. Triết lý của S1

Ban đầu trong script cũ có logic bật/tắt tải bằng Tasmota.  
Sau khi thảo luận lại, chúng ta đã thống nhất rằng:

- nếu mục tiêu là thu **baseline thực sự**, thì **không cần** dùng Tasmota để ON/OFF tải;
- quạt chỉ cần chạy liên tục để tạo ra chuỗi nền ổn định;
- như vậy S1 sẽ “đẹp” hơn về mặt học thuật và nhất quán hơn với S2.

### 5.1.4. Script chính thức của S1

Script được thống nhất để dùng cho S1 là:

`s1_baseline_listener.py`

Vai trò của script:

- subscribe MQTT ở topic `tele/device1/SENSOR`;
- nhận payload từ Tasmota;
- gắn nhãn phase là `baseline`;
- ghi dữ liệu ra file raw NDJSON của S1.

### 5.1.5. Thời lượng thu dữ liệu S1

Khuyến nghị thực hiện:

- **30 đến 60 phút**

Nếu cần cân đối với S2 thì có thể ưu tiên mức:

- **60 phút**

### 5.1.6. File dữ liệu raw của S1

Dữ liệu thô của S1 phải được lưu riêng để tránh nhầm lẫn với S2, ví dụ:

`data/raw/s1_baseline_raw.ndjson`

---

## 5.2. Kịch bản S2 – Controlled Anomaly Scenario

### 5.2.1. Mục tiêu

S2 dùng để thu dữ liệu có **bất thường có kiểm soát**, trong đó nền vẫn là quạt 47W chạy liên tục, còn bất thường được sinh ra bởi LED 9W bật/tắt theo timer.

### 5.2.2. Cấu hình

- Quạt 47W chạy liên tục trong toàn bộ run.
- LED 9W được bật/tắt bởi timer.
- Script không điều khiển tải.
- Script chỉ theo dõi dữ liệu và gán phase theo timeline đã chốt.

### 5.2.3. Vì sao S2 không dùng lệnh MQTT để bật/tắt tải

Sau khi phân tích kỹ, đã thống nhất:

- nếu dùng script phát lệnh ON/OFF thì script vừa là bộ điều khiển, vừa là listener;
- điều này không sai, nhưng không còn phù hợp với mục tiêu hiện tại;
- với S2, ta cần tách việc **tạo bất thường** ra khỏi việc **ghi dữ liệu**;
- do đó timer vật lý sẽ đảm nhiệm vai trò tạo anomaly, còn script chỉ còn vai trò listener + logger.

### 5.2.4. Quy tắc của anomaly trong S2

Các nguyên tắc đã chốt:

- có **6 anomaly**;
- **mỗi anomaly kéo dài 3 phút**;
- **khoảng cách giữa các anomaly không đều nhau**;
- phase vẫn phải dễ gán nhãn;
- run không được kéo dài quá bất hợp lý.

### 5.2.5. Lịch timer S2 đã chốt

Lịch cuối cùng được thống nhất như sau:

| Lần | Bật | Tắt | Ý nghĩa |
|---|---|---|---|
| anomaly 1 | 00:05 | 00:08 | bất thường 1 |
| anomaly 2 | 00:13 | 00:16 | bất thường 2 |
| anomaly 3 | 00:22 | 00:25 | bất thường 3 |
| anomaly 4 | 00:34 | 00:37 | bất thường 4 |
| anomaly 5 | 00:43 | 00:46 | bất thường 5 |
| anomaly 6 | 00:54 | 00:57 | bất thường 6 |

Đặc điểm của lịch này:

- vẫn đủ dễ nhớ để cài trên timer;
- không lặp đều kiểu 10 phút một lần;
- giúp dataset tự nhiên hơn;
- tránh việc mô hình học “chu kỳ giả” thay vì học đặc trưng bất thường.

### 5.2.6. Thời lượng của một run S2

Với lịch nêu trên, run S2 kéo dài xấp xỉ:

- **khoảng 60 phút**

### 5.2.7. Số sample dự kiến của một run S2

Với TelePeriod = 10 giây:

- 1 phút ≈ 6 sample
- 60 phút ≈ 360 sample
- mỗi anomaly 3 phút ≈ 18 sample
- 6 anomaly ≈ 108 anomaly sample

### 5.2.8. RUNS của S2

Chúng ta đã thảo luận rất kỹ về RUNS và thống nhất rằng:

- nếu để RUNS = 2 thì sẽ gần 2 giờ chạy thực nghiệm;
- trong khi chỉ một run S2 cũng đã cho số lượng sample tương đối lớn;
- đồng thời S2 hiện mới chỉ là **một kiểu anomaly**, nên không cần lặp quá nhiều.

Vì vậy, phương án được ưu tiên ở giai đoạn hiện tại là:

- **S2: RUNS = 1**

### 5.2.9. Script chính thức của S2

Script được thống nhất để dùng cho S2 là:

`s2_anomaly_listener.py`

Vai trò của script:

- subscribe MQTT ở topic `tele/device1/SENSOR`;
- nhận dữ liệu từ Tasmota;
- xác định phase theo timeline đã chốt;
- ghi dữ liệu ra file raw NDJSON riêng của S2.

### 5.2.10. File dữ liệu raw của S2

Dữ liệu thô của S2 phải lưu riêng, ví dụ:

`data/raw/s2_anomaly_raw.ndjson`

---

## 6. Đồng bộ thời gian khi chạy S2

Đây là điểm đã được bàn rất kỹ và phải làm đúng.

### 6.1. Nguyên tắc chung

Vì phase của S2 được gán theo **thời gian trôi kể từ lúc bắt đầu run**, nên cần đồng bộ:

- đồng hồ timer;
- thời điểm bắt đầu script trên PC.

### 6.2. Cách làm đã thống nhất

- đặt thời gian hiện tại của timer về **0:00**;
- cài các mốc ON/OFF đúng theo lịch đã chốt;
- script trên PC nên **chờ đến phút tròn** rồi mới chính thức lấy `t0`.

Điều này giúp:

- timeline anomaly dễ kiểm tra hơn;
- phase mapping sạch hơn;
- dữ liệu dễ đọc và dễ giải thích trong báo cáo.

### 6.3. Kết luận về `t0`

Không nên lấy trực tiếp:

`datetime.now()`

mà nên làm theo hướng:

- căn đến phút tròn;
- sau đó mới lấy `t0`.

---

## 7. Vai trò của hai script mới

### 7.1. `s1_baseline_listener.py`

Script này phục vụ S1 và chỉ có vai trò:

- lắng nghe topic MQTT;
- parse payload;
- ghi dữ liệu baseline.

### 7.2. `s2_anomaly_listener.py`

Script này phục vụ S2 và chỉ có vai trò:

- lắng nghe topic MQTT;
- xác định phase theo mốc thời gian;
- ghi dữ liệu baseline/anomaly.

### 7.3. Điểm giống nhau giữa hai script

Cả hai script phải thống nhất ở các điểm sau:

- cùng broker;
- cùng topic MQTT;
- cùng TelePeriod kỳ vọng = 10 giây;
- cùng logic ghi raw dataset ra NDJSON;
- không điều khiển Tasmota bật/tắt tải.

### 7.4. Điểm khác nhau

- S1: phase luôn là `baseline`;
- S2: phase thay đổi theo lịch anomaly.

---

## 8. Cấu trúc dữ liệu raw

Dữ liệu raw của project phải được tổ chức theo nguyên tắc:

- **S1 và S2 lưu file riêng**
- **không trộn dữ liệu của hai scenario vào cùng một file**
- **không sửa trực tiếp file raw sau khi thu**

Ví dụ cấu trúc khuyến nghị:

```text
data/
  raw/
    s1_baseline_raw.ndjson
    s2_anomaly_raw.ndjson
```

Nếu sau này cần nhiều lần chạy hơn, có thể tách theo run:

```text
data/
  raw/
    s1_run1.ndjson
    s1_run2.ndjson
    s2_run1.ndjson
```

Nhưng ở giai đoạn hiện tại, tối thiểu phải đảm bảo:

- S1 file riêng
- S2 file riêng

---

## 9. Schema chính thức của dataset

Dataset raw được lưu ở định dạng **NDJSON**.

Mỗi record phải giữ nguyên cấu trúc thống nhất.  
Tài liệu chi tiết nằm ở `dataset_schema.md`, nhưng trong master protocol cần nhắc lại các trường lõi:

- `timestamp`
- `scenario`
- `phase`
- `payload`

Trong đó:

- `timestamp`: thời điểm script nhận dữ liệu;
- `scenario`: S1 hoặc S2;
- `phase`: baseline hoặc anomaly_x;
- `payload`: dữ liệu gốc từ Tasmota.

Điểm rất quan trọng:

> **dataset raw là nguồn dữ liệu gốc, không được sửa tay.**

Mọi bước tạo cột `power`, `voltage`, `current`, cửa sổ trượt, feature... phải thực hiện ở notebook hoặc file xử lý riêng.

---

## 10. Quy tắc gán nhãn phase

### 10.1. Với S1

- mọi record đều có `phase = baseline`

### 10.2. Với S2

Phase được xác định theo timeline đã chốt.

Các giá trị phase được phép dùng:

- `baseline`
- `anomaly_1`
- `anomaly_2`
- `anomaly_3`
- `anomaly_4`
- `anomaly_5`
- `anomaly_6`

Lưu ý: trong một giai đoạn trước, chúng ta từng trao đổi khả năng chỉ dùng `anomaly`.  
Tuy nhiên để không mất thứ tự, phương án phù hợp hơn cho raw data là:

- giữ được thông tin `anomaly_1 ... anomaly_6`;

Sau này khi xử lý ML có thể gộp lại thành một nhãn chung:

- anomaly

---

## 11. Dataset validation trước khi đưa vào ML

Đây là bước bắt buộc.

Trước khi sinh viên dùng dữ liệu cho Pandas, sliding window hoặc model, phải kiểm tra tối thiểu:

### 11.1. TelePeriod có ổn định không
- khoảng cách timestamp có gần 10 giây hay không

### 11.2. Có thiếu sample lớn không
- nếu thiếu quá nhiều thì dataset không đạt

### 11.3. Payload có đủ trường không
- Voltage
- Current
- Power

### 11.4. S1 có ổn định không
- baseline phải quanh mức 47W

### 11.5. S2 có thấy anomaly rõ không
- anomaly phải tạo mức công suất cao hơn baseline

### 11.6. Phase label có khớp timeline không
- số sample trong từng anomaly phải gần đúng với thời lượng 3 phút

Chi tiết của checklist này nằm trong:

`dataset_validation_checklist.md`

---

## 12. Vai trò của dataset đối với sinh viên

Đây là điểm sư phạm đã được làm rõ.

Thầy **không làm hộ sinh viên phần khoa học dữ liệu**.  
Phần thầy đang chốt là **hạ tầng thực nghiệm** và **chuẩn dataset**.

Từ dataset này, sinh viên phải tự làm các bước:

- load NDJSON;
- parse payload sang DataFrame;
- trực quan hóa tín hiệu;
- tạo cửa sổ trượt;
- trích đặc trưng;
- chọn mô hình phát hiện bất thường;
- đánh giá precision, recall, F1, false positive, v.v.

Nói gọn:

- **thầy dựng phòng thí nghiệm**
- **sinh viên làm phân tích khoa học dữ liệu**

---

## 13. Cấu trúc repo khuyến nghị

Dựa trên cấu trúc repo hiện tại của project, chỉ cần bổ sung thư mục `docs` là hợp lý.

Cấu trúc khuyến nghị:

```text
.git
data
diagrams
docs
models
notebooks
reports
scripts
.gitignore
README.md
```

Trong đó thư mục `docs` sẽ chứa tối thiểu các file:

- `experiment_master_protocol.md`
- `experiment_protocol_s1_s2.md`
- `dataset_schema.md`
- `dataset_validation_checklist.md`
- `system_architecture.md`
- `timeline_s2.md`

---

## 14. Bộ tài liệu chuẩn của project

Đến thời điểm hiện tại, các tài liệu cần tồn tại để project không bị rối là:

1. **experiment_master_protocol.md**  
   → tài liệu gốc chốt toàn bộ nguyên tắc

2. **experiment_protocol_s1_s2.md**  
   → mô tả thao tác thực hiện riêng cho S1 và S2

3. **dataset_schema.md**  
   → định nghĩa cấu trúc chính thức của dataset

4. **dataset_validation_checklist.md**  
   → checklist kiểm tra dữ liệu trước khi dùng cho ML

5. **system_architecture.md**  
   → mô tả kiến trúc hệ thống IoT – MQTT – listener – dataset

6. **timeline_s2.md**  
   → mô tả timeline anomaly của S2

---

## 15. Cách theo dõi các lần chạy thực nghiệm

Mọi lần chạy S1 hoặc S2 nên được ghi vào một bảng log, tối thiểu gồm:

- Run ID
- Scenario
- Ngày chạy
- Thời lượng
- Thiết bị sử dụng
- Kết quả sơ bộ
- Ghi chú lỗi nếu có

Ví dụ:

| Run | Scenario | Ngày | Thời lượng | Ghi chú |
|---|---|---|---|---|
| 1 | S1 | ... | 60 phút | baseline ổn |
| 2 | S2 | ... | 60 phút | anomaly quan sát được |

Điều này rất quan trọng để tránh tình trạng:
- file có nhưng không nhớ chạy lúc nào;
- có lỗi nhưng không truy lại được.

---

## 16. Kết luận và nguyên tắc bất biến

Từ thời điểm này, phần thực nghiệm của project được chốt theo các nguyên tắc bất biến sau:

1. **TelePeriod = 10 giây cho toàn bộ dự án**
2. **S1 là baseline continuous load**
3. **S2 là controlled anomaly với timer + LED 9W**
4. **Quạt 47W chạy liên tục trong cả S1 và S2**
5. **Script mới chỉ làm listener và logger**
6. **S1 và S2 phải lưu raw dataset riêng**
7. **Dataset raw không được sửa tay**
8. **Mọi notebook ML phải dùng dữ liệu đã qua bước validation**
9. **Các phiên thảo luận sau phải bám theo tài liệu này**

Tài liệu này được xem là **bản chốt chính thức** cho giai đoạn thực nghiệm S1–S2 hiện tại.
