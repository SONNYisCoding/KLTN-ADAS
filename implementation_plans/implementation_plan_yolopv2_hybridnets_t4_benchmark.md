# KẾ HOẠCH & PHÂN TÍCH KỸ THUẬT: ĐỐI CHỨNG TRỰC TIẾP YOLOPv2 & HYBRIDNETS TRÊN CÙNG GPU TESLA T4 (KAGGLE)

> **Mục đích tài liệu**: Lưu trữ đầy đủ phân tích kỹ thuật, các rủi ro phương pháp luận và quy trình thực nghiệm 5 bước khép kín nhằm chạy trực tiếp hai hệ thống đối chứng **YOLOPv2** và **HybridNets** trên cùng phần cứng **NVIDIA Tesla T4 (Kaggle)** và cùng tập dữ liệu **21/21 chuỗi KITTI Tracking (`8,008` khung hình)**, phục vụ nâng cấp tính đối chứng đồng phần cứng của bài báo khoa học hướng tới chuẩn tạp chí quốc tế Q1/Q2.  
> **Trạng thái**: Kế hoạch tham chiếu & đối chiếu (chưa thực thi Bước 1 — chờ lệnh triển khai notebook `benchmark_yolopv2_hybridnets_t4.ipynb`).  
> **Cơ sở dữ liệu đối chiếu của hệ thống đề xuất (`v6.0`)**: `/KLTN-ADAS/Research_paper/data/q2_scientific_benchmark_report.json` (`21/21` chuỗi KITTI, `8,008` khung, Mean AI `25.98 ms / 38.50 FPS`, `P95 = 29.52 ms`, Peak VRAM `1,738.88 MB`, `Car Only MOTA = 58.57%`, `Adjacent-Lane False FCW Suppression = 98.73%`).

---

## 1. Đánh Giá Khả Thi & Bối Cảnh Học Thuật

1. **Rào cản đối chứng còn lại ở mức Q1**:
   - Các phân tích phản biện bài báo chỉ ra hai khoảng trống thực nghiệm phần cứng/đối chứng chính:
     1. Chưa chạy trực tiếp hai baseline đa nhiệm tiêu biểu (`YOLOPv2`, `HybridNets`) trên **cùng GPU NVIDIA Tesla T4** (hiện đang trích dẫn số liệu tham chiếu `[Ref]` từ bài báo gốc).
     2. Chưa có nhật ký đo nhiệt độ, công suất và FPS vật lý từ `tegrastats` trên bo mạch **NVIDIA Jetson Orin Nano** ngoài thực địa.
2. **Đánh giá tính khả thi kỹ thuật trên Kaggle Tesla T4**:
   - **Khả thi cao (1–2 buổi thực hiện, chi phí 0 đồng trên Kaggle GPU T4 miễn phí)**: Cả hai mô hình đều công bố mã nguồn và trọng số chính thức công khai, kích thước nhẹ (`~50–150 MB`), và toàn bộ hạ tầng dữ liệu `21/21` chuỗi KITTI (`8,008` khung) kèm bộ chấm 3D GT FCW / TrackEval đã sẵn sàng.
   - Khi hoàn tất thực nghiệm này, rào cản đối chứng cùng GPU được gỡ bỏ hoàn toàn (chuyển bảng đối chứng hệ thống từ `[Ref]` sang `[Measured T4]`). Điểm giới hạn duy nhất còn lại về bo mạch Jetson vật lý được giữ phạm vi minh bạch (*Tesla T4 validated + Jetson deployment-ready*).

---

## 2. Ba Trở Ngại Kỹ Thuật Trên Môi Trường Kaggle (PyTorch 2.x + CUDA 12.x)

