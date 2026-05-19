# Dataset Summary

## 1. Shape
- Số samples: 692
- Số cột: 15

## 2. Danh sách cột

### 2.1. Metadata
- scenario
- window_id
- window_start
- window_end
- phase

### 2.2. Power features
- power_mean
- power_std
- power_min
- power_max
- power_range

### 2.3. Current features
- current_mean
- current_std

### 2.4. Voltage features
- voltage_mean
- voltage_std

### 2.5. Target
- label

**Mô tả:**  
Dataset gồm các đặc trưng thống kê (mean, std, min, max) của tín hiệu điện (power, current, voltage)


## 3. Phân bố nhãn

| Label | Ý nghĩa  | Số lượng | Tỷ lệ   |
|-------|----------|----------|---------|
| 0     | Normal   | 561      | 81.07%  |
| 1     | Anomaly  | 131      | 18.93%  |

Nhận xét: Có thể nhận thấy rằng dataset tồn tại sự mất cân bằng lớp (class imbalance), trong đó lớp Normal chiếm tỷ lệ lớn (81.07%), trong khi lớp Anomaly chỉ chiếm 18.93%

Sự mất cân bằng này có thể ảnh hưởng đến quá trình huấn luyện mô hình, khiến mô hình có xu hướng thiên lệch về lớp đa số. Do đó, việc đánh giá mô hình cần sử dụng các thước đo phù hợp bao gồm F1-score, Recall và ROC-AUC, thay vì chỉ sử dụng Accuracy

Ngoài ra, các kỹ thuật như gán trọng số lớp (class weighting), oversampling (ví dụ: SMOTE) hoặc undersampling có thể được áp dụng nhằm giảm thiểu ảnh hưởng của mất cân bằng dữ liệu.

## 4. Feature sử dụng cho mô hình 

Trong dataset, các feature được sử dụng làm đầu vào cho mô hình bao gồm:

- power_mean, power_std, power_min, power_max, power_range
- current_mean, current_std
- voltage_mean, voltage_std

Đây là toàn bộ các thuộc tính thuộc không gian đặc trưng (feature space), không bao gồm metadata và biến mục tiêu (label)

Lý do lựa chọn:

Mỗi đặc trưng phản ánh một khía cạnh thống kê khác nhau của tín hiệu:

- Mean (trung bình): biểu diễn mức hoạt động trung bình
- Standard deviation (độ lệch chuẩn): phản ánh mức độ biến động
- Min/Max: thể hiện các giá trị cực trị
- Range: đo biên độ dao động

Trong nhiều hệ thống thực tế, các hành vi bất thường thường gắn liền với sự gia tăng biến động, sự xuất hiện của các giá trị cực trị, cũng như sự thay đổi trong phân bố của tín hiệu

Do đó, các đặc trưng này cung cấp một biểu diễn rút gọn nhưng giàu thông tin (compact representation) của dữ liệu, phù hợp cho các mô hình học máy như:

- Logistic Regression
- Random Forest
- Gradient Boosting

Điều này cho thấy các đặc trưng được xây dựng có khả năng hỗ trợ hiệu quả quá trình học của mô hình và cải thiện khả năng phân biệt giữa hai lớp trong bài toán

## 5. Vai trò của Metadata 

Các cột metadata trong dataset bao gồm:

scenario, window_id, window_start, window_end, phase

Phân loại:
- Identifiers: scenario, window_id
- Temporal markers: window_start, window_end
- Contextual information: phase

Các thuộc tính metadata không được sử dụng làm đầu vào cho mô hình, do:

- Không thuộc không gian đặc trưng (feature space)
- Không chứa thông tin dự báo trực tiếp (predictive signal)
- Có thể gây nhiễu hoặc bias nếu đưa vào mô hình 

Tuy không dùng cho mô hình, metadata vẫn có vai trò quan trọng:

- Xác định vị trí của dữ liệu trong chuỗi thời gian
- Phục vụ phân tích theo thời gian (temporal analysis)
- Hỗ trợ trực quan hóa dữ liệu
- Phục vụ kiểm tra và debug pipeline

Do đó Metadata được giữ lại cho mục đích phân tích, nhưng không tham gia vào quá trình huấn luyện mô hình.

## 6. Logic hình thành Dataset 

Dataset này không phải là dữ liệu thô theo từng thời điểm, mà được xây dựng từ dữ liệu chuỗi thời gian thông qua phương pháp sliding window, nhằm chuyển đổi bài toán sang dạng supervised learning trên dữ liệu bảng (tabular data)

Cách hình thành:

- Dữ liệu gốc là chuỗi thời gian của các tín hiệu: power, current, voltage

- Dữ liệu được chia thành các khoảng thời gian liên tiếp (windows), mỗi khoảng được xác định bởi:  window_start, window_end

- Trên mỗi window, các đặc trưng thống kê được tính toán: mean (giá trị trung bình), std (độ lệch chuẩn), min, max (giá trị cực trị), range (độ chênh lệch)

Như vậy, mỗi khoảng thời gian được biểu diễn bởi một vector đặc trưng thay vì toàn bộ chuỗi dữ liệu ban đầu

Sau khi xử lý, mỗi window tương ứng với một sample trong dataset

Gán nhãn:
label = 0: khoảng thời gian bình thường
label = 1: khoảng thời gian có bất thường

Bản chất của dataset: Mỗi dòng dữ liệu không đại diện cho một thời điểm, mà đại diện cho một khoảng thời gian đã được tổng hợp thông tin

Ý nghĩa:

Việc sử dụng sliding window và các đặc trưng thống kê giúp:

- Giảm chiều dữ liệu (dimensionality reduction)
- Giảm nhiễu của dữ liệu gốc
- Nắm bắt hành vi cục bộ của tín hiệu theo thời gian (local temporal patterns)

=> Do đó, bài toán được chuyển thành bài toán phân loại nhị phân trên các đoạn thời gian (window-based classification), trong đó mỗi window được phân loại là normal hoặc anomaly

## 7. Kết luận

Dataset đã được chuyển đổi từ dữ liệu chuỗi thời gian sang dạng đặc trưng, phù hợp cho các bài toán học máy.

Các điểm chính bao gồm:

- Các đặc trưng thống kê phản ánh hiệu quả hành vi của tín hiệu trong từng window
- Metadata không được sử dụng trong mô hình nhưng có vai trò hỗ trợ phân tích
- Dataset được xây dựng theo phương pháp sliding window
- Tồn tại sự mất cân bằng lớp ở mức vừa phải

Với cấu trúc hiện tại, dataset phù hợp để sử dụng cho các bước tiếp theo như:

- Phân tích khám phá dữ liệu (EDA)
- Xây dựng và huấn luyện mô hình
- Đánh giá hiệu năng trong bài toán phát hiện bất thường

Nhìn chung, dataset cung cấp một nền tảng phù hợp và đáng tin cậy cho việc xây dựng các mô hình phát hiện bất thường trong hệ thống điện