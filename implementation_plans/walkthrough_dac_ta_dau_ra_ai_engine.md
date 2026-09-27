# WALKTHROUGH: ĐẶC TẢ KẾT QUẢ ĐẦU RA VÀ QUY CHUẨN LƯU TRỮ CỦA INTEGRATED AI ENGINE (3 LUỒNG THỊ GIÁC)

## 1. Mục tiêu Đã Hoàn Thành
Đã tạo và hoàn thiện tài liệu kỹ thuật chuyên đề:
👉 [QUY_CHUAN_LUU_TRU_KET_QUA_DAU_RA_AI_ENGINE.md](file:///e:/KLTN-ADAS/reference/QUY_CHUAN_LUU_TRU_KET_QUA_DAU_RA_AI_ENGINE.md)

## 2. Các Nội Dung Kỹ Thuật Đã Được Hệ Thống Hóa

### 2.1. Liệt kê Chi tiết Kết quả Đầu ra của 3 Luồng
* **Luồng 1 (Lane Perception - UFLDv2)**: Tọa độ vạch làn (Row-anchors, B-Spline polylines), Tim đường hành lang xe chạy (Ego-path corridor), Độ lệch ngang tâm xe (Lateral offset tính bằng mét), và Confidence.
* **Luồng 2 (Detection & Tracking - YOLOv10s + ByteTrack)**: Hộp bao 2D Bounding Boxes, Mã định danh bám vết bất biến (Persistent Track ID), Phân lớp 10 nhãn giao thông BDD100K, Điểm tin cậy phát hiện, và Vector trạng thái vận tốc di chuyển 2D.
* **Luồng 3 (Monocular Depth & TTC - Depth Anything V2)**: Bản đồ chiều sâu hệ mét dày đặc (Dense Metric Depth Map), Cự ly mét gán cho từng đối tượng ($Z$), Vận tốc tương đối dọc trục sâu ($v_z = \frac{dZ}{dt}$), Thời gian va chạm (TTC), và Cấp độ cảnh báo rủi ro chuẩn ISO 15623.

### 2.2. Quy chuẩn Bộ Tệp tin Lưu trữ Artifacts
* **`frames.jsonl`**: Tệp JSON Lines trung tâm lưu trữ chuỗi thời gian chi tiết của từng frame với schema chuẩn hóa (`lanes`, `detections`, `depth`, `risk`, `timing`).
* **`depth/*.npy` / `.png`**: Thư mục nhị phân lưu ma trận bản đồ độ sâu hệ mét dày đặc, tách rời khỏi JSONL để tránh phình dung lượng.
* **`frames.csv`**: Bảng dữ liệu phẳng dùng cho phân tích Pandas, Excel và vẽ đồ thị Pareto.
* **`summary.json`**: Báo cáo tổng kết KPI hiệu năng (p50/p95/p99 latency, average FPS, peak VRAM, thống kê cảnh báo an toàn).
* **`run_manifest.json`**: Bảng kê khai chứng thực tính tái lập khoa học với mã băm SHA-256 của weights và artifacts.
* **`demo_hud_annotated.mp4`**: Video minh chứng hiển thị trực quan đa tầng HUD đồng bộ cả 3 luồng.

### 2.3. Phân tích Chuyên sâu Dataflow vs Lập lịch Thực thi Phần cứng (Mục 5 mới)
* **Luồng dữ liệu (Dataflow Topology)**: Bắt buộc là nhánh song song (Fork/Broadcast ảnh $I_t$), không thể nối tiếp cascade $A \rightarrow B \rightarrow C$ vì đầu ra của Lane là vector tọa độ, không thể đưa vào YOLO; Bbox của YOLO không thể đưa vào Depth Anything V2.
* **Lập lịch thời gian (Execution Scheduling)**: Đang thực thi tuần tự theo thời gian (Time-Multiplexed / Serial) trên GPU trong mã nguồn thực tế `pipeline.py`.
* **So sánh định lượng**: Tuần tự cộng dồn latency $40.8\text{ ms} \rightarrow 25\text{ FPS}$ (đạt chuẩn đề cương), VRAM cực nhẹ $1.8\text{ GB}$, $0\%$ temporal mismatch, vượt trội về độ ổn định cho giai đoạn Baseline.

## 3. Bảng Ánh Xạ Toàn Diện
Đã cung cấp bảng ánh xạ 1-1 giữa từng trường dữ liệu đầu ra và tệp tin lưu trữ tương ứng trong tài liệu, giúp các thành viên dễ dàng tích hợp và chuẩn bị tài liệu nghiệm thu khóa luận.

