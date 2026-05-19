# 2. Evaluation Metric Specification
## 2.1 Confusion Matrix

Định nghĩa:
- True Positive (TP): Số điểm bất thường thực sự và được mô hình phát hiện đúng là bất thường

- False Positive (FP): Số điểm bình thường nhưng bị mô hình dự đoán nhầm là bất thường

- True Negative (TN): Số điểm bình thường và được mô hình dự đoán đúng

- False Negative (FN): Số điểm bất thường nhưng mô hình không phát hiện được (dự đoán là bình thường)


- Trong bài toán phát hiện bất thường IoT thời gian thực, anomaly thường không xảy ra tại một điểm duy nhất mà kéo dài trong một khoảng thời gian (anomaly window)

Do đó, lựa chọn event-based evaluation thay vì point-based evaluation

Quy tắc đánh giá được thống nhất như sau:

Mỗi lần hệ thống kích hoạt alarm liên tục được gộp thành 1 alarm 

Nếu mô hình phát hiện ít nhất một alarm trong window tính là 1 TP

Nếu mô hình không phát hiện alarm nào trong window tính là 1 FN

Mỗi alarm xảy ra ngoài mọi anomaly window được tính là 1 FP 

Nhiều alarm trong cùng một window chỉ tính 1 TP

* Alarm nghĩa là một thời điểm mà anomaly score vượt threshold và hệ thống kích hoạt cảnh báo.

- Confusion Matrix trong ngữ cảnh Event-based

Confusion matrix trong anomaly detection được tính trên event level, không phải point level

TP: số anomaly window được phát hiện

FN: số anomaly window bị bỏ sót

FP: số alarm xảy ra ngoài window

TN: không được sử dụng trực tiếp vì số điểm normal rất lớn và không phản ánh chất lượng detection. Vì số lượng normal event không được định nghĩa theo event-level (không có “normal window”), TN không mang nhiều ý nghĩa trong event-based anomaly detection và không được sử dụng trong metric chính.

## 2.2 Precision
- Precision là tỷ lệ các alarm event được dự đoán đúng so với tổng số alarm event được kích hoạ. Chỉ số này phản ánh mức độ đáng tin cậy của các cảnh báo do mô hình đưa ra

- Công thức:
Precision = TP / (TP + FP)

- Ý nghĩa trong phát hiện bất thường: Precision là chỉ số đo lường mức độ chính xác của các cảnh báo bất thường do mô hình đưa ra

Khi Precision có giá trị cao, điều này cho thấy phần lớn các điểm được mô hình dự đoán là bất thường thực sự là bất thường, đồng thời số lượng cảnh báo sai (false alarm) được giảm thiểu. Chỉ số này đặc biệt quan trọng trong các hệ thống mà mỗi cảnh báo đều cần kiểm tra hoặc can thiệp thủ công, vì độ chính xác cao giúp tiết kiệm tài nguyên và nâng cao độ tin cậy của hệ thống

- Khi nào Precision quan trọng: Khi hệ thống cần hạn chế cảnh báo giả, đặc biệt trong các hệ thống IoT giám sát thời gian thực, nơi mỗi cảnh báo bất thường có thể kích hoạt hành động như gửi thông báo, tắt thiết bị hoặc yêu cầu kiểm tra từ xa. Precision cao giúp đảm bảo rằng các cảnh báo được đưa ra thực sự phản ánh các bất thường trong dữ liệu cảm biến, từ đó giảm thiểu các cảnh báo không cần thiết và tránh làm gián đoạn hoạt động bình thường của hệ thống IoT

- Ví dụ:
Trong hệ thống IoT thời gian thực, Precision phản ánh mức độ đáng tin cậy của các cảnh báo

Precision cao giúp giảm false alarm, tránh việc hệ thống liên tục kích hoạt cảnh báo không cần thiết

Giả sử có 5 anomaly window thực sự.
Mô hình phát hiện được 4 window (TP = 4).
Ngoài ra có 3 alarm ngoài window (FP = 3).

Precision = 4 / (4 + 3) = 0.57

=> 57% cảnh báo thực sự tương ứng với sự kiện bất thường

## 2.3 Recall
- Recall là tỷ lệ các bất thường thực sự xảy ra được mô hình phát hiện thành công. Chỉ số này phản ánh mức độ mô hình tránh bỏ sót sự cố

- Công thức:
Recall = TP / (TP + FN)

- Ý nghĩa trong hệ thống IoT thời gian thực: Recall phản ánh khả năng mô hình phát hiện được bao nhiêu bất thường thực sự xảy ra
Recall cao đồng nghĩa với việc ít bỏ sót sự cố

