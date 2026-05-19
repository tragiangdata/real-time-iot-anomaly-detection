# 4. Initial Findings and Research Direction

## 4.1 Key Observations 

- Sau khi thực hiện EDA trên dataset ambient_temperature_system_failure, nhóm rút ra một số nhận xét chính như sau:

Chuỗi thời gian thể hiện tính mùa vụ rõ ràng theo ngày, khoảng 24 giờ. Nhiệt độ tăng vào ban ngày và giảm vào ban đêm với biên độ dao động khoảng 5-7 đơn vị, mức nhiễu không cao

Dữ liệu có xu hướng giảm nhẹ vào đầu năm 2014, với nhiệt độ trung bình thấp hơn khoảng 2–3°C so với giai đoạn giữa năm 2013. Điều này cho thấy khả năng tồn tại xu hướng mùa vụ

Mức nhiễu của chuỗi tương đối thấp, các giá trị dao dộng mượt và ít xuất hiện spike ngẫu nhiên

Tỷ lệ anomaly rất thấp (chỉ khoảng 0.165%). Các anomaly xuất hiện theo cụm trong một khoảng thời gian ngắn thay vì rải rác từng điểm. Điều này cho thấy anomaly mang tính sự kiện (event-based), phù hợp với cách đánh giá theo anomaly window

- Nhìn chung, dữ liệu có cấu trúc rõ ràng và không quá nhiễu, nhưng việc phân biệt giữa biến động tự nhiên theo chu kỳ và bất thường thực sự vẫn là một thách thức

## 4.2 Potential Challenges

- Imbalanced Data (Mất cân bằng dữ liệu):

Dataset có tổng cộng 7267 điểm dữ liệu nhưng chỉ có khoảng 5 anomaly window trong toàn bộ chuỗi thời gian. Tỷ lệ anomaly ước tính khoảng 0.165%, cho thấy dữ liệu bị mất cân bằng nghiêm trọng

- Điều này gây ra một số hệ quả quan trọng:

Accuracy không còn ý nghĩa vì mô hình luôn dự đoán “normal” vẫn có thể đạt trên 99%

Recall trở nên rất nhạy: chỉ cần bỏ sót một anomaly window thì recall giảm đáng kể

Precision cũng dễ giảm nếu xuất hiện một vài false alarm ngoài window

Do đó, việc đánh giá mô hình cần tập trung vào precision, recall, F1-score và detection latency, thay vì accuracy

- Concept Drift (Thay đổi phân phối theo thời gian):

Dữ liệu kéo dài từ tháng 07/2013 đến tháng 05/2014
Từ kết quả EDA, quan sát thấy nhiệt độ trung bình có xu hướng giảm khoảng 2–3°C vào đầu năm 2014

Điều này cho thấy có sự thay đổi theo thời gian (có thể do yếu tố mùa) và cho thấy phân phối dữ liệu không hoàn toàn ổn định theo thời gian

- Sự thay đổi phân phối này ảnh hưởng trực tiếp đến precision và recall:

Nếu threshold được thiết lập dựa trên giai đoạn đầu (nhiệt độ cao), khi bước sang giai đoạn nhiệt độ thấp hơn, nhiều điểm bình thường có thể vượt ngưỡng, làm tăng false positive và giảm precision

Nếu threshold được đặt quá rộng để tránh false positive, anomaly thực sự có thể không vượt ngưỡng, dẫn đến tăng false negative và giảm recall

Do đó, việc sử dụng threshold tĩnh cho toàn bộ chuỗi thời gian có rủi ro cao. Cần cân nhắc threshold động hoặc chuẩn hóa theo sliding window để giảm ảnh hưởng của drift theo mùa

- Noise( Nhiễu và biến động tự nhiên):

Biên độ dao động nhiệt độ theo ngày khoảng 5–7°C, lặp lại theo chu kỳ 24 giờ.

Mặc dù mức nhiễu tổng thể không cao và dữ liệu khá mượt, nhưng sự lặp lại của chu kỳ 24 giờ có thể gây nhầm lẫn giữa biến động bình thường và bất thường

Nếu mô hình không học được pattern theo ngày-đêm:

Biến động bình thường có thể bị nhầm là anomaly làm tăng false positive và giảm precision.

Anomaly thực sự có thể bị bỏ sót nếu không lệch nhiều khỏi dao động tự nhiên, làm tăng false negative và giảm recall

Do đó, cần sử dụng sliding window hoặc các đặc trưng theo ngữ cảnh thời gian để mô hình phân biệt được dao động bình thường và bất thường.

- Sampling Resolution:

Dữ liệu được ghi nhận theo chu kỳ 1 giờ. Điều này làm giảm độ chính xác khi phát hiện anomaly ngắn hạn và giới hạn việc đo detection latency ở mức đơn vị giờ. Một anomaly xảy ra trong khoảng thời gian ngắn có thể không được ghi nhận đầy đủ nếu nằm giữa hai timestamp.

