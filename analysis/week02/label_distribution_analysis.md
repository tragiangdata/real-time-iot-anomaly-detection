# 3. Anomaly Label Mechanism

Trong bài toán phát hiện bất thường, cơ chế gán nhãn (label) đóng vai trò rất quan trọng vì nó ảnh hưởng trực tiếp đến việc huấn luyện và đánh giá mô hình. Đối với NAB (Numenta Anomaly Benchmark), nhãn bất thường không được xây dựng theo cách đơn giản như các bài toán phân loại truyền thống

## 3.1 Label Format in NAB

- Cột label tên là gì?

NAB không cung cấp cột label trực tiếp trong file dữ liệu CSV

- Giá trị biểu diễn anomaly là gì?
Anomaly được biểu diễn thông qua các mốc thời gian bất thường được liệt kê trong file nhãn riêng (label file)

- Có phải nhị phân (0/1) không?

Anomaly trong NAB là nhị phân (anomaly / normal), nhưng không được lưu trực tiếp dưới dạng 0/1 trong dataset. Thay vào đó, các bất thường được định nghĩa bằng những khoảng thời gian cụ thể (anomaly window). Khi đánh giá, một dự đoán được xem là đúng nếu thời điểm dự đoán nằm trong khoảng thời gian bất thường đã được xác định
Nhãn anomaly được ánh xạ gián tiếp thông qua timestamp, phản ánh đúng đặc trưng bất thường thường kéo dài theo thời gian trong dữ liệu IoT

## 3.2 Label Generation Mechanism

- Label được tạo thủ công hay tự động?

Trong NAB, nhãn bất thường được xác định thủ công bởi con người, không phải tự động bởi thuật toán. NAB cung cấp một tập hợp các chuỗi thời gian kèm các khoảng thời gian được gán là anomaly window, thể hiện các giai đoạn bất thường được xác định bởi chuyên gia thủ công dựa trên hiểu biết về hệ thống và dữ liệu

- Có delay window không?

Có. NAB sử dụng các anomaly window - là những khoảng thời gian chứ không phải thời điểm đơn lẻ. Việc này đồng nghĩa với việc mô hình có thể phát hiện bất thường trong một phạm vi thời gian nhất định sau khi anomaly bắt đầu và vẫn được tính là phát hiện đúng

- Có tolerance window không?

NAB định nghĩa anomaly dưới dạng các khoảng thời gian (anomaly window), thay vì từng điểm riêng lẻ. Điều này có nghĩa là nếu mô hình phát hiện bất thường trong khoảng thời gian đó thì sẽ được xem là phát hiện đúng

Tuy nhiên, anomaly window không hoàn toàn giống với tolerance window. Window chỉ là cách xác định phạm vi của một sự kiện bất thường. Việc có cho phép phát hiện sớm hơn hoặc muộn hơn một khoảng thời gian nhỏ so với window hay không sẽ phụ thuộc vào quy ước đánh giá của từng nghiên cứu

Nguồn tham khảo: https://github.com/numenta/NAB?utm_source=chatgpt.com

## 3.3 Practical Implication

- Label có chính xác tuyệt đối không?

Không. Do nhãn được tạo thủ công và được định nghĩa theo khoảng thời gian thay vì điểm cụ thể, nên label không phản ánh mức độ bất thường chính xác tại từng thời điểm đơn lẻ mà chỉ thể hiện theo phạm vi thời gian

- Có thể tồn tại bias không?

Có. Vì nhãn được gán bằng con mắt chuyên môn và có thể phụ thuộc vào đánh giá chủ quan, nên tồn tại bias nhất định trong cách xác định anomaly window. Các cửa sổ này có thể bao gồm một số điểm không thực sự bất thường hoặc bỏ sót một số điểm trong thực tế

- Điều này ảnh hưởng thế nào đến metric?

Việc định nghĩa anomaly bằng khoảng thời gian tạo ra một sự dung hòa trong việc đánh giá mô hình: nếu mô hình phát hiện bất thường tại bất kỳ thời điểm nào trong window thì vẫn được coi là đúng. Điều này làm các métric như Precision và Recall ít bị ảnh hưởng bởi những sai lệch thời gian nhỏ và phù hợp hơn với dữ liệu IoT thực tế, nơi các bất thường thường diễn ra theo giai đoạn chứ không phải điểm

## 3.4 Critical Reflection

- Nhãn trong NAB không phải là “ground truth” tuyệt đối từng điểm, mà là những vùng thời gian được con người đánh dấu là bất thường. Do đó, mặc dù nhãn phản ánh các sự kiện bất thường quan trọng, chúng vẫn chứa mức độ ước lượng và bias do con người tạo ra. Không thể tin tưởng hoàn toàn vào các anomaly window này một cách tuyệt đối, vì trong thực tế, thời điểm bắt đầu và kết thúc bất thường có thể mang tính lưỡng nghĩa và đôi khi được quyết định dựa trên phán đoán. Khi triển khai ngoài thực tế, hệ thống phát hiện bất thường sẽ không có sẵn các anomaly window như trong NAB; mà phải tiếp tục làm việc với dữ liệu chưa gán nhãn và các mô hình cần xử lý thuật toán phức tạp để xác định bất thường

- Hơn nữa, vì NAB sử dụng anomaly window để đánh giá mô hình, việc này làm giảm tính khắt khe so với gán nhãn điểm chính xác, nhưng đồng thời cũng làm cho việc so sánh giữa các phương pháp trong môi trường thực tế khác nhau khó chính xác hoàn toàn. Nếu áp dụng trong các hệ thống IoT nhạy cảm (ví dụ giám sát an toàn hoặc cảnh báo lỗi thiết bị), việc thiếu độ chính xác trong nhãn thời gian có thể dẫn đến bỏ sót event thực sự hoặc tạo ra cảnh báo sai. Do đó, cần thận trọng khi dùng NAB làm chuẩn đánh giá cho hệ thống sản xuất và nên kết hợp thêm các dữ liệu nhãn thực tế khác nếu có thể

- Ngoài ra, cũng có thể xảy ra trường hợp mô hình phát hiện những biến động bất thường hợp lý nhưng nằm ngoài anomaly window đã được gán nhãn và bị tính là false positive. Điều này cho thấy kết quả đánh giá phụ thuộc khá nhiều vào cơ chế gán nhãn ban đầu. Vì vậy, anomaly window trong NAB nên được xem là một tham chiếu đánh giá, chứ không phải là “ground truth” tuyệt đối trong mọi trường hợp thực tế.