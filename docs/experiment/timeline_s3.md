# TIMELINE S3
## Timeline anomaly của kịch bản S3 – Fan Mode Anomaly

Tài liệu này tách riêng timeline của S3 để dễ tham chiếu khi:

- viết script gán phase cho S3;
- kiểm tra dữ liệu thực sau khi chạy;
- giải thích dataset cho sinh viên;
- trình bày trong khóa luận hoặc bài báo.

---

## 1. Mục tiêu của timeline S3

Timeline của S3 được thiết kế để tạo ra bất thường theo kiểu **thay đổi cường độ tải**, khác với S2 là bất thường kiểu **bật/tắt tải phụ**.

Cụ thể, S3 nhằm tạo ra:

- một baseline ổn định ở `Level 2`;
- một trạng thái tải thấp hơn baseline (`fan_L1`);
- một trạng thái tải cao hơn baseline (`fan_L3`);
- một trạng thái tải cao kết hợp dao động (`fan_L3_swing`);
- một đoạn chuyển trạng thái thực tế bắt buộc (`transition_reset`).

---

## 2. Vì sao S3 cần timeline riêng

S3 không dùng timer vật lý như S2.  
Toàn bộ anomaly của S3 được tạo bằng **thao tác thủ công trên quạt**.

Do đó timeline của S3 rất quan trọng vì nó là căn cứ để:

- script gán phase theo thời gian trôi;
- người chạy biết đúng lúc cần bấm nút nào;
- người phân tích sau này hiểu tại sao phase lại đổi như vậy.

---

## 3. Timeline chính thức của S3

| phase | bắt đầu | kết thúc | thời lượng | thao tác thực tế |
|---|---|---|---|---|
| baseline_L2 | 00:00 | 05:00 | 5 phút 00 giây | Quạt Level 2 |
| fan_L1 | 05:00 | 05:50 | 50 giây | Giảm xuống Level 1 |
| baseline_L2 | 05:50 | 09:00 | 3 phút 10 giây | Trở lại Level 2 |
| fan_L3 | 09:00 | 09:40 | 40 giây | Tăng lên Level 3 |
| baseline_L2 | 09:40 | 13:00 | 3 phút 20 giây | Trở lại Level 2 |
| fan_L3_swing | 13:00 | 14:10 | 1 phút 10 giây | Level 3 + Swing |
| transition_reset | 14:10 | 14:20 | 10 giây | OFF → bật lại Level 2 |
| baseline_L2 | 14:20 | 18:00 | 3 phút 40 giây | Level 2 |
| fan_L1 | 18:00 | 18:45 | 45 giây | Level 1 |
| baseline_L2 | 18:45 | 23:00 | 4 phút 15 giây | Level 2 |
| fan_L3 | 23:00 | 23:35 | 35 giây | Level 3 |
| baseline_L2 | 23:35 | 30:00 | 6 phút 25 giây | Level 2 |

---

## 4. Dạng timeline liên tục

Có thể mô tả timeline S3 theo dạng liên tục như sau:

- 00:00–05:00: `baseline_L2`
- 05:00–05:50: `fan_L1`
- 05:50–09:00: `baseline_L2`
- 09:00–09:40: `fan_L3`
- 09:40–13:00: `baseline_L2`
- 13:00–14:10: `fan_L3_swing`
- 14:10–14:20: `transition_reset`
- 14:20–18:00: `baseline_L2`
- 18:00–18:45: `fan_L1`
- 18:45–23:00: `baseline_L2`
- 23:00–23:35: `fan_L3`
- 23:35–30:00: `baseline_L2`

---

## 5. Vì sao phải có `transition_reset`

Trong quá trình thảo luận và chạy thực nghiệm, đã xác định rõ rằng:

> muốn tắt Swing thì quạt phải đi qua trạng thái OFF rồi mới bật lại.

Vì vậy, nếu timeline bỏ qua đoạn này, dữ liệu thu được sẽ lệch so với thao tác vật lý thực tế.

Do đó `transition_reset` được giữ như một phase kỹ thuật để:

- phản ánh đúng hành vi thiết bị;
- tránh gán sai baseline sau đoạn Swing;
- giúp việc phân tích dataset trung thực hơn.

---

## 6. Quy đổi sample theo TelePeriod = 10 giây

Vì TelePeriod của dự án đã chốt là **10 giây**, nên có thể ước lượng gần đúng như sau:

- 1 phút ≈ 6 sample
- 50 giây ≈ 5 sample
- 40 giây ≈ 4 sample
- 35 giây ≈ 3–4 sample
- 45 giây ≈ 4–5 sample
- 1 phút 10 giây ≈ 7 sample
- 10 giây ≈ 1 sample

Ước lượng số sample theo phase:

| phase | thời lượng | sample kỳ vọng |
|---|---|---|
| baseline_L2 đầu run | 5 phút | ~30 |
| fan_L1 lần 1 | 50 giây | ~5 |
| fan_L3 lần 1 | 40 giây | ~4 |
| fan_L3_swing | 70 giây | ~7 |
| transition_reset | 10 giây | ~1 |
| fan_L1 lần 2 | 45 giây | ~4–5 |
| fan_L3 lần 2 | 35 giây | ~3–4 |

Tổng thể một run 30 phút sẽ cho khoảng:

- **180 sample**

nếu TelePeriod ổn định.

---

## 7. Ý nghĩa của timeline này với phase labeling

Timeline này là căn cứ chính thức để script `s3_mode_anomaly_listener.py` gán phase.

Nếu dữ liệu thực không khớp với timeline này thì phải kiểm tra lại:

- thao tác thủ công trên quạt;
- thời điểm bắt đầu `t0`;
- logic gán phase trong script;
- đặc điểm thực tế của quạt ở đoạn Swing và reset.

---

## 8. Ý nghĩa với trực quan hóa tín hiệu

Nếu dữ liệu thực đúng, thì khi vẽ Power theo thời gian:

- nền sẽ xoay quanh baseline Level 2;
- `fan_L1` tạo vùng công suất thấp hơn baseline;
- `fan_L3` tạo vùng công suất cao hơn baseline nhưng khá gần baseline;
- `fan_L3_swing` tạo vùng công suất cao và rõ nhất;
- `transition_reset` tạo một điểm chuyển ngắn.

Điều này làm cho S3 trở thành dataset rất tốt để minh họa:

- subtle anomaly;
- level shift;
- state transition;
- độ khó khác nhau giữa các loại anomaly.

---

## 9. Kết luận

Timeline S3 là thành phần rất quan trọng của project.  
Nó vừa là cơ sở để chạy thí nghiệm, vừa là cơ sở để gán nhãn, vừa là căn cứ để giải thích dataset trong khóa luận và bài báo.