Cần phải được xem xét khi đánh giá khả năng phát hiện sớm của mô hình.

## 4.3 Proposed Research Direction

Dữ liệu trong bài là chuỗi thời gian dài khoảng 11 tháng với sampling theo giờ và có tính lặp lại theo ngày. Do đó, mỗi điểm dữ liệu không được xem là độc lập mà cần được đặt trong bối cảnh thời gian. Bài toán được xem là phát hiện bất thường theo chuỗi thời gian, trong đó anomaly thường xuất hiện theo khoảng thời gian (window) thay vì một điểm đơn lẻ.

Hướng tiếp cận dự kiến của nhóm là:

Trước hết xác định hành vi “bình thường” của hệ thống dựa trên dữ liệu lịch sử. Sau đó phát hiện các điểm hoặc khoảng thời gian lệch đáng kể khỏi hành vi bình thường này. Việc đánh giá kết quả sẽ dựa trên event-based evaluation theo anomaly window của NAB thay vì đánh giá từng điểm riêng lẻ.

Nhóm sẽ triển khai theo hướng từ đơn giản đến phức tạp để hiểu rõ mức độ khó của bài toán trước khi áp dụng các mô hình phức tạp.

- Baseline:

Giai đoạn đầu sẽ xây dựng các baseline đơn giản:

* Moving average kết hợp threshold

* Z-score theo sliding window

Các baseline này nhằm xác định mức độ khó của bài toán và thiết lập mốc so sánh ban đầu. Nhóm dự kiến thử nhiều mức threshold khác nhau (ví dụ 2σ, 2.5σ, 3σ) để quan sát ảnh hưởng đến precision, recall và detection latency

- Machine Learning

Sau khi có baseline, nhóm sẽ thử các phương pháp học máy phù hợp với dữ liệu mất cân bằng:

* Isolation Forest

* One-Class SVM

Các phương pháp này học hành vi bình thường từ dữ liệu normal và phát hiện các điểm lệch khỏi phân phối đó. Do số anomaly rất ít, hướng tiếp cận học từ dữ liệu normal được xem là phù hợp hơn so với supervised learning

- Deep Learning (nếu cần)

Nếu baseline và các mô hình cổ điển chưa đạt kết quả mong muốn, nhóm mình có thể thử:

* LSTM

* LSTM Autoencoder

Tuy nhiên, do số lượng anomaly window rất ít và dữ liệu không quá lớn (7267 điểm), việc sử dụng deep learning cần được cân nhắc cẩn thận

- Sliding Window

Việc sử dụng sliding window được xem là cần thiết vì dữ liệu có chu kỳ 24 giờ. Một điểm dữ liệu riêng lẻ không đủ để kết luận bất thường nếu không xét đến bối cảnh thời gian trước đó.

- Nhóm dự kiến thử:

Window size = 24 giờ

So sánh với 12 giờ và 48 giờ

Sau đó đánh giá ảnh hưởng của window size đến precision, recall, F1-score và detection latency.

- Evaluation Plan

- Các mô hình sẽ được đánh giá bằng:

Precision

Recall

F1-score

Detection latency

Theo event-based evaluation dựa trên anomaly window của NAB. Ngoài ra, kết quả có thể được đối chiếu với cơ chế scoring của NAB để kiểm tra tính nhất quán

## 4.4 Scope Limitation

- Phân tích trong tuần 02 tập trung vào việc hiểu dữ liệu và chuẩn hóa phương pháp đánh giá, bao gồm:

Thực hiện exploratory data analysis (EDA) cho dataset NAB

Phân tích đặc tính chuỗi thời gian (seasonality, trend, noise)

Xác định cơ chế nhãn anomaly theo anomaly window

Chuẩn hóa các metric đánh giá (precision, recall, F1-score, latency)

Đề xuất hướng nghiên cứu và thiết lập baseline dự kiến

Ở giai đoạn này, nhóm chưa triển khai huấn luyện mô hình dự đoán và chưa áp dụng scoring chính thức của NAB.
Các bước thực nghiệm, so sánh mô hình và đánh giá kết quả sẽ được thực hiện trong tuần 03

## 4.5 Questions for Further Study

- Window size = 24 giờ có tối ưu không, hay nên thử 12 giờ hoặc 48 giờ?

- Threshold nên cố định hay điều chỉnh theo từng giai đoạn mùa?

- Detection latency trung bình của mỗi phương pháp là bao nhiêu?

- Detection latency trung bình của mỗi phương pháp là bao nhiêu?

- Mô hình có phát hiện anomaly sớm trong 1–2 giờ đầu của window không?
