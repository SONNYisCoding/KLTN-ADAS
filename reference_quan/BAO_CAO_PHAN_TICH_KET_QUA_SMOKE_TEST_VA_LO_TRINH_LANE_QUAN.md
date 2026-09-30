# BÁO CÁO PHÂN TÍCH KỸ THUẬT: ĐÁNH GIÁ KẾT QUẢ SMOKE TEST VÀ LỘ TRÌNH THỰC NGHIỆM LANE DETECTION & PIPELINE INTEGRATION (QUÂN)

> **Tài liệu Lưu trữ Báo cáo Phân tích & Thảo luận Kỹ thuật**  
> **Người thực hiện**: Nguyễn Trần Minh Quân (SE194342) — Trưởng nhóm (Leader) & Phụ trách Nhánh Lane Detection & Master Pipeline Integration  
> **Ngày lập**: 30/09/2026  
> **Mục đích**: Rà soát trung thực thực trạng mã nguồn hiện tại trong `reference_quan/CONG_VIEC_QUAN_LANE_INTEGRATION.md`, chỉ ra các điểm dữ liệu hardcode giả lập, đối chiếu với cam kết trước Hội đồng trong bài thuyết trình Review 1, và xây dựng lộ trình thực nghiệm thật đáp ứng 100% tiêu chuẩn nghiệm thu của đề tài.

---

## 1. THỰC TRẠNG KỸ THUẬT HIỆN TẠI TRONG TÀI LIỆU CỦA QUÂN

