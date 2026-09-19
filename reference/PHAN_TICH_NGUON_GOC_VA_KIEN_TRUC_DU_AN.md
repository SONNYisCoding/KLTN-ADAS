# Phân tích Nguồn gốc Lý thuyết & Phương pháp luận Thiết kế Kiến trúc Dự án ADAS

> **Phạm vi**: Toàn bộ Đồ án Tốt nghiệp Hệ thống Hỗ trợ Lái xe ADAS (Real-time Vision-Based Lane Detection, Object Detection/Tracking, and Collision Warning System).

---

## 1. Phân định Phạm vi Dữ liệu & Sự Khác biệt giữa các Nhánh Nghiên cứu

Dựa trên kết quả rà soát đối chứng toàn bộ codebase và cấu trúc dữ liệu thực tế:

| Nhánh nghiên cứu / Thành viên phụ trách | Bộ Dữ liệu Sử dụng chính | Nguồn gốc Công khai chính thức | Phạm vi bao phủ của Link Google Drive CULane (`1mSLgwVT...`) |
|---|---|---|---|
| **Track 1: Detection & Tracking** (Triết) | **BDD100K** & **KITTI Tracking** | UC Berkeley DeepDrive (`bdd-data.berkeley.edu`) & CVLibs KITTI | **Không chứa** (BDD100K và KITTI Tracking nằm ở nguồn độc lập) |
| **Track 2: Lane Detection & Integration** (Quân) | **CULane** | Xingang Pan et al. (Google Drive `drive.google.com/drive/folders/1mSLgwVTiaUMAb4AVOWWlCD5JcWdrwpvu`) | **Bao phủ 100%** (Chứa 10 tệp archive nén gốc của CULane) |
| **Track 3: Metric Depth & TTC** (Khang) | **KITTI Depth, KITTI Object, CCD, CARLA** | CVLibs KITTI, Challenging Commercial Driving & CARLA Simulator | **Không chứa** (Dữ liệu Depth & CARLA nằm ở nguồn độc lập) |
| **Shared Integration Stack** | **`00_SHARED_INTEGRATION`** | Nhóm tự đóng gói từ sequence thử nghiệm | **Không chứa** (Dùng cho đánh giá downstream) |

---

## 2. Nguồn gốc Lý thuyết Khoa học Nền tảng (Academic Foundations)

Kiến trúc thực nghiệm và protocol đánh giá của dự án được kế thừa trực tiếp từ **4 công trình nghiên cứu khoa học đỉnh cao (Top-tier CVPR / AAAI / CoRL)**:

### 2.1. Triết lý Cốt lõi: Planning-Oriented Autonomous Driving (UniAD - CVPR 2023 Best Paper)
- **Tác giả**: Hu et al., *Planning-Oriented Autonomous Driving*, CVPR 2023.
- **Tư tưởng áp dụng**: Dự án **không giả định** rằng việc ghép các mô hình có metric độc lập tốt nhất (như mAP cao nhất, F1 lane cao nhất) sẽ tạo thành hệ thống cảnh báo tốt nhất. UniAD chứng minh hiện tượng lỗi tích tụ (*accumulative errors*) và thiếu sự phối hợp (*deficient task coordination*) khi tối ưu tuần tự các module riêng lẻ.
- **Giải pháp trong Dự án**: Đánh giá toàn bộ các tổ hợp pipeline ($5 \text{ Lane} \times 3 \text{ Detector} \times 3 \text{ Depth} = 45 \text{ combinations}$) dựa trên chỉ số cảnh báo va chạm downstream cuối cùng: `Dangerous-Event Recall`, `Missed-Danger Rate`, `False Alarms per minute`, và `Warning Lead Time`.

### 2.2. Protocol Đánh giá Kịch bản CULane (Pan et al. - AAAI 2018)
- **Tác giả**: Pan et al., *Spatial CNN for Traffic Lane Detection*, AAAI 2018.
- **Tư tưởng áp dụng**: Đánh giá F1-score chi tiết trên **9 kịch bản thực tế** (`Normal`, `Crowd`, `Night`, `No line`, `Crossroad`, `Shadow`, `Arrow`, `Highlight`, `Curve`) với quy chuẩn IoU vạch kẻ đường độ rộng **30 pixels**.

