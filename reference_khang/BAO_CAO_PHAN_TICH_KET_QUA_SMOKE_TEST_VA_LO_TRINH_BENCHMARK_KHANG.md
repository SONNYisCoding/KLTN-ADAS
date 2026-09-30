# BÁO CÁO PHÂN TÍCH KỸ THUẬT: ĐÁNH GIÁ KẾT QUẢ SMOKE TEST VÀ LỘ TRÌNH THỰC NGHIỆM BENCHMARK CHUYÊN SÂU (KHANG)

> **Tài liệu Lưu trữ Báo cáo Phân tích & Thảo luận Kỹ thuật**  
> **Người thực hiện**: Đỗ Khang (SE196305) — Nhánh Monocular Metric Depth & Time-to-Collision (TTC)  
> **Ngày lập**: 30/09/2026  
> **Mục đích**: Ghi nhận nguyên văn kết quả chạy thực tế trên Kaggle, mổ xẻ bản chất kỹ thuật của các kết quả nhận được, đánh giá tính khả thi bàn giao cho Full Pipeline và xác lập lộ trình thực nghiệm thật đáp ứng 100% cam kết trong bài thuyết trình Review 1.

---

## 1. THỰC TRẠNG KẾT QUẢ THỰC THI TRÊN KAGGLE (NGUYÊN VĂN LOG CHẠY)