| Hệ thống Đối chứng | Nguồn Trọng số Chính thức | Trở ngại Kỹ thuật trên Kaggle PyTorch 2.x | Phương án Xử lý Kỹ thuật |
| :--- | :--- | :--- | :--- |
| **YOLOPv2** (Han et al., 2022) | Kho `CAIC-AD/YOLOPv2` — tệp TorchScript `yolopv2.pt` (tác giả không công bố mã nguồn huấn luyện) | File `yolopv2.pt` được xuất từ thời PyTorch 1.x; nạp trên PyTorch 2.x dễ phát sinh cảnh báo/lỗi `weights_only`, lỗi `PYTHONPATH` hoặc lỗi toán tử khi ép `.half()` (FP16) trong TorchScript. | Nạp qua `torch.jit.load(..., map_location='cuda')` kèm kiểm tra chạy ổn định ở `FP16` (`.half()` hoặc `torch.cuda.amp.autocast(True)`); tùy chọn xuất/chạy bản ONNX (`ORT-CUDA`) nếu cần so sánh tương xứng trình biên dịch. |
| **HybridNets** (Vu et al., 2022) | Kho `datvuthanh/HybridNets` (Release v1.0) — tệp `hybridnets.pth` (`EfficientNet-B3 + BiFPN`, `52.20 MB`) | Phụ thuộc hệ sinh thái PyTorch 1.10 và tệp `encoders/__init__.py` import vô điều kiện 18 encoder (`timm`/`pretrainedmodels`). | Cô lập `efficientnet_pytorch` (`--no-deps`), vá `encoders/__init__.py` chỉ nạp `efficientnet-b3` (`weights=None`) và truyền `weights_only=False`. |
| **YOLOPX** (Zhan et al., *Pattern Recognition* Q1, 2024) | Kho `jiaoZ7688/YOLOPX` — tệp `yolopx_epoch-195.pth` (`ELANNet + YOLOXHead` anchor-free, `32.9M`, `378.18 MB` gồm cả optimizer state) | Thiếu `loguru` trong `requirements.txt`, gọi `torch.load` thiếu `weights_only=False` trên PyTorch 2.6+, checkpoint chứa ~262 MB buffer optimizer. | Cài nhẹ `yacs loguru`, nạp `ckpt['state_dict']` với `weights_only=False` rồi giải phóng ngay `ckpt`; giữ đúng `RGB + ImageNet Normalize` và cắt động `pad_h, pad_w`. |
| **Cả hai mô hình** | Đầu vào chuẩn `384 x 640` (letterbox từ KITTI `1242 x 375`) | Cả hai kiến trúc đều phụ thuộc **hậu xử lý NMS** và **giải mã mặt nạ phân đoạn** (`argmax` + nội suy kích thước về ảnh gốc). Nếu chỉ đo `model(x)` sẽ bỏ sót chi phí hậu xử lý thực tế. | Bắt buộc tách bạch và đo đủ 3 pha: `Preprocess`, `Network Forward`, và `Postprocess (NMS + Mask Resize)` với `torch.cuda.synchronize()`. |

---

## 3. Hai Cái Bẫy Phương Pháp Luận Cần Tránh Trước Hội Đồng Phản Biện Q1

### 3.1. Bẫy So Sánh Không Đối Xứng Trình Biên Dịch (Compiler Asymmetry)
- Hệ thống đề xuất chạy `YOLOv10s` trên **TensorRT FP16** và `Depth Anything V2` trên **ONNX Runtime CUDA Mixed-FP16**.
- **Nguyên tắc bắt buộc**: Tuyệt đối không chạy `YOLOPv2` / `HybridNets` ở chế độ PyTorch `FP32` rồi kết luận hệ thống đề xuất nhanh hơn.
- Phải đo cả hai đối thủ tối thiểu ở chế độ **`FP16`** trên cùng GPU Tesla T4 (và bổ sung cột **`ORT-CUDA FP16`** nếu xuất ONNX thành công), khóa cứng cùng giao thức: `batch_size = 1`, `warmup = 10` khung, `torch.cuda.synchronize()`, và `torch.cuda.reset_peak_memory_stats()` trước mỗi lần đo.

