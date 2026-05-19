# SYSTEM ARCHITECTURE  
## Kiến trúc hệ thống thu dữ liệu IoT

Tài liệu này mô tả kiến trúc tổng thể của hệ thống thu dữ liệu dùng trong project.  
Mục tiêu là để bất kỳ ai đọc vào cũng hiểu ngay: thiết bị nào đang làm gì, dữ liệu chảy từ đâu sang đâu, và script nằm ở vị trí nào trong pipeline.

---

## 1. Các thành phần chính

### 1.1. Tasmota Smart Plug
Thiết bị đóng vai trò cảm biến năng lượng.  
Nó đo:
- điện áp;
- dòng điện;
- công suất.

### 1.2. Tải nền
Quạt 47W là tải nền chung của hệ thống.

### 1.3. Tải bất thường
LED 9W là tải gây bất thường trong S2.

### 1.4. Timer
Timer điều khiển LED bật/tắt theo lịch anomaly.

### 1.5. MQTT Broker
Mosquitto làm trung gian nhận dữ liệu từ Tasmota và cung cấp cho script listener.

### 1.6. Python listener
Script Python đóng vai trò:
- subscribe topic MQTT;
- nhận payload;
- gắn nhãn scenario / phase;
- ghi dữ liệu ra file NDJSON.

### 1.7. Notebook / ML pipeline
Sau khi có dữ liệu raw, notebook sẽ parse và xử lý cho học máy.

---

## 2. Luồng dữ liệu chính thức

Luồng dữ liệu được thống nhất như sau:

**Tasmota → MQTT Broker → Python Listener → NDJSON → Pandas / ML**

Điều này có nghĩa:

- thiết bị không ghi trực tiếp vào CSV/Excel;
- script không đọc dữ liệu kiểu thủ công;
- NDJSON là lớp lưu trữ raw chính thức.

---

## 3. Kiến trúc của S1

Trong S1:
- quạt 47W chạy liên tục;
- không có LED anomaly;
- script listener chỉ ghi baseline.

Pipeline:

Quạt 47W → Tasmota đo → MQTT → `s1_baseline_listener.py` → `s1_baseline_raw.ndjson`

---

## 4. Kiến trúc của S2

Trong S2:
- quạt 47W chạy liên tục;
- LED 9W được timer bật/tắt;
- script listener gán phase theo timeline.

Pipeline:

Quạt 47W + LED 9W theo timer → Tasmota đo → MQTT → `s2_anomaly_listener.py` → `s2_anomaly_raw.ndjson`

---

## 5. Vai trò của từng lớp

### Lớp thiết bị
Bao gồm Tasmota, quạt, LED, timer.

### Lớp truyền thông
MQTT broker.

### Lớp thu thập dữ liệu
Python listener scripts.

### Lớp lưu trữ dữ liệu
NDJSON raw files.

### Lớp khoa học dữ liệu
notebooks, features, models.

---

## 6. Ý nghĩa của kiến trúc này

Kiến trúc này giúp tách bạch rõ:

- **IoT layer**: phần thiết bị và đo lường;
- **logging layer**: phần ghi dữ liệu;
- **data science layer**: phần phân tích và học máy.

Đây là lý do vì sao:
- script listener chỉ nên làm nhiệm vụ lắng nghe và ghi dữ liệu;
- sinh viên không bị sa lầy vào hạ tầng;
- phần ML về sau có nền dữ liệu sạch để làm việc.

---

## 7. Kết luận

Hệ thống hiện tại là một pipeline nghiên cứu thực nghiệm khá rõ ràng và nhất quán.  
Khi mọi tài liệu khác của project đều bám theo kiến trúc này, project sẽ tránh được tình trạng mỗi phiên hiểu một kiểu khác nhau.