Khi người dùng chạy 6 Cells trong tài liệu [CONG_VIEC_KHANG_DEPTH_TTC.md](file:///e:/KLTN-ADAS/reference_khang/CONG_VIEC_KHANG_DEPTH_TTC.md) trên nền tảng Kaggle, kết quả thu được chi tiết như sau:

### 1.1. Kết quả tại Cell 4 (Đánh giá Standalone Metric Depth):
```text
BẢNG KẾT QUẢ ĐÁNH GIÁ METRIC DEPTH SƠ BỘ:
  • valid_pixels: 4
  • valid_ratio: 1.0
  • mae: 0.625
  • abs_rel: 0.027083333333333334
  • sq_rel: 0.020833333333333336
  • rmse: 0.75
  • rmse_log: 0.03296652063465462
  • delta1: 1.0
  • delta2: 1.0
  • delta3: 1.0
📏 Distance Median in Box: 19.50 m
✅ Hoàn thành đánh giá Standalone Metric Depth!
```

### 1.2. Kết quả tại Cell 5 & Cell 6 (Ma trận 12 Tổ hợp Depth $\times$ TTC):
```text
======================================================================
📊 KẾT QUẢ MA TRẬN 12 TỔ HỢP (3 DEPTH MODELS x 4 TTC METHODS):
======================================================================
  • Model: depth_anything_v2_metric     | TTC Method: finite_difference         | Speed:   5.0 m/s | TTC: 3.0 s
  • Model: depth_anything_v2_metric     | TTC Method: linear_regression         | Speed:   5.0 m/s | TTC: 3.0 s
  • Model: depth_anything_v2_metric     | TTC Method: theil_sen                 | Speed:   5.0 m/s | TTC: 3.0 s
  • Model: depth_anything_v2_metric     | TTC Method: kalman_constant_velocity  | Speed:   5.0 m/s | TTC: 3.0 s
  • Model: metric3d                     | TTC Method: finite_difference         | Speed:   5.0 m/s | TTC: 3.0 s
  • Model: metric3d                     | TTC Method: linear_regression         | Speed:   5.0 m/s | TTC: 3.0 s
  • Model: metric3d                     | TTC Method: theil_sen                 | Speed:   5.0 m/s | TTC: 3.0 s
  • Model: metric3d                     | TTC Method: kalman_constant_velocity  | Speed:   5.0 m/s | TTC: 3.0 s
  • Model: unidepth                     | TTC Method: finite_difference         | Speed:   5.0 m/s | TTC: 3.0 s
  • Model: unidepth                     | TTC Method: linear_regression         | Speed:   5.0 m/s | TTC: 3.0 s
  • Model: unidepth                     | TTC Method: theil_sen                 | Speed:   5.0 m/s | TTC: 3.0 s
  • Model: unidepth                     | TTC Method: kalman_constant_velocity  | Speed:   5.0 m/s | TTC: 3.0 s
======================================================================
✅ Đã hoàn thành thực thi ma trận 12 tổ hợp Depth x TTC!
```

---

## 2. PHÂN TÍCH BẢN CHẤT KỸ THUẬT (FACTUAL TECHNICAL AUDIT)

Sau khi rà soát trực tiếp mã nguồn của các cell này trong [Phân chia/Khang/notebooks/03_depth_ttc_baselines.ipynb](file:///e:/KLTN-ADAS/Phân%20chia/Khang/notebooks/03_depth_ttc_baselines.ipynb), bản chất kỹ thuật 100% của các kết quả trên như sau:

### 2.1. Bản chất kết quả Cell 4: Dữ liệu giả lập 4 pixel được Hardcode
- Trong Cell 4, đoạn mã thực thi trực tiếp là:
  ```python
  sample_prediction = [[9.5, 20.0], [31.0, 39.0]]
  sample_gt = [[10.0, 20.0], [30.0, 40.0]]
  depth_metrics_res = compute_depth_metrics(sample_prediction, sample_gt)
  ```
- **Hệ quả thực tế**:
  - Dãy số `valid_pixels: 4` phản ánh chính xác 4 phần tử trong mảng $2 \times 2$ được lập trình viên gõ cứng vào code.
  - Một bức ảnh chuẩn của tập `KITTI Depth` có kích thước $1242 \times 375 \approx 465.000\text{ pixels}$.
  - Hoàn toàn **chưa hề có ảnh RGB nào được đọc**, chưa hề có file Ground Truth `.png` nào của KITTI được nạp, và **chưa hề có mô hình Deep Learning nào** (`Depth Anything V2`, `Metric3D`, hay `UniDepth`) được nạp trọng số lên GPU để suy luận.

### 2.2. Bản chất kết quả Cell 5 & 6: Dữ liệu đường thẳng lý tưởng rập khuôn
- Trong Cell 5, đoạn mã thực thi chuỗi quan sát là:
  ```python
  sample_history = [
      DistanceObservation(0.0, 20.0),
      DistanceObservation(0.5, 17.5),
      DistanceObservation(1.0, 15.0),
  ]
  ```
- **Hệ quả thực tế**:
  - Khoảng cách giảm đều đặn từ $20\text{m}$ về $15\text{m}$ trong $1.0\text{s}$ $\rightarrow$ Vận tốc tiếp cận tuyệt đối bằng phẳng $v_{closing} = 5.0\text{ m/s}$.
  - Thời gian va chạm tức thời $TTC = 15.0\text{m} / 5.0\text{m/s} = 3.0\text{s}$.
  - Do là đường thẳng toán học hoàn hảo không có nhiễu, nên cả 4 thuật toán (`finite_difference`, `linear_regression`, `theil_sen`, `kalman_constant_velocity`) đều tính ra **cùng một kết quả rập khuôn $3.0\text{s}$**.
  - **Sự vắng mặt của các mô hình Depth**: Tên của 3 mô hình (`depth_anything_v2_metric`, `metric3d`, `unidepth`) chỉ nằm trong danh sách chuỗi string của vòng lặp `for spec_item in models:` để in ra màn hình. Không có bất kỳ liên kết tính toán nào giữa mô hình và hàm tính TTC!

---

## 3. ĐÁNH GIÁ TÍNH KHẢ THI BÀN GIAO CHO FULL PIPELINE

### 👉 CÂU HỎI: Bộ kết quả này có đáp ứng được yêu cầu bàn giao cho Quân (Integration Lead) không?
### ❌ KẾT LUẬN: HOÀN TOÀN KHÔNG THỂ BÀN GIAO ĐƯỢC.

Các lý do cụ thể:
1. **Không có Checkpoint Model thật**: Nhánh Khang chưa cung cấp bất kỳ file trọng số `.pth` nào để Quân nhúng vào `IntegratedPipeline` chạy cùng `YOLOv10s` (Triết) và `UFLDv2` (Quân).
2. **Số liệu không có giá trị nghiệm thu**: `valid_pixels: 4` và $TTC = 3.0\text{s}$ rập khuôn 12 tổ hợp sẽ bị Mentor và Hội đồng phản biện đánh giá là **kết quả mock / placeholder**, không phản ánh năng lực perception thực tế.
3. **Thiếu hoàn toàn các chỉ số phần cứng**: Chưa đo đạc được tốc độ khung hình (FPS thực tế), độ trễ phân vị p95 (ms) và dung lượng bộ nhớ VRAM chiếm dụng trên GPU T4 / RTX 4060.
4. **Không làm nổi bật giá trị nghiên cứu**: Mục tiêu so sánh 4 thuật toán TTC là để chứng minh trên chuỗi dữ liệu thực có rung lắc (bounding box jitter và depth noise), thuật toán đề xuất (`theil_sen` hoặc `kalman`) sẽ kháng nhiễu và triệt tiêu Outlier tốt hơn `finite_difference`. Khi cả 4 thuật toán ra cùng đáp số 3.0s, toàn bộ ý nghĩa nghiên cứu bị triệt tiêu.

---

## 4. ĐỐI CHIẾU VỚI TIẾN ĐỘ THỰC TẾ CỦA TRIẾT VÀ QUÂN

Sự đối chiếu thực tế trong workspace cho thấy sự chênh lệch rõ ràng:

| Tiêu chí | Triết (Detection & Tracking) | Quân (Lane & Integration) | Khang (Depth & TTC) |
| :--- | :--- | :--- | :--- |
| **Checkpoints thực tế** | ✅ Đã huấn luyện xong 50 Epochs (`yolov10n_best.pt`, `yolov10s_best.pt`, `yolov10m_best.pt`). | ✅ Đã chuẩn bị UFLDv2 và bộ tích hợp `02_QUAN_CULANE`. | ❌ Chưa có checkpoint nào được tải hay kiểm định. |
| **Số liệu thực nghiệm** | ✅ Đã có `pareto_screening_report.csv`, PR curve, F1 curve, confusion matrix trên BDD100K thật. | ✅ Đã có F1-score và đường biên vạch kẻ B-Spline trên CULane thật. | ❌ Mới chỉ có 1 file JSON mock test (1 frame) từ ngày 15/09. |
| **Giai đoạn hiện tại** | Đã sẵn sàng bàn giao cho Leader. | Đang chuẩn bị nhận bàn giao để ghép Pipeline. | Mới dừng lại ở bước kiểm thử cú pháp Smoke Test. |

---

## 5. ĐỐI CHIẾU YÊU CẦU TRONG BÀI THUYẾT TRÌNH REVIEW 1 (`adas_review_1_presentation_en.html`)

Theo nội dung cam kết chính thức trước Hội đồng trong [adas_review_1_presentation_en.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation_en.html):

1. **Slide 2 & Slide 5 (Mô hình được chọn)**:
   - Chỉ định rõ: **`Depth Anything V2 ViT-S Metric Depth`** (mô hình nền tảng monocular ước lượng mét thực tế trên KITTI/CARLA, tối ưu cho 1 camera đơn thương mại).
   - Chỉ số cam kết: $\text{AbsRel} < 0.12$, $TTC < 15\text{ ms}$, $\text{Peak VRAM} < 2.5\text{ GB}$.
2. **Slide 3 & Slide 10 (Chuẩn An toàn ISO 15623)**:
   - Vận tốc tiếp cận $v_z = -\frac{dZ}{dt}$, $TTC = \frac{Z}{v_z}$.
   - Phân cấp cảnh báo FCW 3 mức: 🟢 **Safe** ($> 3.0\text{s}$), 🟡 **Caution** ($1.5\text{s} - 3.0\text{s}$), 🔴 **Warning/Critical** ($\le 1.5\text{s}$).
3. **Slide 8 & Slide 12 (Giao diện Tích hợp Full Pipeline)**:
   - Yêu cầu đóng gói lớp `DepthAnythingV2Adapter` kế thừa `BaseAdapter` có đầy đủ 4 phương thức vòng đời: `load()`, `predict()`, `evaluate()`, `close()`.
   - Kết quả xuất ra phải tuân thủ nghiêm ngặt cấu trúc dữ liệu bất biến **`FrameRecord contract v1.0`** (xuất tệp `frames.jsonl` có đầy đủ `depth: DepthArtifact`, `risk: RiskAssessment`, `timing: Timing`).

---

## 6. LỘ TRÌNH GIẢI PHÁP & KẾT LUẬN THỐNG NHẤT

Từ các phân tích trên, nhóm thống nhất định vị lại tài liệu kỹ thuật của Khang:

1. **Giai đoạn 1 (Smoke Test & Sanity Check)**:
   - Giữ nguyên nội dung 7 cells hiện tại trong [CONG_VIEC_KHANG_DEPTH_TTC.md](file:///e:/KLTN-ADAS/reference_khang/CONG_VIEC_KHANG_DEPTH_TTC.md) (Mục 4) làm tài liệu kiểm tra môi trường, nạp `sys.path` và xác minh toàn vẹn các hàm toán học.
2. **Giai đoạn 2 (Thực nghiệm Chuyên sâu trên Model & Dữ liệu thật)**:
   - Bổ sung trực tiếp vào [CONG_VIEC_KHANG_DEPTH_TTC.md](file:///e:/KLTN-ADAS/reference_khang/CONG_VIEC_KHANG_DEPTH_TTC.md) (Mục 5 & Mục 5.1):
     - **Cell 1 $\rightarrow$ 3**: Tự động clone repo [Depth-Anything-V2](https://github.com/DepthAnything/Depth-Anything-V2), tải checkpoint chính thống `depth_anything_v2_metric_vkitti_vits.pth` (~98.6 MB) và quét tập ảnh thật `canonical/KITTI/Depth`.
     - **Cell 4**: Chạy Standalone Depth Benchmark thật theo thuật toán Vectorized, tính `AbsRel`, `RMSE`, $\delta_1$, FPS, VRAM trên hàng trăm ngàn pixel thật.
     - **Cell 5**: Thiết lập chuỗi khoảng cách có nhiễu thực tế, chạy 4 thuật toán TTC chứng minh tính ưu việt của `theil_sen`.
     - **Cell 6 & 7**: Phân loại mức độ rủi ro, xuất tệp `frames.jsonl` chuẩn `FrameRecord v1.0` và nén zip bàn giao kèm SHA-256.
     - **Mục 5.1**: Cung cấp lớp `DepthAnythingV2Adapter(BaseAdapter)` để Quân chỉ việc nạp vào `IntegratedPipeline` chạy end-to-end.