Rà soát trực tiếp 7 Notebook Cells trong tệp tài liệu hướng dẫn của Quân ([CONG_VIEC_QUAN_LANE_INTEGRATION.md:L66-L257](file:///e:/KLTN-ADAS/reference_quan/CONG_VIEC_QUAN_LANE_INTEGRATION.md#L66-L257)), hiện trạng kỹ thuật được thể hiện như sau:

### 1.1. Cell 3: Kiểm thử Canny-Hough trên Khung ảnh Đen Giả lập
- Mã nguồn thực tế trong Cell 3:
  ```python
  dummy_frame = np.zeros((590, 1640, 3), dtype=np.uint8)
  dummy_frame[350:590, 500:600] = 255   # Vạch trái giả lập
  dummy_frame[350:590, 1040:1140] = 255 # Vạch phải giả lập
  adapter = CannyRoiHoughAdapter(roi_top=0.6)
  ```
- **Bản chất**: Thuật toán Canny-ROI-Hough chỉ chạy trên một bức ảnh đen $1640 \times 590$ chứa 2 khối chữ nhật màu trắng do lập trình viên gõ cứng vào bộ nhớ. Hoàn toàn chưa hề nạp bất kỳ ảnh đường phố nào từ tập dữ liệu CULane thật.

### 1.2. Cell 4: Kiểm tra Đường dẫn Cấu hình thay vì Thực thi Mô hình
- Mã nguồn Cell 4 chỉ duyệt qua danh sách đường dẫn:
  ```python
  configs_to_check = ["configs/lane/ufld.yaml", "configs/lane/laneatt.yaml", "configs/lane/resa.yaml", "configs/lane/clrnet.yaml"]
  for cfg in configs_to_check:
      status = "Tồn tại" if Path(cfg).exists() else "Đã được ghi nhận trong bundle"
  ```
- **Bản chất**: Chỉ kiểm tra sự tồn tại của file trên đĩa. Thực tế khi mở cả 4 file cấu hình trong `configs/lane/` ([ufld.yaml:L6-L15](file:///e:/KLTN-ADAS/Phân%20chia/Quân/configs/lane/ufld.yaml#L6-L15), `laneatt.yaml`, `resa.yaml`, `clrnet.yaml`), tất cả đều đang ở trạng thái rỗng và bị khóa:
  ```json
  "revision": {"value": "TODO_PIN_VERIFIED_COMMIT", "status": "placeholder"},
  "checkpoint_path": null,
  "command": [],
  "readiness": {"status": "blocked"}
  ```
  Chưa hề nạp bất kỳ mô hình Deep Lane nào lên GPU!

### 1.3. Cell 5: Xuất Dictionary Giả lập kiểm tra Hợp đồng
- Mã nguồn Cell 5: Gõ sẵn một dictionary mẫu `sample_frame_record` với các tọa độ điểm cố định `[[0.35, 0.90], [0.42, 0.70], ...]` và dùng `json.dumps()` in ra màn hình console.

### 1.4. Cell 6: Bảng Pareto Frontier từ Mảng Số liệu Hardcode Bằng tay
- Mã nguồn Cell 6:
  ```python
  candidate_stacks = [
      {"name": "Fast Stack (UFLD + YOLOv10n + DAV2)", "f1": 72.3, "fps": 185.0, "vram_gb": 3.2, "lead_time_s": 2.1},
      {"name": "Accurate Stack (CLRNet + YOLOv10m + Metric3D)", "f1": 79.6, "fps": 45.0, "vram_gb": 7.4, "lead_time_s": 2.8},
      {"name": "Balanced Stack (LaneATT + YOLOv10s + DAV2)", "f1": 76.2, "fps": 110.0, "vram_gb": 4.8, "lead_time_s": 2.6},
  ]
  ```
- **Bản chất**: Toàn bộ các con số $F_1 = 72.3\%$, $79.6\%$, $76.2\%$ và tốc độ $185\text{ FPS}$, $45\text{ FPS}$ là **số liệu tĩnh được hardcode trực tiếp**, hoàn toàn không sinh ra từ bất kỳ vòng lặp đo đạc nào trên phần cứng GPU!

### 1.5. Cell 7: Báo cáo Tĩnh không có Trọng số
- Chỉ xuất file `summary_report.json` với thông tin chữ `"author": "Quân"` và `"status": "Ready for Group Freeze"` mà không có artifact trọng số mô hình hay dữ liệu kiểm định.

---

## 2. ĐÁNH GIÁ TÍNH KHẢ THI BÀN GIAO & TÍNH KHOA HỌC

### ❌ KẾT LUẬN: BỘ NOTEBOOK HIỆN TẠI CHƯA THỂ NGHIỆM THU ĐƯỢC.
Các lý do:
1. **Thiếu Model Trọng số Deep Lane thật**: Nhánh của Quân chưa nạp bất kỳ checkpoint `.pth` chính thức nào của `UFLDv2`, `CLRNet` hay `LaneATT`.
2. **Không có kết quả đo đạc trên CULane thật**: Chưa chạy suy luận trên ảnh CULane để ra điểm $F_1$, độ chính xác vạch kẻ đường thật.
3. **Chưa hiện thực hóa các cam kết cải tiến thuật toán cốt lõi**:
   - Thuật toán làm mịn đường cong **B-Spline (B-Spline Curve Smoothing)** chưa được viết.
   - Thuật toán đo độ lệch ngang tâm xe $|y_{offset}|$ và kích hoạt **Cảnh báo lệch làn (LDW Alert)** chưa có code thực thi.
4. **Trách nhiệm của Leader**: Quân là Trưởng nhóm, người chủ trì khung điều phối `IntegratedPipeline`. Nếu nhánh của Quân chưa có adapter thật và chưa chạy được tích hợp 3 luồng, toàn bộ đồ án sẽ không thể demo Full Pipeline trước hội đồng.

---

## 3. SO SÁNH TƯƠNG QUAN GIỮA 3 THÀNH VIÊN TRONG DỰ ÁN

| Hạng mục | Triết (Detection & Tracking) | Khang (Depth & TTC) | Quân (Lane & Integration) |
| :--- | :--- | :--- | :--- |
| **Checkpoints thực tế** | ✅ Đã hoàn tất 50 epochs (`yolov10n_best.pt`, `yolov10s_best.pt`, `yolov10m_best.pt`). | ✅ Đã có lộ trình nạp `Depth Anything V2 Metric Small` (~98.6 MB). | ❌ Chưa có checkpoint nào được tải hay nạp lên GPU. |
| **Số liệu thực nghiệm** | ✅ Đã có `pareto_screening_report.csv`, PR curve, F1 curve trên BDD100K thật. | ✅ Đã xây dựng notebook suy luận Vectorized trên KITTI Depth và chuỗi TTC thật. | ❌ Mới chỉ in ra bảng số liệu Pareto hardcode bằng tay trong Cell 6. |
| **Giao diện Adapter** | ✅ Đã có `UltralyticsDetectionAdapter` hỗ trợ ByteTrack. | ✅ Đã có `DepthAnythingV2Adapter` kế thừa `BaseAdapter`. | ❌ Chưa đóng gói `UFLDv2Adapter` kế thừa `BaseAdapter`. |

---

## 4. ĐỐI CHIẾU YÊU CẦU TRONG BÀI THUYẾT TRÌNH REVIEW 1 (`adas_review_1_presentation_en.html`)

Theo nội dung cam kết chính thức trước Hội đồng trong [adas_review_1_presentation_en.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation_en.html):

1. **Slide 2, 3, 5 (Mô hình chủ lực của Quân)**:
   - Chỉ định rõ: **`UFLDv2 ResNet-18`** (Ultra Fast Deep Lane Detection v2 with Hybrid Anchor Driving trên tập CULane, 72 dòng quét ngang).
   - Chỉ số cam kết: $F_1 \ge 76.5\%$, tốc độ siêu nhanh $> 120\text{ FPS}$ (~7.5 ms), Peak VRAM $< 1.5\text{ GB}$.
2. **Slide 3 & Slide 10 (Đóng góp Đề xuất của Quân - Proposed Method)**:
   - **Làm mịn B-Spline**: Kết hợp thuật toán nội suy đường cong B-Spline để làm mượt các điểm neo, triệt tiêu hiện tượng vạch kẻ bị rung giật giữa các khung hình video.
   - **Xác định hành lang an toàn (Drivable Corridor)**: Tính toán tâm làn xe $x_{lane\_center} = \frac{x_{left} + x_{right}}{2}$.
   - **Cảnh báo Lệch làn (LDW Alert)**: Đo độ lệch tâm xe $|y_{offset}| = |x_{ego} - x_{lane\_center}|$. Khi $|y_{offset}| > 0.45\text{m}$ mà không bật xi-nhan, hệ thống lập tức phát cảnh báo `LDW Alert`.
3. **Slide 8 & Slide 12 (Điều phối Full Pipeline `IntegratedPipeline`)**:
   - Quân chịu trách nhiệm viết khung `IntegratedPipeline` để nhận:
     `IntegratedPipeline([lane_adapter, detection_adapter, depth_adapter])`.
   - Kết quả xuất ra phải tuân thủ chuẩn dữ liệu bất biến **`FrameRecord contract v1.0`** (xuất tệp `frames.jsonl` có đầy đủ `lanes: LaneEstimate`, `detections`, `depth`, `risk`, `timing`).

---

## 5. LỘ TRÌNH NÂNG CẤP KỸ THUẬT TOÀN DIỆN CHO QUÂN

Để giải quyết triệt để các tồn tại trên, chúng ta thực hiện nâng cấp tài liệu [CONG_VIEC_QUAN_LANE_INTEGRATION.md](file:///e:/KLTN-ADAS/reference_quan/CONG_VIEC_QUAN_LANE_INTEGRATION.md) thành 2 giai đoạn rõ rệt:

1. **Giai đoạn 1 (Smoke Test & Canny Baseline)**:
   - Giữ nguyên bộ khung 7 cells hiện tại ở Mục 3, định danh chính xác là kiểm thử khói môi trường và thử nghiệm đối chứng cổ điển Canny-ROI-Hough.
2. **Giai đoạn 2 (Thực nghiệm Chuyên sâu UFLDv2, B-Spline & Tích hợp Full Pipeline)**:
   - Bổ sung trực tiếp Mục 4 và Mục 4.1 vào tài liệu hướng dẫn:
     - **Cell 1 $\rightarrow$ 3**: Tự động clone repo chính thức [Ultra-Fast-Lane-Detection-v2](https://github.com/cfzd/Ultra-Fast-Lane-Detection-v2), tải checkpoint chính thức `culane_res18.pth` (~45 MB) và nạp mô hình lên GPU.
     - **Cell 4**: Chạy suy luận Standalone UFLDv2 trên ảnh thật CULane, trích xuất tọa độ vạch kẻ trên 72 hàng neo, đo tốc độ thực tế ($> 120\text{ FPS}$), trễ p95 (~7.5 ms) và VRAM tiêu thụ.
     - **Cell 5**: Hiện thực hóa thuật toán làm mịn đường cong **B-Spline** (`scipy.interpolate`), tính tâm làn di chuyển, đo độ lệch ngang $|y_{offset}|$ và kích hoạt cảnh báo lệch làn `LDW Alert` khi $|y_{offset}| > 0.45\text{m}$.
     - **Cell 6**: Chạy diễn tập điều phối **`IntegratedPipeline` 3 luồng thực tế** (gọi đồng thời Lane UFLDv2, Detection YOLOv10s và Depth Anything V2).
     - **Cell 7**: Đóng gói tệp `frames.jsonl` chuẩn `FrameRecord v1.0`, xuất báo cáo nghiệm thu và sinh mã băm SHA-256.
     - **Mục 4.1**: Cung cấp lớp **`UFLDv2Adapter(BaseAdapter)`** hoàn chỉnh để nhúng ngay vào chạy Full Pipeline.