### 3.2. Bẫy Lệch Hệ Lớp Đối Tượng & Khác Biệt Nhiệm Vụ (2D vs. 3D Metric ADAS)
- **Tốc độ 2D thuần**: Ở chế độ nguyên bản (chỉ có 2D, không có Depth/TTC/Clothoid 3D), `YOLOPv2` có thể có độ trễ thấp hơn tổng chuỗi 3D của hệ thống đề xuất — điều này hoàn toàn hợp lý về mặt vật lý vì nó không có mô-đun đo cự ly mét.
- **Lệch phân loại lớp (Class Taxonomy)**: Trọng số chính thức của `YOLOPv2` và `HybridNets` chỉ phát hiện **1 lớp gộp phương tiện (`Vehicle / Car`)**, hoàn toàn không phát hiện người đi bộ (`Pedestrian`) hay người đi xe đạp (`Cyclist` / VRU).
- **Thiết kế đối chứng công bằng tuyệt đối (Apples-to-Apples)**:
  1. **Tách rõ Kịch bản A (Native 2D)** và **Kịch bản B (Augmented Fair ADAS)** — trong Kịch bản B, ghép chính `StandaloneByteTracker` + `Depth Anything V2 ViT-S (ORT-CUDA)` của hệ thống đề xuất vào sau `YOLOPv2` và `HybridNets` để mọi ứng viên đều có đủ năng lực tính cự ly mét và TTC.
  2. **Chấm bám vết công bằng trên `Car Only`**: Đối chiếu `Car Only MOTA / IDF1 / HOTA` trên đủ `21/21` chuỗi (`30,601` nhãn GT) với mốc `58.57% / 74.41% / 62.95%` của hệ thống đề xuất, đồng thời báo cáo minh bạch `Pedestrian Recall = 0.00%` (lỗ hổng an toàn VRU của trọng số 1 lớp).
  3. **Đối chiếu trực tiếp khả năng lọc cảnh báo giả làn kề (Adjacent-Lane False FCW)**: Dùng mặt nạ `Drivable Area 2D` của `YOLOPv2` và `HybridNets` làm cổng lọc FCW trên `7,590` mục tiêu làn kề ($|X| \in [1.4, 4.0]\text{ m}$, $Z \le 25\text{ m}$) và so trực tiếp với tỷ lệ triệt tiêu **`98.73%`** (`2,905 -> 37`) của động cơ `Clothoid 3D` đề xuất.

---

## 4. Quy Trình Thực Hiện 5 Bước Khép Kín Trên Kaggle Tesla T4

### Bước 1 — Khởi Tạo Notebook Độc Lập (`benchmark_yolopv2_hybridnets_t4.ipynb`)
- Môi trường: Kaggle Notebook sử dụng GPU **NVIDIA Tesla T4 (16 GB)**, đính kèm bộ dữ liệu **21/21 chuỗi KITTI Tracking (`8,008` khung hình)** đồng nhất với mốc `v6.0`.
- Tải trọng số chính thức `yolopv2.pt` (`CAIC-AD/YOLOPv2`) và `hybridnets.pth` (`datvuthanh/HybridNets`), tính và lưu mã băm `SHA-256` của từng tệp trọng số vào manifest.
- Hỗ trợ cờ `DRY_RUN = True` (chạy 3–5 khung kiểm tra cú pháp & shape tensor) và `DRY_RUN = False` (chạy 100% `8,008` khung không cắt xén).

### Bước 2 — Khóa Giao Thức Đo Hiệu Năng Đồng Nhất (Same-GPU Protocol)
- Chuẩn hóa đầu vào `384 x 640` letterbox từ ảnh KITTI `1242 x 375`, `batch_size = 1`, `FP16`, `warmup = 10` khung đầu không tính vào thống kê.
- Bắt buộc đồng bộ GPU (`torch.cuda.synchronize()`) trước và sau từng pha để tách đúng:
  - `preprocess_ms`
  - `forward_ms`
  - `postprocess_ms` (NMS + giải mã/resize mặt nạ làn & vùng lái)
  - `total_latency_ms` (`Mean`, `P95`), `FPS`, và `Peak VRAM (MB)` (đo sau `torch.cuda.reset_peak_memory_stats()`).

