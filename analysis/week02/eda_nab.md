# 1. Exploratory Data Analysis (EDA) – NAB Dataset
## 1.1 Dataset Overview

- Tên file dữ liệu: ambient_temperature_system_failure

- Số dòng: 7267

- Số cột: 2

- Tần suất thời gian (sampling rate)≈ 1 giờ 

- Missing value : Không có 

timestamp: 0

value: 0

- Thống kê cơ bản

Mean: 71.24

Std: 4.25

Min: 57.46

Max: 86.22

### Nhận xét:

Tập dữ liệu ambient_temperature_system_failure gồm 7267 dòng dữ liệu với hai cột là timestamp và value, phản ánh nhiệt độ môi trường được ghi nhận theo thời gian. Kết quả cho thấy dữ liệu không có giá trị bị thiếu ở cả hai cột, cho thấy quá trình thu thập dữ liệu diễn ra liên tục và ổn định

Khoảng thời gian quan sát kéo dài gần một năm, từ tháng 7 năm 2013 đến tháng 5 năm 2014, giúp phản ánh được hành vi nhiệt độ trong thời gian dài. Phân tích tần suất cho thấy dữ liệu chủ yếu được ghi nhận theo chu kỳ 1 giờ, chiếm 7256 trên 7266 khoảng thời gian, chứng tỏ đây là chuỗi thời gian gần như đều

Chỉ có một số rất ít khoảng thời gian bị gián đoạn dài hơn, có thể do hệ thống tạm ngừng ghi nhận dữ liệu. Tập dữ liệu có chất lượng tốt và phù hợp cho việc phân tích chuỗi thời gian và phát hiện bất thường

## 1.2 Time Series Characteristics

- Chu kỳ (periodicity): Có chu kỳ lặp lại theo ngày (~24 giờ)

- Xu hướng (trend): Tăng nhẹ giai đoạn giữa năm 2013, sau đó giảm dần từ đầu năm 2014

- Biến động (volatility): khoảng 5–7 đơn vị

- Có tính mùa vụ không: Có tính mùa vụ rõ rệt theo chu kỳ ngày–đêm và xu hướng thay đổi theo mùa trong năm

### Nhận xét:

- Quan sát biểu đồ chuỗi thời gian toàn bộ cho thấy nhiệt độ thay đổi liên tục và lặp lại theo mẫu hình khá giống nhau giữa các ngày. Điều này cho thấy tồn tại thành phần mùa vụ theo chu kỳ 24 giờ (daily seasonality)

- Biểu đồ ACF (đến 48 độ trễ) cho thấy hệ số tự tương quan ở các lag đầu rất cao và giảm chậm theo thời gian. Đặc biệt, có một đỉnh rõ ràng tại lag ≈ 24. Điều này xác nhận rằng giá trị nhiệt độ tại một thời điểm có mối liên hệ mạnh với giá trị cách đó 24 giờ. Như vậy, chuỗi có thành phần mùa vụ theo ngày và phụ thuộc thời gian mạnh, không phải là chuỗi ngẫu nhiên

- Khi áp dụng rolling mean 24 giờ, xu hướng dài hạn được thể hiện rõ hơn: nhiệt độ tăng nhẹ vào cuối năm 2013 và giảm dần từ đầu năm 2014. Điều này cho thấy ngoài chu kỳ ngày, còn có sự thay đổi theo mùa trong năm

- Do tồn tại cả trend và seasonality, chuỗi không hoàn toàn stationary. Điều này rất quan trọng trong bài toán anomaly detection, vì nếu sử dụng một ngưỡng tĩnh cho toàn bộ chuỗi mà không xử lý thành phần mùa vụ, mô hình có thể nhầm lẫn giữa biến động tự nhiên và bất thường thực sự

## 1.3 Anomaly Distribution

- Số lượng điểm vượt ngưỡng 3σ (EDA-only): 12 điểm

- Tỷ lệ trên toàn bộ dữ liệu: 0.165%

- Phân bố theo thời gian: Tập trung trong một giai đoạn ngắn, không phân bố đều

### Nhận xét:

12 điểm trên được xác định bằng cách áp dụng ngưỡng thống kê 3σ trên toàn bộ chuỗi. Đây chỉ là các outlier thống kê phục vụ bước EDA, nhằm nhận diện nhanh các giá trị cực trị. Các điểm này không phải ground-truth anomaly của bộ dữ liệu NAB

Trong bộ dữ liệu NAB, bất thường được định nghĩa theo anomaly window trong file nhãn. Một khoảng thời gian được xem là bất thường nếu nằm trong window đó, và mô hình được đánh giá dựa trên việc phát hiện trong khoảng này, chứ không chỉ dựa vào việc vượt một ngưỡng giá trị cố định

Quan sát phân bố theo thời gian cho thấy các điểm vượt 3σ không xuất hiện rải rác mà tập trung thành một cụm vào cuối năm 2013. Điều này gợi ý có thể tồn tại một sự kiện bất thường kéo dài. Tuy nhiên, để khẳng định điều này cần đối chiếu với file nhãn chính thức của NAB

Biểu đồ histogram cho thấy phần lớn giá trị nhiệt độ tập trung quanh khoảng 68–75, trong khi các điểm vượt ngưỡng nằm ở vùng đuôi phải của phân phối. Điều này cho thấy các giá trị này khác biệt khá rõ so với mức dao động thông thường

Boxplot cũng thể hiện rõ các điểm nằm ngoài khoảng IQR, chủ yếu ở phía giá trị cao. Tuy nhiên, vì dữ liệu có tính mùa vụ mạnh theo chu kỳ 24 giờ, nên việc vượt ngưỡng toàn cục chưa chắc phản ánh bất thường thực sự, mà có thể chỉ là đỉnh tự nhiên trong chu kỳ

Việc các điểm cực trị xuất hiện theo cụm trong một khoảng thời gian ngắn có thể liên quan đến một sự kiện bất thường kéo dài, nhưng cần xác nhận bằng nhãn gốc của NAB thay vì chỉ dựa vào phương pháp 3σ

## 1.4 Visualization

![alt text](image.png): Ambient Temperature Time Series (Full Range)

![alt text](image-1.png): Trend Visualization Using 24-hour Rolling Mean

![alt text](image-2.png): Autocorrelation Function (up to 48 lags)

![alt text](image-3.png):  Anomaly Distribution (3σ Threshold – EDA Only)

![alt text](image-4.png): Distribution of Temperature

![alt text](image-5.png): Boxplot of Temperature

## 1.5 Preliminary Insight

- Điều gì đáng chú ý:

Chuỗi có tính phụ thuộc thời gian mạnh (ACF cao, giảm chậm)

Có thành phần mùa vụ rõ rệt theo chu kỳ 24 giờ

Có xu hướng thay đổi nhẹ theo mùa trong năm

Tỷ lệ điểm vượt ngưỡng thống kê rất nhỏ so với toàn bộ dữ liệu

Các điểm cực trị tập trung theo cụm, có thể liên quan đến một sự kiện bất thường kéo dài

- Khó khăn khi phát hiện anomaly:

Dễ nhầm giữa đỉnh nhiệt độ tự nhiên do chu kỳ ngày và anomaly thực sự

Ngưỡng tĩnh toàn cục (ví dụ 3σ) không phù hợp nếu chưa xử lý trend và seasonality

Dữ liệu mất cân bằng nghiêm trọng (anomaly rất ít), gây khó khăn khi đánh giá mô hình