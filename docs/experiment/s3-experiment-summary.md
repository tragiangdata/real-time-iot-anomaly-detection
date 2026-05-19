# S3 RUN SUMMARY AND DECISION
## Tổng hợp phiên thu S3 và quyết định sử dụng dataset

Tài liệu này tổng hợp lại toàn bộ các điểm đã chốt trong phiên làm việc về S3 để làm ngữ cảnh cho các phiên sau.

Mục tiêu của tài liệu là:

- ghi lại các quyết định quan trọng đã được chốt;
- tránh việc sang phiên mới lại hiểu sai dataset S3;
- cung cấp căn cứ để dùng S3 cho EDA, feature engineering và ML.

---

## 1. Bối cảnh của S3

Sau khi đã có:

- S1: baseline continuous load;
- S2: controlled anomaly bằng LED 9W + timer;

project cần một kịch bản thứ ba để bổ sung loại anomaly khó hơn cho ML.

S3 được xây dựng với ý tưởng:

- không tạo anomaly bằng bật/tắt tải phụ;
- tạo anomaly bằng **thay đổi chế độ quạt**;
- từ đó mô hình học được **subtle anomaly** thay vì chỉ học step anomaly rõ ràng như S2.

---

## 2. Mục tiêu khoa học của S3

S3 được chốt để bổ sung cho dataset hiện tại các loại trạng thái sau:

- baseline ổn định (`baseline_L2`);
- trạng thái thấp hơn baseline (`fan_L1`);
- trạng thái cao hơn baseline (`fan_L3`);
- trạng thái cao hơn baseline và có dao động (`fan_L3_swing`).

Ý nghĩa khoa học:

- S2 giúp mô hình học anomaly kiểu **load ON/OFF**;
- S3 giúp mô hình học anomaly kiểu **load intensity change**.

---

## 3. Các vấn đề đã phát sinh trong quá trình thiết kế S3

### 3.1. Sai sót ở lần chạy đầu

Trong lần chạy S3 đầu tiên, tại mốc khoảng **14 phút 10 giây**, thao tác dự kiến là:

- `Level3 + Swing` → `Level2`

nhưng do cơ chế quạt, thao tác thực tế bị lệch thành trạng thái gần với:

- `Level2 + Swing`

Điều này làm baseline sau đoạn đó bị nhiễm và run đầu không còn sạch hoàn toàn.

### 3.2. Root cause đã xác định

Nguyên nhân gốc được xác định không phải do logic nghiên cứu sai, mà do **thiết kế cơ học của quạt**:

> muốn tắt Swing thì phải tắt quạt hoàn toàn rồi bật lại.

### 3.3. Quyết định sau khi phân tích lỗi

Sau khi phân tích, project đã chốt rằng:

- không bỏ dữ liệu run cũ;
- nhưng không dùng nó làm run S3 chính thức;
- phải sửa protocol S3 để phản ánh đúng đặc điểm vật lý của quạt.

---

## 4. Quyết định thiết kế lại protocol S3

Protocol cuối cùng của S3 được chốt với một phase mới:

- `transition_reset`

Phase này ghi nhận đúng đoạn:

- `Level3 + Swing`
- `OFF`
- `Level2`

Điều này giúp:

- protocol bám sát thiết bị thật;
- phase labeling trung thực hơn;
- tránh lặp lại lỗi baseline bị nhiễm như lần chạy đầu.

---

## 5. Kết quả của run S3 mới nhất đã được chấp nhận

Sau khi chạy lại S3 với protocol đã chỉnh, dataset mới nhất được kiểm tra và chấp nhận.

Các kết luận chính từ run này là:

### 5.1. Sampling

- khoảng cách mẫu rất ổn định quanh 10 giây;
- tổng thời lượng gần 30 phút;
- số sample đủ dùng cho EDA và ML.

### 5.2. Phase

Dataset có đủ các phase chính:

- `baseline_L2`
- `fan_L1`
- `fan_L3`
- `fan_L3_swing`
- `transition_reset`

### 5.3. Power theo phase

Kết quả quan sát chính thức của run S3 đã chốt:

- `baseline_L2` quanh khoảng **42W**
- `fan_L1` quanh khoảng **39–40W**
- `fan_L3` quanh khoảng **43–44W**
- `fan_L3_swing` quanh khoảng **48W**

### 5.4. Nhận xét quan trọng

- `fan_L1` tách khỏi baseline khá rõ;
- `fan_L3_swing` tách rất rõ;
- `fan_L3` là anomaly khó nhất vì khá gần baseline;
- điều này làm S3 rất phù hợp cho bài toán anomaly detection tinh tế hơn S2.

---

## 6. Quyết định sử dụng dataset S3

Sau khi phân tích kỹ run S3 mới nhất, quyết định của project là:

> **Chấp nhận S3 hiện tại để đi tiếp pipeline ML, không để chậm tiến độ.**

Nếu còn thời gian về sau, có thể thu thêm một run S3 mới để:

- đối sánh dataset;
- có thêm lựa chọn nếu muốn thay thế;
- dùng làm cross-run validation.

Nhưng ở thời điểm hiện tại:

- S3 mới nhất đã đủ tốt để tiếp tục EDA, feature engineering và model training.

---

## 7. Quy tắc dùng S3 cho các bước tiếp theo

### 7.1. Với EDA

Dùng toàn bộ file để:

- vẽ Power timeline;
- so sánh phân bố power giữa các phase;
- phân tích sự khác biệt giữa baseline và anomaly.

### 7.2. Với ML

Khuyến nghị gộp nhãn như sau:

- normal = `baseline_L2`
- anomaly = `fan_L1`, `fan_L3`, `fan_L3_swing`

Riêng:

- `transition_reset` nên loại khỏi tập train hoặc xử lý riêng.

---

## 8. Liên hệ với checklist tiến độ

Theo checklist 10 tuần của project, tuần 5 phải triển khai:

- Isolation Forest;
- Autoencoder;
- so sánh IF – OCSVM – AE;
- freeze logic và kết quả sơ bộ cho track NSA2026.

Vì vậy việc chấp nhận dataset S3 hiện tại là một quyết định chiến lược để:

- không chậm tiến độ KLTN;
- không chậm tiến độ bài báo NSA2026;
- đưa project sang giai đoạn feature engineering và model training đúng thời điểm.

---

## 9. Kết luận chốt của phiên S3

Phiên làm việc S3 đã hoàn thành ba việc quan trọng:

1. xác định được protocol đúng cho S3;
2. thu được một run S3 đủ tốt để dùng cho ML;
3. chốt chiến lược: **dùng S3 hiện tại để đi tiếp, run mới về sau chỉ là tùy chọn bổ sung**.

Đây là mốc chuyển từ:

- **giai đoạn thu dữ liệu**

sang:

- **giai đoạn feature engineering và machine learning**.