### Bước 3 — Chạy 2 Kịch Bản Đối Chứng Trên Đủ 21/21 Chuỗi KITTI (`8,008` Khung)
- **Kịch bản A — Native 2D Standalone**:
  - `YOLOPv2 (FP16)`: đo `Mean / P95 Latency`, `FPS`, `Peak VRAM`.
  - `HybridNets (FP16)`: đo `Mean / P95 Latency`, `FPS`, `Peak VRAM`.
- **Kịch bản B — Augmented Fair ADAS (Đủ năng lực Metric Depth + TTC + FCW)**:
  - `YOLOPv2 + StandaloneByteTracker + DA-V2 ViT-S (ORT-CUDA)`
  - `HybridNets + StandaloneByteTracker + DA-V2 ViT-S (ORT-CUDA)`
  - Ghi nhận đồng thời:
    1. Tổng `Mean / P95 Latency (ms)`, `FPS`, `Peak VRAM (MB)`.
    2. `Car Only MOTA / IDF1 / HOTA / ID_Sw` (TrackEval chuẩn trên `30,601` GT) và `Pedestrian Recall = 0.00%`.
    3. Kết quả 3D GT FCW (`Precision / Recall / F1 / Specificity`) và số lượng **Adjacent-Lane False FCW** trên `7,590` mục tiêu làn kề khi dùng `Drivable Area 2D Mask` làm cổng lọc.

### Bước 4 — Niêm Phong Artifact Thực Nghiệm (Zero-Mock Provenance)
- Xuất đầy đủ tệp chứng thực nguyên bản lưu về `/KLTN-ADAS/Research_paper/data/`:
  - `baseline_comparison_t4_report.json` (tổng hợp toàn bộ số liệu thực đo Kịch bản A & B).
  - `baseline_comparison_per_frame.csv` (log độ trễ từng khung trên `8,008` khung).
  - `run_manifest_baselines_t4.json` (môi trường PyTorch/CUDA/GPU, `seed`, mã băm `SHA-256` trọng số).
  - `SHA256SUMS.txt`.

### Bước 5 — Tích Hợp Kết Quả Vào Bài Báo Khoa Học
- Cập nhật `Table 10` và `Figure 9` trong các tệp LaTeX (`/KLTN-ADAS/Research_paper/standalone_article.tex`, `standalone_1col.tex`, `sn-article.tex`) và script vẽ hình `generate_report_figures.py`:
  - Chuyển nhãn `YOLOPv2` và `HybridNets` từ `[Ref]` sang **`[Measured T4]`**.
  - Bổ sung 2 dòng đối chứng công bằng **`YOLOPv2 + DA-V2 [Measured T4]`** và **`HybridNets + DA-V2 [Measured T4]`**.
- Cập nhật Mục `6.2 (Limitations)` ghi nhận đã hoàn tất đối chứng trực tiếp cùng GPU Tesla T4, chỉ còn ranh giới phần cứng Jetson Orin Nano vật lý.
- Chạy kiểm toán đầy đủ: `python Research_paper/audit_research_paper.py --audit-all --strict` và `python scripts/audit_adas_rules.py` (cả hai đạt mã thoát `0`).

---

## 5. Khuyến Nghị Sử Dụng Theo Mục Tiêu

- **Đối với Bài báo Tạp chí Quốc tế (Q1/Q2)**: Rất nên thực hiện trọn bộ 5 bước trên để chuyển bảng so sánh hệ thống sang 100% thực đo đồng GPU trên `8,008` khung hình.
- **Đối với Hồ sơ Bảo vệ Khóa luận Tốt nghiệp (`Review_3/`)**: Bộ hồ sơ `v6.0` hiện tại (`8,008` khung + 9 biến thể ablation + 11 cổng vi sai + `adas_app v1.0.0`) đã hoàn chỉnh và đồng bộ 100%; có thể triển khai riêng nhánh thực nghiệm này cho bài báo mà không làm xáo trộn hồ sơ bảo vệ đã khóa.
