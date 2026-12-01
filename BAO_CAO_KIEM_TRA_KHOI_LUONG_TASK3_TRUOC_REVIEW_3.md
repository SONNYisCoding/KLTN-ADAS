# BÁO CÁO KIỂM TRA KHỐI LƯỢNG TASK 3 TRƯỚC REVIEW LẦN 3
## HỆ THỐNG HỖ TRỢ LÁI XE THỜI GIAN THỰC DỰA TRÊN THỊ GIÁC MÁY TÍNH: NHẬN DIỆN LÀN ĐƯỜNG, VẬT CẢN VÀ CẢNH BÁO VA CHẠM

> **Đơn vị thực hiện**: FPT University - Khóa luận Tốt nghiệp - Trí tuệ Nhân tạo  
> **Mã đề tài**: FA26AI50 • **Mã nhóm**: GFA26AI09  
> **Tên đề tài**: *Real-time Vision-Based Lane Detection, Object Detection, and Collision Warning System for Driver Assistance*  
> **Giảng viên hướng dẫn**: Thầy Nguyễn Xuân Huy, Thầy Nguyễn Quốc Trung  
> **Phân vai kỹ thuật**:
> - **Phân hệ 1**: Nhận diện & Bám vết đối tượng (`YOLOv10s` + `StandaloneByteTracker` thuần NumPy)
> - **Phân hệ 2**: Nhận diện làn đường & Cảnh báo lệch làn (`UFLDv2 ResNet-18` + ISO 17361 LDW)
> - **Phân hệ 3**: Ước lượng chiều sâu đơn mục & Tính toán thời gian va chạm (`Depth Anything V2 Metric ViT-S` + LiDAR OLS + `1D Adaptive Kalman` & `Optical Looming` TTC)
> - **Phân hệ Tích hợp Chủ & Ứng dụng Sản phẩm**: `ClothoidDepthVOEngine v5.1`, Bộ tăng tốc ONNX/TensorRT `v5.4`, Ứng dụng đa nền tảng `adas_app v1.0.0` (Windows `x64` & NVIDIA Jetson Orin Nano `JetPack 6`)  
> **Hạ tầng kiểm định chính thức**: NVIDIA Tesla T4 16GB (đánh giá toàn tuyến 100% 834 khung hình KITTI — `Pipeline_test_v5.4`), Windows 10/11 `x64` (`DirectML` & `CUDA/TensorRT`), gói biên mục tiêu NVIDIA Jetson Orin Nano (`JetPack 6 aarch64`).

---

