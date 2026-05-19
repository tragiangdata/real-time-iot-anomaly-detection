# DATASET VALIDATION CHECKLIST  
## Checklist kiểm tra dữ liệu trước khi đưa vào ML

Tài liệu này được dùng ngay sau khi thu dữ liệu xong.  
Mục tiêu là phát hiện sớm các lỗi về sampling, timestamp, payload hoặc phase label trước khi sinh viên bắt đầu dùng Pandas và mô hình học máy.

Nếu bỏ qua bước validation này, rất dễ xảy ra tình huống:
- dữ liệu sai mà không phát hiện;
- mô hình học trên dữ liệu lỗi;
- kết quả đánh giá bị méo.

---

## 1. Kiểm tra TelePeriod

TelePeriod đã chốt là:

- **10 giây**

Do đó khoảng cách giữa hai sample liên tiếp phải gần xấp xỉ 10 giây.

### Cần kiểm tra
- timestamp có tăng đều không;
- khoảng cách trung bình có gần 10 giây không;
- có đoạn nào nhảy quá xa không.

### Dấu hiệu bất thường
- xuất hiện khoảng cách 20–30 giây trở lên;
- có nhiều đoạn mất mẫu liên tiếp.

### Ý nghĩa
Nếu TelePeriod không ổn định, mọi phân tích cửa sổ trượt về sau sẽ bị ảnh hưởng.

---

## 2. Kiểm tra số lượng sample tổng thể

Cần ước lượng số sample kỳ vọng trước, rồi so với thực tế.

### Quy đổi cơ bản
- 1 phút ≈ 6 sample
- 10 phút ≈ 60 sample
- 60 phút ≈ 360 sample

### Với S1
Nếu thu 60 phút thì kỳ vọng gần:
- khoảng 360 sample

### Với S2
Nếu thu gần 60 phút thì cũng kỳ vọng gần:
- khoảng 360 sample

### Dấu hiệu bất thường
- số sample quá thấp so với kỳ vọng;
- file có rất ít dòng dù run kéo dài lâu.

---

## 3. Kiểm tra cấu trúc payload

Phải xác nhận payload có đủ phần năng lượng.

### Tối thiểu cần có
- Voltage
- Current
- Power

### Dấu hiệu bất thường
- payload rỗng;
- thiếu trường `ENERGY`;
- thiếu `Power` hoặc `Current`.

Nếu thiếu các trường này, raw data không còn phù hợp để phân tích anomaly theo năng lượng.

---

## 4. Kiểm tra baseline stability của S1

S1 phải đại diện cho trạng thái nền ổn định.

### Cần quan sát
- công suất có xoay quanh mức 47W không;
- có nhiều điểm tụt về 0 bất thường không;
- có spike lớn vô lý không.

### Dấu hiệu dữ liệu không đạt
- power nhảy loạn không có lý do;
- thiết bị bị reset;
- quạt tắt giữa chừng;
- có khoảng dài không thu được sample.

---

## 5. Kiểm tra anomaly visibility của S2

S2 phải cho thấy được tác động của LED 9W.

### Cần quan sát
- tại các khoảng anomaly, power có tăng lên rõ hay không;
- hình tín hiệu có xuất hiện các bậc tăng tải hay không.

### Dấu hiệu dữ liệu không đạt
- không thấy sự khác biệt giữa baseline và anomaly;
- lịch timer không khớp với dữ liệu;
- LED không bật thực sự;
- cách cắm thiết bị chưa đúng nên Tasmota không đo được tổng tải mong muốn.

---

## 6. Kiểm tra phase labeling

### Với S1
Mọi sample đều phải là:
- `baseline`

### Với S2
Cần kiểm tra:
- có đủ `anomaly_1` đến `anomaly_6` không;
- thời lượng mỗi anomaly có gần 3 phút không;
- baseline giữa các anomaly có hợp lý không.

### Dấu hiệu dữ liệu không đạt
- phase bị lệch so với timeline thực;
- anomaly bị gán thiếu hoặc thừa;
- toàn bộ file chỉ có baseline dù timer đã cài.

---

## 7. Kiểm tra duplicate và timestamp lỗi

### Duplicate
Cần xem có nhiều record trùng nhau bất thường không.

### Timestamp lỗi
Cần xem timestamp có:
- lùi thời gian;
- trùng quá nhiều;
- tăng nhảy bất thường.

Nếu timestamp sai thì việc sort dữ liệu và tạo window sẽ bị méo.

---

## 8. Kiểm tra trực quan bằng biểu đồ

Trước khi đưa vào ML, tối thiểu nên vẽ:
- Power theo thời gian

Nếu dataset đúng, thì:
- S1 phải cho đường tín hiệu nền tương đối ổn;
- S2 phải cho các khối anomaly nhìn thấy được.

Đây là bước rất quan trọng vì nhiều lỗi có thể nhìn ra ngay bằng mắt mà không cần đợi mô hình báo lỗi.

---

## 9. Kết luận đánh giá dataset

Một run dữ liệu được xem là **đạt chuẩn tối thiểu** nếu thỏa các điều kiện:

- TelePeriod gần 10 giây;
- số sample không thiếu quá nhiều;
- payload có đủ trường năng lượng;
- S1 có baseline ổn định;
- S2 nhìn thấy anomaly;
- phase gán đúng.

Nếu một trong các điều kiện trên không đạt, cần:
- ghi chú rõ lỗi vào experiment log;
- xem xét chạy lại;
- không đưa vội vào pipeline ML.

---

## 10. Nguyên tắc sử dụng checklist

Checklist này phải được dùng:
- ngay sau mỗi lần chạy;
- trước khi notebook ML được viết;
- trước khi dùng dữ liệu cho báo cáo hoặc bài báo.

Tóm lại: **không có validation thì không được xem dữ liệu là đã sẵn sàng cho ML**.