- Khi nào Recall quan trọng hơn Precision? 
Recall quan trọng hơn Precision trong các hệ thống IoT thời gian thực, việc bỏ sót bất thường có thể gây hậu quả nghiêm trọng, chẳng hạn như giám sát nhiệt độ, điện năng hoặc an toàn thiết bị

- Ví dụ
Recall phản ánh khả năng phát hiện các sự kiện bất thường thực sự

Trong hệ thống IoT, FN có thể gây hậu quả nghiêm trọng (không phát hiện sự cố thiết bị)

Có 5 anomaly window

Mô hình phát hiện được 4 window (TP = 4)

Bỏ sót 1 window (FN = 1).

Recall = 4 / (4 + 1) = 0.8

=> Phát hiện được 80% sự kiện bất thường

## 2.4 F1-score
- F1-score là trung bình điều hòa giữa Precision và Recall, dùng để đánh giá hiệu quả tổng thể của mô hình khi cần cân bằng giữa việc giảm cảnh báo giả và hạn chế bỏ sót bất thường

- Công thức:
F1 = 2 × (Precision × Recall) / (Precision + Recall)

- Khi nào dùng F1 thay vì Accuracy: F1-score là trung bình điều hòa giữa Precision và Recall, giúp cân bằng giữa việc giảm cảnh báo giả và hạn chế bỏ sót bất thường. Trong ngữ cảnh anomaly detection với dữ liệu mất cân bằng, F1-score phản ánh hiệu quả mô hình tốt hơn Accuracy, vì Accuracy có thể cao ngay cả khi mô hình bỏ qua hầu hết các bất thường

-Ví dụ
Với:
Precision = 0.75
Recall = 0.83

F1=2x[(0.75x0.83)/0.75+0.83)] ≈0.79

## 2.5 Discussion
- Detection Latency là khoảng thời gian từ khi bất thường thực sự bắt đầu cho đến khi mô hình lần đầu tiên phát hiện ra bất thường đó 

- Công thức:
Latency=(T_detect)​−(T_start-anomaly​)

- Latency càng nhỏ thì hệ thống IoT phản ứng càng sớm, giúp giảm thiểu thiệt hại và nâng cao hiệu quả giám sát thời gian thực

Latency được đo theo đơn vị giờ

Latency chỉ được tính trên các anomaly window được phát hiện (TP)

Nếu window bị bỏ sót (FN), latency không xác định

- Trong hệ thống IoT thời gian thực, việc phát hiện bất thường sớm hơn hoặc muộn hơn một khoảng thời gian nhỏ so với anomaly window thực tế có thể vẫn được xem là hợp lệ

Nhóm thống nhất quy ước:

Nếu alarm xảy ra trong anomaly window tính là TP

Nếu alarm xảy ra trước thời điểm bắt đầu anomaly window tối đa k giờ vẫn tính là TP

Alarm xảy ra trước window quá 1 giờ hoặc sau khi anomaly window kết thúc được tính là FP

k = 1 giờ (sampling rate 1 giờ)

- Point-based evaluation:
Đánh giá từng điểm dữ liệu riêng lẻ (mỗi timestamp là một nhãn). Cách này khắt khe nhưng không phản ánh tốt bản chất bất thường kéo dài theo thời gian

- Event-based evaluation:
Đánh giá theo sự kiện bất thường (anomaly window). Nếu mô hình phát hiện bất thường tại bất kỳ thời điểm nào trong window thì được coi là phát hiện đúng sự kiện. Cách này phù hợp hơn với dữ liệu IoT thực tế và được NAB sử dụng

- Metric nào phù hợp cho bài toán IoT:
Trong bài toán IoT anomaly detection, Recall và F1-score thường là các metric quan trọng nhất, vì mục tiêu chính là phát hiện kịp thời các bất thường
Precision cũng cần được xem xét để tránh quá nhiều cảnh báo giả gây nhiễu hệ thống

- Vì sao không dùng Accuracy làm metric chính?
Accuracy không phù hợp làm metric chính do số lượng điểm bất thường rất nhỏ so với dữ liệu bình thường, khiến Accuracy không phản ánh đúng khả năng phát hiện anomaly của mô hình

Trong dataset NAB, anomaly chỉ chiếm ~0.165%

Nếu mô hình luôn dự đoán “normal”, Accuracy vẫn có thể đạt trên 99%, nhưng Recall = 0

Do đó, Accuracy không phản ánh đúng năng lực phát hiện anomaly và không được sử dụng làm metric chính