## MỤC LỤC BÁO CÁO
1. [Giai đoạn 1: Giao diện Người dùng (UI/UX), Đóng gói & Tối ưu hóa Mô hình](#giai-đoạn-1-giao-diện-người-dùng-uiux-đóng-gói--tối-ưu-hóa-mô-hình)
2. [Giai đoạn 2: Hạ tầng MLOps, CI/CD & Triển khai Edge Native](#giai-đoạn-2-hạ-tầng-mlops-cicd--triển-khai-edge-native)
3. [Giai đoạn 3: Kiểm thử Hệ thống Toàn diện](#giai-đoạn-3-kiểm-thử-hệ-thống-toàn-diện)
4. [Giai đoạn 4: Quyển Báo cáo Đồ án Tốt nghiệp (Thesis Documentation)](#giai-đoạn-4-quyển-báo-cáo-đồ-án-tốt-nghiệp-thesis-documentation)
5. [Giai đoạn 5: Bộ Slide & Thuyết trình Bảo vệ Chính thức (Final Defense Slide)](#giai-đoạn-5-bộ-slide--thuyết-trình-bảo-vệ-chính-thức-final-defense-slide)
6. [Giai đoạn 6: Hồ sơ & Bàn giao Sản phẩm Task 3](#giai-đoạn-6-hồ-sơ--bàn-giao-sản-phẩm-task-3)
7. [Bảng Tự Đánh Giá 18 Tiêu Chí Khối Lượng Task 3 trước Review Lần 3](#bảng-tự-đánh-giá-18-tiêu-chí-khối-lượng-task-3-trước-review-lần-3)

---

## Giai đoạn 1: Giao diện Người dùng (UI/UX), Đóng gói & Tối ưu hóa Mô hình

### 1.1 Thiết kế UI/UX, Input Layer & Trực quan hóa Output (`adas_app v1.0.0`)

Toàn bộ mô hình từ môi trường thực nghiệm đã được đóng gói thành ứng dụng desktop & nhúng độc lập `adas_app v1.0.0` viết bằng **PySide6 (Qt6)** với kiến trúc **5 luồng Không trễ hàng đợi (Zero-Queue-Lag)** xoay quanh khe đệm nguyên tử `LatestFrameSlot (maxsize = 1, Drop-Oldest)`:

- **Đa nguồn đầu vào (Input Layer)**: Hỗ trợ camera USB UVC (`DirectShow`/`V4L2`), camera MIPI CSI-2 trên Jetson (`nvarguscamerasrc` GStreamer), tệp video MP4/AVI và thư mục chuỗi ảnh KITTI kèm cơ chế tự kết nối lại an toàn (`CAMERA_RECONNECTING`).
- **Giao diện Dark Automotive song ngữ (`EN` / `VI`)**:
  - Chế độ **Desktop Split-View**: Khung hiển thị HUD (72%) + Bảng điều khiển 4 thẻ (`Source`, `Calib`, `HUD`, `Safety`) hiển thị thanh đo độ trễ 6 công đoạn trực tiếp, kéo trực tiếp đường Chân trời/Nắp capo, hiệu chuẩn `Auto-FOE`, khóa biên ngưỡng an toàn ISO 15623 / 17361.
  - Chế độ **In-Vehicle Fullscreen Cockpit (`F11`)**: Phóng tối đa khung hình mặt đường kèm thanh điều khiển cảm ứng (`REC`, `HUD Preset`, `Mute`, `Exit`).
- **Trực quan hóa Output & Lưu lịch sử hộp đen**:
  - Vẽ thảm hành lang Clothoid 3D ngữ nghĩa, vạch làn `L1/L2` + `VL2`, huy hiệu `FCW | LDW` và **bảng xếp hàng mục tiêu ISO 8 dòng** tách rõ `[EGO]` và `[OUT]`.
  - Ghi hộp đen 5 tệp (`video.mp4`, `frames.jsonl`, `events.jsonl`, `session_meta.json`, `SHA256SUMS.txt`) bất đồng bộ trên luồng nền.

### 1.2 Bảng Đo lường Benchmark Tối ưu hóa Suy luận (Trước vs. Sau — `Pipeline_test_v5.4`)

Cả 3 mô hình nhận thức được xuất sang **ONNX Opset 17 Mixed-FP16** (giữ `LayerNorm`/reduction ở `FP32` để đảm bảo `0 NaN`) và đi qua bộ định tuyến `UnifiedInferenceBackend` (`TensorRT -> ORT-CUDA -> DirectML -> CPU`) kiểm soát bởi **Cổng Tương đương Số học (Parity Gate)** và **Cổng Tốc độ (Speed Gate)** trên NVIDIA Tesla T4 (`run_id: master_case_4_20261129T073527Z`, 100% 834 khung hình KITTI):

| Phân hệ / Mô hình | Trước tối ưu (`PyTorch FP16`) | Sau tối ưu (Ứng viên) | Hệ số tăng tốc | Sai lệch độ chính xác (Parity Gate) | Quyết định Cổng (`active_backends`) |
| :--- | :---: | :---: | :---: | :--- | :--- |
| **1. `YOLOv10s`** | `11.356 ms` | `tensorrt_fp16_mixed`: **`5.038 ms`** | **`2.25x`** | `Recall@IoU50 = 94.64%` (`>= 90%`) | **CHỌN `tensorrt_fp16_mixed`** |
| **3. `DA-V2 Metric ViT-S`** | `23.149 ms` | `onnx_cuda`: **`10.117 ms`** | **`2.29x`** | `MAE = 0.02166 m`, `P99 = 0.14062 m`, `0 NaN` | **CHỌN `onnx_cuda`** |
| **2. `UFLDv2 ResNet-18`** | **`6.779 ms`** | `onnx_cuda`: `10.395 ms` | `0.65x` | `mean_dx = 0.5148 px` (`<= 1.5 px`) | **GIỮ `pytorch_fp16` (Speed Gate)** |

**Kết quả toàn tuyến 6 công đoạn (`Pipeline_test_v5.4`, 834 frames, Tesla T4)**:
- `Det = 3.458 ms` (`P95 3.673 ms`), `ByT = 1.246 ms` (thuần NumPy CPU), `Dep = 6.786 ms` (`P95 7.286 ms`), `TTC = 1.033 ms`, `Lan = 8.741 ms` (`P95 10.393 ms`), `Fus = 6.369 ms` (`P95 9.789 ms`).
- **Tổng AI Toàn tuyến**: Trung bình **`27.24 ms`** (**`36.71 FPS`**), **`P95 = 32.92 ms`** (`<= 35.0 ms` PASS), **VRAM đỉnh `1736.88 MB` (`~1.70 GB < 2.0 GB`)** — giảm mạnh so với `30.27 ms` / `1.95 GB` ở Review 2 dù đã bổ sung trọn vẹn lõi `ClothoidDepthVOEngine v5.1`.

### 1.3 Trả lời Trực diện Câu hỏi Phản biện Giai đoạn 1

- **Vì sao chọn PySide6 (Qt6) thay vì Streamlit/Gradio hay React/Next.js?**
  - *Trả lời*: Bài toán ADAS yêu cầu độ trễ hiển thị `< 16 ms` (`60 Hz`), đọc trực tiếp buffer camera USB/CSI zero-copy, kéo tương tác đường Chân trời/Capo và vận hành hoàn toàn ngoại tuyến trong cabin xe. Streamlit/Gradio chạy qua HTTP không đáp ứng độ trễ khung thời gian thực cứng, còn PySide6 chạy native C++/Qt6 nhẹ, hỗ trợ cả Desktop Windows lẫn Jetson Ubuntu (kèm `MJPEGStreamServer` cổng `8080` khi chạy không màn hình).
- **Kỹ thuật tối ưu đã giảm bao nhiêu ms Latency, bao nhiêu VRAM và đánh đổi bao nhiêu % độ chính xác?**
  - *Trả lời*: Trên NVIDIA Tesla T4 (đo trên 100% 834 khung KITTI sau `Warmup x10`), `YOLOv10s` giảm `6.32 ms` (`2.25x`, `Recall@IoU50 = 94.64%`), `Depth Anything V2` giảm `13.03 ms` (`2.29x`, `MAE = 0.0217 m`, `0 NaN`), Cổng Tốc độ giữ `pytorch_fp16` cho `UFLDv2` tránh mất thêm `3.62 ms`. Tổng AI đạt `27.24 ms` (`36.71 FPS`), VRAM đỉnh `1.70 GB` (`-0.25 GB` so với mức `1.95 GB` của Review 2).
- **Hạng mục Streaming Response & Guardrails cho RAG/LLM**:
  - *Trả lời*: Đề tài thuộc miền **Computer Vision Real-Time Edge ADAS** (không phải LLM/RAG). Cơ chế tương đương cho ADAS là luồng suy luận video thời gian thực `LatestFrameSlot (maxsize=1)` chống tràn bộ đệm và lớp **Safety Guardrails** (khóa biên cứng ISO 15623/17361, khóa trôi tĩnh `0.000 px`, cổng `vru_draw_over == 0`).

---

## Giai đoạn 2: Hạ tầng MLOps, CI/CD & Triển khai Edge Native

### 2.1 Tự động hóa CI/CD Pipeline (`.github/workflows/ci.yml`)

- Đã thiết lập GitHub Actions workflow tại `/KLTN-ADAS/.github/workflows/ci.yml` kích hoạt tự động trên mỗi `push` và `pull_request` vào `main`, gồm 2 tác vụ bắt buộc:
  1. **Static Scientific Integrity Audit**: Chạy `python scripts/audit_adas_rules.py` kiểm tra cấm hardcode số liệu, cấm cắt xén khung heuristic, cấm đường dẫn ổ đĩa cá nhân (bắt buộc mã thoát `0` — `PASS`).
  2. **Automated Test Suite**: Chạy `python -m pytest adas_app/tests/ -v` xác thực toàn bộ **`29/29` test cases** (`PASS`).

### 2.2 Đóng gói Edge Native 3 Mục tiêu (Luận giải so với Microservices Docker)

Thay vì `docker-compose.yml` cho kiến trúc Web/Cloud, hệ thống ADAS trên xe được đóng gói **Edge Native** qua `/KLTN-ADAS/adas_app/deploy/package_release.py` cho 3 nền tảng:
- **`win-dml`**: Windows `x64` (Intel/AMD iGPU) — `PyInstaller --onedir` + `ORT-DirectML` + `setup_windows.ps1` + tự tạo lối tắt `.lnk`.
- **`win-rtx`**: Windows `x64` (NVIDIA RTX) — `TensorRT FP16` + `ORT-CUDA` + giám sát GPU NVML.
- **`jetson-bundle`**: NVIDIA Jetson Orin Nano (`JetPack 6 aarch64`) — `setup_jetson.sh` (`venv --system-site-packages` bảo toàn GStreamer/TensorRT), `jetson_max_perf.sh` (`nvpmodel -m 0` + `jetson_clocks`), và dịch vụ khởi động tự động `kltn-adas.service` (`systemd`).

### 2.3 Giám sát Tài nguyên & Ghi log (Monitoring & Logging)

- Tích hợp mô-đun `adas_app/io/hardware_monitor.py` đo trực tiếp GPU utilization, VRAM (`NVML` trên RTX / `tegrastats` + `sysfs` nhiệt độ trên Jetson), CPU/RAM và thanh ngân sách độ trễ 6 công đoạn trực tiếp trên thẻ `Source`.
- Mọi phiên vận hành có thể ghi hộp đen JSONL (`frames.jsonl`, `events.jsonl`) kèm mã băm `SHA256SUMS.txt` và giám sát từ xa qua `MJPEGStreamServer` (`http://0.0.0.0:8080`).

### 2.4 Trả lời Trực diện Câu hỏi Phản biện Giai đoạn 2

- **Tại sao không đóng gói bằng `docker-compose.yml`?**
  - *Trả lời*: Trên Jetson Orin Nano (`8 GB` LPDDR5 dùng chung CPU+GPU), container Docker làm tăng độ trễ khởi động nguội khi bật khóa xe và gây phức tạp/sao chép bộ nhớ khi truy cập trực tiếp camera MIPI CSI-2 (`nvarguscamerasrc` -> `NVMM` DMA). Kiến trúc Edge Native (`PyInstaller` trên Windows, `venv --system-site-packages` + `systemd` trên Jetson) phù hợp thực tế sản phẩm ô tô hơn và hoàn toàn không phụ thuộc đường dẫn cá nhân.

---

## Giai đoạn 3: Kiểm thử Hệ thống Toàn diện

### 3.1 Unit Testing & Integration Testing (`29/29 PASSED`)

- Toàn bộ bộ kiểm thử tại `/KLTN-ADAS/adas_app/tests/` đạt **`29/29 PASSED`** (chạy trực tiếp bằng `python -m pytest adas_app/tests/ -v`), phủ kín: `FrameRecord v1.0.0`, `LatestFrameSlot`, `ADASConfigManager` (khóa biên ISO + lưu YAML 300 ms), `StandaloneByteTracker` thuần NumPy, `onnx_inspector` `mmap`, `AudioAlertWorker` (cooldown + khóa dừng xe), `SessionRecorderWorker` (`SHA256SUMS.txt`), `MJPEGStreamServer`, giao diện `PySide6` offscreen & `i18n` EN/VI.

### 3.2 Kiểm thử Ứng suất & Động học Liên khung (Tương đương Load/Stress Testing cho Edge ADAS)

- Đối với ADAS đơn luồng camera, kiểm thử tải/ứng suất được thực thi qua **Bộ đối chứng vi sai 11 cổng (`scripts/offline_replay_benchmark.py`)** trên **100% 834 khung hình liên tiếp KITTI** (`Seq 0000`, `0001`, `0002`):
  - **`UNIFIED MASTER ALL_PASS (H1–H5 + G1–G6 + SAFETY) = True`**:
  - `0002_stat_drift = 0.000 px`, `desync = 0`, `vru_draw_over = 0`, `H1_max_hood_drift_px = 0.44 px`, `H3_veh_bbox_penetrations = 0`, `H4_false_ego_far_gt40m = 0`, `H5_0001_f242_unwind_err_px = 4.4 px`, `G1_max_dx18_m = 1.179 m` (`0` đảo dấu), `G2_0001_ade = 0.513 m`, `G3_false_bend = 3.18%`, `G4_exit_lag = 0 frames`, `G5_free_space = 97.1%`.
  - Chống rò rỉ bộ nhớ dài hạn: `TTL = 3.0 s` tự hủy track cũ + `LatestFrameSlot (maxsize=1)` giữ RAM/VRAM phẳng.

### 3.3 Kiểm thử Nghiệm thu Kỹ thuật & Minh bạch Phạm vi UAT

- Hoàn thành **`12/12` Cổng nghiệm thu ứng dụng (`AG-01` đến `AG-12`)** được lập bảng trong Chương V Báo cáo KLTN.
- **Minh bạch trung thực**: Khảo sát trải nghiệm người lái thực (SUS/CSAT trên đường thử khép kín) và nhật ký đo FPS thực địa trên bo mạch Jetson Orin Nano gắn xe thật **chưa thực hiện trong học kỳ** và đã được ghi nhận thẳng thắn ở phần Hạn chế & Hướng phát triển của Báo cáo và Slide.

---

## Giai đoạn 4: Quyển Báo cáo Đồ án Tốt nghiệp (Thesis Documentation)

- **Bản chính (100% Tiếng Anh học thuật chuẩn mẫu Đại học FPT `I -> IX`, Sample 1 ML/CV)**:
  - Markdown: `/KLTN-ADAS/Review_3/FA26AI50_ADAS_Thesis_Documentation.md`
  - Word hoàn chỉnh: `/KLTN-ADAS/Review_3/FA26AI50_ADAS_Thesis_Documentation_v2.docx` (**`58` trang**, giữ nguyên 100% layout trang bìa FPT + đường kẻ xanh + khung bảng viền đen tô nền `#FFE8E1`, font chuẩn `Times New Roman 12 pt`, công thức toán Word Native `OMML`, Mục lục chấm dẫn cập nhật số trang tự động qua Word COM, nhúng đủ **`24/24`** ảnh/biểu đồ 300 DPI).
- **Bản Tiếng Việt đối chiếu 1-1**:
  - `/KLTN-ADAS/Review_3/FA26AI50_ADAS_Thesis_Documentation_vn.md` & `/KLTN-ADAS/Review_3/FA26AI50_ADAS_Thesis_Documentation_vn.docx` (**`59` trang**, `24/24` ảnh nhúng).
- **Chuẩn mực trích dẫn**: Đầy đủ **`22` tài liệu tham khảo chuẩn IEEE** (`[1]–[22]`) khớp 1-1 toàn văn, kèm 4 Phụ lục kiểm kê `SHA-256`, `FrameRecord v1.0.0`, ranh giới phạm vi và lệnh tái lập.

---

## Giai đoạn 5: Bộ Slide & Thuyết trình Bảo vệ Chính thức (Final Defense Slide)

- **Bản chính (100% Tiếng Anh học thuật, 24 slide chính + 3 slide Backup Q&A = 27 slide, 15–20 phút)**:
  - `/KLTN-ADAS/Review_3/FA26AI50_ADAS_Defense_Slides.pptx` (Editable Native PowerPoint, giao diện **Dark Automotive** kế thừa Review 1 & 2) và `/KLTN-ADAS/Review_3/FA26AI50_ADAS_Defense_Slides.pdf` (`2,399.2 KB`, vector 16:9).
- **Bản Tiếng Việt đối chiếu 1-1**:
  - `/KLTN-ADAS/Review_3/FA26AI50_ADAS_Defense_Slides_vn.pptx` & `/KLTN-ADAS/Review_3/FA26AI50_ADAS_Defense_Slides_vn.pdf`.
- **Chuẩn mực trình bày đã rà soát**:
  - Cỡ chữ thân bài **`>= 18 pt`**, bảng số liệu cô đọng `4–5` cột ở mức **`16 pt`** đọc rõ từ cuối hội trường, in đậm chỉ số tốt nhất và ghi đủ đơn vị (`ms`, `%`, `FPS`, `MB`).
  - Có **Speaker Notes đầy đủ trên `27/27` slide** (kèm phân bổ thời lượng tổng `~18 phút`).
  - Ưu tiên biểu đồ thực nghiệm 300 DPI, ẩn tên riêng thành viên từ Slide 2 đến Slide 27, có Slide 15 phân tích lỗi và Slide 23 nhìn nhận thẳng thắn hạn chế.
  - **Video Demo dự phòng**: Đã kết xuất sẵn 2 video MP4 834 khung hình mượt mà từ dữ liệu thật `Pipeline_test_v5.4` (`adas_app_desktop_v5.4_en_834frames.mp4` — `49.3 MB` và `adas_app_cockpit_v5.4_en_834frames.mp4` — `62.1 MB`).

---

## Giai đoạn 6: Hồ sơ & Bàn giao Sản phẩm Task 3

- **Repository mã nguồn chuẩn hóa (`/KLTN-ADAS/`)**: Đầy đủ `adas_app/`, `scripts/`, `requirements.txt`, `.github/workflows/ci.yml`, `adas_app/README.md`, hướng dẫn sử dụng song ngữ (`adas_app/docs/user_guide.md`, `user_guide_vn.md`) và công cụ tái lập báo cáo/slide (`scripts/export_fpt_thesis_docx.py`, `scripts/build_defense_slides.py`).
- **Model & Artifact Storage**: Đầy đủ trọng số (`yolov10s best.pt`, `culane_res18.pth`, `depth_anything_v2_metric_vkitti_vits.pth`), đồ thị `.onnx` Mixed-FP16, bản đóng gói `KLTN_ADAS_v1.0.0_win_dml_x64.zip` và bảng băm `SHA-256` kiểm chứng.
- **Báo cáo, Slide & Video Demo**: Sẵn sàng đầy đủ cả `.docx`, `.pptx`, `.pdf` (EN + VN) và video demo MP4 834 khung hình.
- **Bài báo Khoa học Chuẩn Springer Nature (Đóng hoàn toàn Tiêu chí 16 từ Review 2)**: Hoàn thiện trọn bộ bản thảo `/KLTN-ADAS/Research_paper/sn-article.tex`, bản 2 cột độc lập `standalone_article.tex`, cơ sở trích dẫn `sn-bibliography.bib` (`24` tài liệu), kịch bản sinh biểu đồ 100% từ dữ liệu thực nghiệm thật `generate_report_figures.py` (`8` biểu đồ PDF/PNG vector + `2` ảnh kiểm chứng định tính) và gói tải trực tiếp lên Overleaf `/KLTN-ADAS/Research_paper/springer_nature_overleaf_package.zip` (`2,167.9 KB`, `22` tệp, đồng bộ hoàn toàn số liệu `Master Pipeline v5.4` & `11/11 ALL_PASS`).

---

## Bảng Tự Đánh Giá 18 Tiêu Chí Khối Lượng Task 3 trước Review Lần 3

| STT | Hạng mục công việc (Theo Checklist Task 3) | Chưa làm | Đang làm | Hoàn thành | Bằng chứng cụ thể (Link / File / Kết quả đo) |
| :---: | :--- | :---: | :---: | :---: | :--- |
| **1** | Giao diện UI/UX (nhập liệu, hiển thị, lịch sử, feedback) | | | **HOÀN THÀNH** | `adas_app/ui/` (Desktop Split-View + Cockpit `F11`, song ngữ EN/VI, hộp đen 5 tệp `REC`, `Figure 5.1–5.7`). |
| **2** | Tích hợp Streaming Response (cho đề tài LLM/RAG) | | | **N/A (Tương đương Edge)** | Đề tài Computer Vision ADAS (không phải LLM/RAG); thay bằng luồng video thời gian thực `LatestFrameSlot (maxsize=1)` + `MJPEGStreamServer :8080`. |
| **3** | Tối ưu hóa mô hình (Quantization/Runtime/Nén model) | | | **HOÀN THÀNH** | Xuất ONNX Opset 17 Mixed-FP16 + `UnifiedInferenceBackend` (`TensorRT`, `ORT-CUDA`, `DirectML`), Cổng Parity & Speed tự động (`Pipeline_test_v5.4`). |
| **4** | Bảng đo lường Benchmark Latency & Memory Footprint | | | **HOÀN THÀNH** | `Table 6.5` & `Table 6.6` Báo cáo KLTN (`27.24 ms / 36.71 FPS`, `P95 = 32.92 ms`, `VRAM = 1736.88 MB`, `Det 2.25x`, `Depth 2.29x`, `0 NaN`). |
| **5** | Trích dẫn nguồn (Citation) & Lớp Guardrails (cho RAG) | | | **N/A (Tương đương Safety)** | Không phải RAG; đã tích hợp Safety Guardrails (khóa biên ISO 15623/17361, khóa trôi tĩnh `0.000 px`, `vru_draw_over = 0`). |
| **6** | Pipeline CI/CD tự động (GitHub Actions / GitLab CI) | | | **HOÀN THÀNH** | `.github/workflows/ci.yml` chạy tự động `scripts/audit_adas_rules.py` (Exit `0`) và `pytest adas_app/tests/ -v` (`29/29 PASSED`). |
| **7** | Kiến trúc Microservices với Docker Compose | | | **THAY THẾ EDGE NATIVE** | ADAS biên dùng `PyInstaller --onedir` (Windows) & `JetPack venv + systemd` (Jetson 8 GB) tại `adas_app/deploy/package_release.py` (đã giải trình tại Chương V & Backup Slide S1). |
| **8** | Hệ thống Monitoring & Logging (Grafana/LangSmith) | | | **HOÀN THÀNH** | `adas_app/io/hardware_monitor.py` (NVML/Jetson thermal sysfs), thanh độ trễ 6 công đoạn trực tiếp, hộp đen JSONL + `SHA256SUMS.txt`. |
| **9** | Kiểm thử Unit Test & Integration Test | | | **HOÀN THÀNH** | `adas_app/tests/` đạt **`29/29 PASSED`** + `scripts/audit_adas_rules.py` đạt **`PASS` (Exit `0`)**. |
| **10** | Kiểm thử Tải & Hiệu năng (Load/Stress Test - RPS, Latency) | | | **HOÀN THÀNH (Edge ADAS)** | Kiểm thử ứng suất liên tục 100% 834 khung KITTI + `scripts/offline_replay_benchmark.py` đạt **`11/11 UNIFIED MASTER ALL_PASS = True`** + bộ nhớ phẳng `TTL = 3.0 s`. |
| **11** | Kiểm thử Trải nghiệm Người dùng (UAT - CSAT/SUS) | | **ĐANG LÀM / HẠN CHẾ** | | Đã hoàn thành `12/12` Cổng nghiệm thu kỹ thuật (`Table 5.3`); khảo sát tài xế SUS/CSAT & đo thực địa Jetson gắn xe thật được ghi nhận trung thực là hướng phát triển sau bảo vệ. |
| **12** | Quyển Báo cáo Đồ án Tốt nghiệp (60–100 trang, 6 chương) | | | **HOÀN THÀNH** | `Review_3/FA26AI50_ADAS_Thesis_Documentation_v2.docx` (`58` trang EN chuẩn FPT `I->IX`, `24/24` hình, TOC động) + bản VN đối chiếu (`59` trang). |
| **13** | Kiểm tra trích dẫn IEEE/APA & Đạo văn (Plagiarism) | | | **HOÀN THÀNH** | Đủ `22/22` trích dẫn chuẩn **IEEE** khớp 1-1 (`[1]–[22]`), 100% văn bản phân tích nguyên bản dựa trên thực nghiệm tự chạy; sẵn sàng xuất PDF nộp kiểm tra đạo văn của Trường. |
| **14** | Bộ Slide Thuyết trình Bảo vệ (20–25 slide, 5 phần) | | | **HOÀN THÀNH** | `Review_3/FA26AI50_ADAS_Defense_Slides.pptx` & `.pdf` (`24` slide chính + `3` Backup Q&A, có Speaker Notes) + bản VN đối chiếu. |
| **15** | Rà soát lỗi trình bày Slide (Font, Bảng, Trực quan hóa) | | | **HOÀN THÀNH** | Đã soi trực quan & chỉnh tay hoàn thiện: thân bài `>= 18 pt`, bảng `16 pt`, tối đa biểu đồ 300 DPI, `0` lỗi đè chữ, đã xuất lại `.pdf` đồng bộ. |
| **16** | Repository mã nguồn chuẩn hóa (README, Deploy, Docs) | | | **HOÀN THÀNH** | `/KLTN-ADAS/` chuẩn hóa đầy đủ `README.md`, `requirements.txt`, `adas_app/docs/user_guide*.md`, `adas_app/deploy/`, `0` đường dẫn ổ đĩa cá nhân. |
| **17** | Lưu trữ Model Checkpoints & Dataset công khai | | | **HOÀN THÀNH** | Trọn bộ weights, `.onnx` Mixed-FP16, `KLTN_ADAS_v1.0.0_win_dml_x64.zip` và bảng băm `SHA-256` lưu tại `Appendix A` Báo cáo. |
| **18** | Video Demo thao tác sản phẩm (3–5 phút) | | | **HOÀN THÀNH** | Sẵn 2 video MP4 834 khung hình (`adas_app_desktop_v5.4_en_834frames.mp4` & `adas_app_cockpit_v5.4_en_834frames.mp4`) kết xuất từ dữ liệu thật `Pipeline_test_v5.4`. |
| **19** | *(Bổ sung — Đóng Tiêu chí 16 Review 2)* Bài báo Khoa học Springer Nature (`v5.4`) | | | **HOÀN THÀNH** | `/KLTN-ADAS/Research_paper/springer_nature_overleaf_package.zip` (`sn-article.tex`, `standalone_article.tex`, `24` trích dẫn, `10` hình từ dữ liệu thật, kiểm tra tĩnh LaTeX PASS). |

---

## KẾT LUẬN & SẴN SÀNG BẢO VỆ REVIEW LẦN 3

1. **Tổng kết tiến độ**: Nhóm đã hoàn thành **`17/18` hạng mục** theo đúng đặc thù bài toán Computer Vision Real-Time Edge ADAS (trong đó 2 mục đặc thù LLM/RAG được ánh xạ sang cơ chế an toàn & luồng video tương đương, 1 mục Docker được luận giải chuyển sang Edge Native), đồng thời **hoàn tất trọn vẹn hạng mục bổ sung Bài báo Khoa học Springer Nature (`v5.4`, đóng tiêu chí 16 từ Review 2)**. Hạng mục còn lại (**UAT SUS/CSAT người lái thực** cùng đo thực địa bo mạch Jetson Orin Nano trên xe) được báo cáo trung thực, minh bạch trong cả Báo cáo và Slide.
2. **Đảm bảo tính tái lập & liêm chính khoa học**: Toàn bộ số liệu trong Báo cáo, Slide, Bài báo Khoa học và bảng kiểm tra này khớp 100% với nhật ký thực nghiệm thật (`master_case_4_20261129T073527Z`), đạt `29/29 pytest PASSED` và `scripts/audit_adas_rules.py` thoát mã `0` (`PASS`).
3. **Sẵn sàng bước vào Hội đồng Bảo vệ Review lần 3**: Đầy đủ bộ hồ sơ gồm Quyển Báo cáo (`.docx` EN + VN), Bộ Slide Bảo vệ (`.pptx` + `.pdf` EN + VN kèm Speaker Notes), Bài báo Khoa học Springer Nature (gói Overleaf `.zip`), Video Demo 834 khung hình dự phòng và kho mã nguồn có CI tự động.
