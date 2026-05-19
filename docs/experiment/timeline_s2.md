# TIMELINE S2  
## Timeline anomaly của kịch bản S2

Tài liệu này tách riêng timeline của S2 để dễ tham chiếu khi:
- viết script gán phase;
- kiểm tra dữ liệu thực;
- giải thích dataset cho sinh viên;
- trình bày trong khóa luận hoặc bài báo.

---

## 1. Mục tiêu của timeline

Timeline của S2 được thiết kế để:
- tạo ra 6 anomaly;
- mỗi anomaly kéo dài 3 phút;
- khoảng cách giữa các anomaly không đều nhau;
- đủ đơn giản để cài trên timer;
- đủ tự nhiên để tránh nhịp lặp quá máy móc.

---

## 2. Lịch anomaly chính thức

| anomaly | bắt đầu | kết thúc | thời lượng |
|---|---|---|---|
| anomaly_1 | 00:05 | 00:08 | 3 phút |
| anomaly_2 | 00:13 | 00:16 | 3 phút |
| anomaly_3 | 00:22 | 00:25 | 3 phút |
| anomaly_4 | 00:34 | 00:37 | 3 phút |
| anomaly_5 | 00:43 | 00:46 | 3 phút |
| anomaly_6 | 00:54 | 00:57 | 3 phút |

---

## 3. Dạng timeline liên tục

Có thể mô tả timeline như sau:

- 00:00–00:05: baseline
- 00:05–00:08: anomaly_1
- 00:08–00:13: baseline
- 00:13–00:16: anomaly_2
- 00:16–00:22: baseline
- 00:22–00:25: anomaly_3
- 00:25–00:34: baseline
- 00:34–00:37: anomaly_4
- 00:37–00:43: baseline
- 00:43–00:46: anomaly_5
- 00:46–00:54: baseline
- 00:54–00:57: anomaly_6

---

## 4. Quy đổi sample theo TelePeriod = 10 giây

Vì TelePeriod đã chốt là 10 giây, nên có thể ước lượng:

- 1 phút ≈ 6 sample
- 3 phút ≈ 18 sample

Do đó:
- mỗi anomaly có khoảng 18 sample;
- 6 anomaly có khoảng 108 sample anomaly.

---

## 5. Ý nghĩa của timeline này với phase labeling

Timeline này là căn cứ chính thức để script `s2_anomaly_listener.py` gán phase.

Nếu phase trong dữ liệu không khớp với timeline này thì phải xem lại:
- việc đồng bộ timer;
- việc lấy `t0`;
- logic gán phase.

---

## 6. Ý nghĩa với trực quan hóa tín hiệu

Nếu dữ liệu thực đúng, thì khi vẽ Power theo thời gian:
- nền sẽ quanh mức baseline;
- tại các mốc anomaly sẽ xuất hiện các bậc tăng tải;
- toàn bộ tín hiệu sẽ có cấu trúc baseline – anomaly – baseline khá rõ ràng.

---

## 7. Kết luận

Timeline này là một thành phần rất quan trọng của S2.  
Nó vừa là cơ sở để cài timer, vừa là cơ sở để gán nhãn dữ liệu, vừa là cơ sở để giải thích dataset trong khóa luận và bài báo.