### 2.3. Quy chuẩn Đánh giá Tracking HOTA Metric (Luiten et al. - IJCV 2021)
- **Tác giả**: Luiten et al., *HOTA: A Higher Order Metric for Evaluating Multi-Object Tracking*, IJCV 2021.
- **Tư tưởng áp dụng**: Tách biệt rõ chỉ số detection mAP với chỉ số liên kết theo thời gian (temporal association - HOTA, IDF1, ID Switches).

### 2.4. Khung Đánh giá Simulator CARLA (Dosovitskiy et al. - CoRL 2017)
- **Tác giả**: Dosovitskiy et al., *CARLA: An Open Urban Driving Simulator*, CoRL 2017.
- **Tư tưởng áp dụng**: Thiết kế 2 chế độ đánh giá độc lập: `Oracle Mode` (dùng Ground Truth của simulator để đo trần hiệu năng) và `Predicted Mode` (chỉ nhận dữ liệu RGB thuần túy).

---

## 3. Phân tích Dấu vết Phương pháp luận & Agentic System Architecture

Rà soát cấu trúc các tệp thiết kế như [`src/adas_baselines/contracts.py`](file:///j:/Capstone/KLTN-ADAS/Phân%20chia/Quân/src/adas_baselines/contracts.py), [`Phân chia/Quân/docs/output-contract-v1.md`](file:///j:/Capstone/KLTN-ADAS/Phân%20chia/Quân/docs/output-contract-v1.md), và bảng tiến độ [`reference/excel_preview.txt`](file:///j:/Capstone/KLTN-ADAS/reference/excel_preview.txt), phương pháp luận kiến trúc dự án thể hiện rõ các dấu vết kỹ thuật sau:

### 3.1. Thiết kế Biên Ranh giới Đóng băng (Contract-Driven Development)
- Việc định nghĩa **Shared Output Contract v1 (`FrameRecord`)** làm lớp trung gian (boundary) cách ly hoàn toàn các nhánh làm việc.
- Cho phép Triết, Khang và Quân có thể phát triển, huấn luyện và đánh giá mô hình hoàn toàn độc lập 100% mà không bị phụ thuộc vào tiến độ mã nguồn của nhau.

### 3.2. Quy trình Thực nghiệm 4 Giai đoạn Khắt khe (4-Stage Experimental Workflow)
Kiến trúc phân chia nhiệm vụ thiết lập quy trình kiểm thử tiến cấp nhằm tránh lãng phí tài nguyên và selection bias:
1. **Screening Phase (1 Seed)**: Đánh giá nhanh toàn bộ các ứng viên baseline trên 1 ngẫu nhiên seed đã khóa.
2. **Pareto Frontier Shortlist**: Lập bảng Pareto tối ưu hóa đa mục tiêu giữa Accuracy, Latency, và VRAM để lọc ra top 2–3 ứng viên.
3. **Confirmation Phase (3 Seeds: 17, 29, 43)**: Huấn luyện các ứng viên hàng đầu trên 3 seeds độc lập để tính Trung bình $\pm$ Độ lệch chuẩn ($\mu \pm \sigma$).
4. **Downstream Integration Phase**: Ghép các ứng viên trên tập `Integration val` để tune ngưỡng rủi ro, trước khi chạy 1 lần duy nhất trên tập `Integration test` chưa từng dùng để tuning.

### 3.3. Ràng buộc Phần cứng & Thực tiễn Kỹ thuật (Hardware Budget Scoping)
- Kiến trúc quy định rõ tiêu chí nghiệm thu khép kín (Definition of Done - DoD) với giới hạn tài nguyên phần cứng **RTX 4060 / 5060 Ti (Peak VRAM $\le 8.0\text{ GB}$)**.
- Mọi mô hình dù có accuracy cao nhưng vi phạm thời gian thực ($p_{95} \text{ latency} > 33.3\text{ ms}$) hoặc vượt dung lượng VRAM đều bị loại khỏi danh sách finalist.

---

## 4. Kết luận

Dự án này là sản phẩm của một **kiến trúc hệ thống máy tính hiện đại**, kết hợp giữa **nền tảng lý thuyết khoa học tiên tiến (UniAD, CULane, HOTA, CARLA)** và **phương pháp luận thiết kế phần mềm khắt khe (Contract-Driven Development, Pareto Optimization, Strict Provenance & Reproducibility)**.
