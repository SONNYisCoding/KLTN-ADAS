# Hướng Dẫn Sử Dụng KLTN-ADAS — Tài Liệu Vận Hành Từng Bước

> **Ngôn ngữ**: [English](user_guide.md) | **Tiếng Việt**  
> **Ứng dụng**: `adas_app` v1.0.0 — Hệ thống ADAS Cảnh báo Va chạm & Chệch làn Thời gian thực (Windows x64 & NVIDIA Jetson Orin Nano)

---

## Mục Lục
1. [Chuẩn Bị & Khởi Chạy Ứng Dụng](#1-chuẩn-bị--khởi-chạy-ứng-dụng)
2. [Bước 1 — Chọn Hồ Sơ Xe, Ngôn Ngữ & Nguồn Hình Ảnh Đầu Vào](#2-bước-1--chọn-hồ-sơ-xe-ngôn-ngữ--nguồn-hình-ảnh-đầu-vào)
3. [Bước 2 — Khởi Chạy & Khởi Tạo Động Cơ Suy Luận](#3-bước-2--khởi-chạy--khởi-tạo-động-cơ-suy-luận)
4. [Bước 3 — Theo Dõi Trực Tiếp, Tạm Dừng/Tiếp Tục & Đọc Hiểu HUD](#4-bước-3--theo-dõi-trực-tiếp-tạm-dừngtiếp-tục--đọc-hiểu-hud)
5. [Bước 4 — Cân Chỉnh Camera & Thông Số Xe (Tab `Calib / Cân chỉnh`)](#5-bước-4--cân-chỉnh-camera--thông-số-xe-tab-calib--cân-chỉnh)
6. [Bước 5 — Tùy Biến Chế Độ HUD & Cột Mục Tiêu 3D (Tab `HUD`)](#6-bước-5--tùy-biến-chế-độ-hud--cột-mục-tiêu-3d-tab-hud)
7. [Bước 6 — Điều Chỉnh Ngưỡng An Toàn ISO (Tab `Safety / An toàn`)](#7-bước-6--điều-chỉnh-ngưỡng-an-toàn-iso-tab-safety--an-toàn)
8. [Bước 7 — Chế Độ Buồng Lái Toàn Màn Hình Trên Xe (`Cockpit — F11`)](#8-bước-7--chế-độ-buồng-lái-toàn-màn-hình-trên-xe-cockpit--f11)
9. [Bước 8 — Ghi Hộp Đen (`REC`), Chụp Nhanh & Chế Độ Không Màn Hình (`--headless`)](#9-bước-8--ghi-hộp-đen-rec-chụp-nhanh--chế-độ-không-màn-hình---headless)
10. [Bảng Tra Cứu Nhanh Phím Tắt](#10-bảng-tra-cứu-nhanh-phím-tắt)

---

## 1. Chuẩn Bị & Khởi Chạy Ứng Dụng

Trước khi mở ứng dụng, hãy bảo đảm:
1. Đã cài đặt môi trường bằng kịch bản tự động theo nền tảng:
   - **Windows 10/11 (`x64`)**: Chạy `.\adas_app\deploy\setup_windows.ps1` (tự động cài `onnxruntime-gpu` cho máy có NVIDIA RTX hoặc `onnxruntime-directml` cho laptop dùng DirectX 12).
   - **NVIDIA Jetson Orin Nano (`JetPack 5.x / 6.x`)**: Chạy `bash ./adas_app/deploy/setup_jetson.sh` và khóa xung tối đa bằng `sudo ./adas_app/deploy/jetson_max_perf.sh`.
2. Đã đặt đủ 3 tệp trọng số `.onnx` di động (`yolov10s_custom_640.onnx`, `depth_anything_v2_vits_154x518.onnx`, `ufldv2_culane_r18_320x1600.onnx`) vào thư mục `adas_app/models/exported_onnx/`.

Mở giao diện bàn làm việc kỹ thuật (Desktop Split-View):
```bash
python -m adas_app.main
```
Hoặc mở trực tiếp ở chế độ toàn màn hình gắn trên xe (`Cockpit`):
```bash
python -m adas_app.main --cockpit
```

---

## 2. Bước 1 — Chọn Hồ Sơ Xe, Ngôn Ngữ & Nguồn Hình Ảnh Đầu Vào

Khi `KLTN-ADAS` khởi động ở trạng thái sẵn sàng (`STOPPED`), chỉ nút **`▶ START` (`▶ CHẠY`)** màu xanh lá bật sáng để bấm; hai nút **`⏸ PAUSE`** và **`■ STOP`** được làm mờ khóa tránh bấm nhầm.

![Tab Nguồn và Phần cứng](media/03_tab_source_hardware.jpg)

1. **Chọn Hồ sơ Xe / Camera** (Thanh công cụ trên cùng — `Profile / Hồ sơ`):
   - `kitti_p2_calibrated`: Hồ sơ chuẩn đối chứng học thuật (`1242 x 375`, `10 Hz`, nội tham số KITTI P2).
   - `usb_dashcam_1080p_sedan`: Camera hành trình USB `16:9` `1920 x 1080` trên xe Sedan (`h_cam = 1.28 m`, `hood_cutoff_y_px = 880`).
   - `jetson_csi_720p_suv`: Camera MIPI CSI-2 `1280 x 720` trên Jetson lắp xe SUV (`h_cam = 1.68 m`, `hood_cutoff_y_px = 590`).
2. **Chọn Ngôn ngữ Hiển thị** (Thanh công cụ trên cùng — `Lang / Ngôn ngữ`):
   - Mặc định là **`EN — English`**. Bạn có thể chuyển sang **`VI — Tiếng Việt`** ngay lập tức mà không cần khởi động lại ứng dụng; ngôn ngữ được tự động lưu vào `.yaml` và giữ nguyên ngay cả khi đổi hồ sơ xe.
3. **Thiết lập Nguồn đầu vào** (Cột phải -> Tab **`Source / Nguồn`** -> `INPUT VIDEO SOURCE`):
   - **Loại nguồn (`Source type`)**: Chọn `USB Camera (UVC)`, `Jetson CSI Camera (NVMM)`, `Video File (.mp4 / .avi)` hoặc `Image Folder / KITTI Seq`.
   - **Thiết bị / Đường dẫn (`Device / Path`)**: Nhập số thứ tự camera (ví dụ `0`) hoặc bấm **`Browse...` (`Duyệt...`)** để chọn tệp video / thư mục chuỗi ảnh.
   - **Độ phân giải (`Resolution`)**: Đặt kích thước rộng × cao yêu cầu (áp dụng cho camera trực tiếp USB/CSI).
   - **Phát đúng tốc độ FPS gốc (`Native FPS pacing`)**: Bật để giữ nhịp phát đúng thời gian thực trên video/thư mục ảnh; tắt nếu muốn đo tốc độ xử lý tối đa.
   - **Tự lặp lại (`Loop video playback`)**: Tự động chạy lại từ đầu khi hết video hoặc chuỗi ảnh.
4. **Chọn Hậu cần Tăng tốc GPU** (`GPU ACCELERATION BACKEND`):
   - Giữ **`Auto Optimal (TRT -> CUDA -> DirectML)`** để hệ thống tự chọn hậu cần nhanh nhất, hoặc ưu tiên thủ công `TensorRT`, `ONNX CUDA` hay `ONNX DirectML`.
   - Bấm **`Verify / Rebuild Engine`** khi cập nhật driver GPU hoặc thay tệp `.onnx` mới.
5. **Theo dõi Ngân sách Độ trễ** (`REAL-TIME LATENCY BUDGET`):
   - Biểu đồ thanh ngang phân rã độ trễ 6 phân hệ (`Det`, `ByT`, `Dep`, `TTC`, `Lan`, `Fus`) đối chiếu trực tiếp với vạch đỏ **`35.0 ms`** (ngưỡng thời gian thực `>= 30 FPS` trên GPU).

---

## 3. Bước 2 — Khởi Chạy & Khởi Tạo Động Cơ Suy Luận

Bấm nút **`▶ START` (`▶ CHẠY`)** màu xanh lá trên thanh công cụ. Ở lần chạy đầu tiên trên thiết bị/hồ sơ mới, hộp thoại **Khởi tạo Động cơ Suy luận Thời gian thực** sẽ chạy trên luồng nền mà không làm treo giao diện:

![Hộp thoại Khởi tạo Động cơ và Warmup 10 vòng](media/01_engine_init_warmup.jpg)

1. **`[1/4] YOLOv10s BDD100K (one2one)`**: Nạp mô hình phát hiện vật thể không cần NMS (`[1, 300, 6]`).
2. **`[2/4] DepthAnythingV2 ViT-S`**: Nạp mô hình ước lượng độ sâu đơn mục theo mét (`[1, 3, 154, 518]`).
3. **`[3/4] StandaloneUFLDv2 ResNet-18`**: Nạp mô hình phát hiện vạch làn đường neo lai (`[1, 3, 320, 1600]`).
4. **`[4/4] Running Full-Pipeline Warmup x10...`**: Chạy 10 vòng làm nóng toàn đường ống để loại bỏ độ trễ gai ở khung hình đầu tiên.
   - Trên máy có TensorRT (NVIDIA RTX / Jetson Orin Nano), bước biên dịch `.engine` chỉ chạy **duy nhất 1 lần** và lưu đệm trong `adas_app/models/engine_cache/`.
   - Có thể bấm **`Fallback to ONNX Runtime`** nếu muốn bỏ qua biên dịch TensorRT tạm thời, hoặc **`Cancel`** để hủy.

---

## 4. Bước 3 — Theo Dõi Trực Tiếp, Tạm Dừng/Tiếp Tục & Đọc Hiểu HUD

Sau khi khởi tạo xong, luồng nhận thức và hiển thị HUD thời gian thực sẽ tự động chạy:

![Trạng thái Đang chạy, Tạm dừng và HUD chuẩn ISO](media/02_running_paused_controls.jpg)

### 4.1. Nút Điều Khiển Luồng & Chỉ Báo Trạng Thái
- **`● RUNNING` (`● ĐANG CHẠY`)**: Báo hiệu luồng suy luận đang hoạt động.
- **`⏸ PAUSE` / `▶ RESUME`** (chuyển nền cam nổi bật khi tạm dừng; phím tắt `Space`): Tạm dừng video hoặc chuỗi ảnh. Khi đang tạm dừng, mọi thao tác bật/tắt lớp HUD hoặc kéo vạch cân chỉnh sẽ **vẽ lại tức thời ngay trên khung hình tĩnh**.
- **`■ STOP` (`■ DỪNG`)** (sáng đỏ khi đang chạy): Dừng an toàn toàn bộ luồng đọc ảnh và suy luận, tắt ngay âm thanh cảnh báo và mở khóa lại nút **`▶ START`**.
- **`🔊 ON` / `🔇 MUTE`** (phím `M`): Bật/tắt âm báo nguy hiểm chuẩn ISO 15623 / 17361 (`FCW_CRITICAL > FCW_CAUTION > LDW_WARNING`). Hệ thống tự động giữ im lặng khi xe đang dừng đứng yên (`is_ego_stationary`).
- **Huy hiệu Độ trễ** (góc trên-phải): Tự đổi màu theo ngưỡng thực tế — Xanh lá (`<= 35 ms`), Vàng (`35–80 ms`), Đỏ (`> 80 ms`, ví dụ khi chạy thử bằng CPU không có GPU rời).

### 4.2. Cách Đọc Các Lớp Hiển Thị Trên HUD
- **Banner Kỹ thuật 2 Dòng Trên Đỉnh**: Hiển thị mã chuỗi/khung hình, độ trễ AI tổng & FPS, tốc độ xe ước lượng (`v`), bán kính cong Clothoid (`R`), bề rộng khoảng trống mặt đường (`FS`), thời gian từng phân hệ, khoảng cách/TTC xe dẫn đầu và độ lệch tâm làn (`Offset`).
- **Hành lang An toàn & Vạch Làn**:
  - Thảm bán trong suốt màu xanh lá viền xanh ngọc: Hành lang an toàn động học Clothoid (chuyển cam khi có nguy cơ lấn biên ảo).
  - Đường nét đứt trắng ở giữa: Đường tâm quỹ đạo Clothoid.
  - Vạch Xanh lá / Vàng / Tím: Vạch vật lý trái (`Lane 1`), vạch vật lý phải (`Lane 2`) và biên ảo mặt đường từ độ sâu (`VL2`).
- **Cột Mục Tiêu Bên Phải Đồng Bộ Thẳng Hàng (`<= 8` Dòng)**:
  - **Dòng 1 (Thẻ `FCW | LDW`)**: Trạng thái cảnh báo tổng hợp (`SAFE` xanh lá, `CAUTION / WARNING_LEFT / WARNING_RIGHT` cam, `CRITICAL_BRAKE` đỏ).
  - **Dòng 2–8 (Thẻ Khoảng Cách Mục Tiêu)**: Có cùng chiều rộng, chiều cao (`28 px`) và cỡ chữ đồng bộ tuyệt đối với Dòng 1:
    - **Thẻ trong làn `[EGO]`**: Nền màu chuẩn ISO 15623 (Đỏ = Phanh khẩn cấp, Cam = Cảnh báo sớm, Xanh lá = An toàn) với chữ trắng nét đậm; mục tiêu `Lead [EGO]` nguy hiểm nhất luôn được ghim tại Dòng 2.
    - **Thẻ ngoài làn cận sườn `[OUT]` (`<= 8.5 m`)**: Nền vàng cảnh giới (ví dụ `OUT | Car #16  7.2m`) giúp nhận biết nhanh xe áp sát hoặc cắt đầu từ hai bên sườn.
    - **Thẻ ngoài làn trung/xa `[OUT]` (`8.5–35 m`) & Thẻ gom tràn (`+N far targets (>35m)`)**: Nền tối độ đục cao (`alpha = 0.90`, không viền) kết hợp chữ **xanh lá sáng `#4ADE80`** sắc nét trên cả nền sáng ban ngày.

---

## 5. Bước 4 — Cân Chỉnh Camera & Thông Số Xe (Tab `Calib / Cân chỉnh`)

Mở Tab **`Calib` (`Cân chỉnh`)** mỗi khi thay đổi vị trí gắn camera hoặc chuyển sang dòng xe mới:

![Tab Cân chỉnh Camera và Thông số Xe](media/04_tab_calibration.jpg)

1. **Tự Cân Chỉnh Đường Chân Trời (`AUTO-FOE HORIZON CALIBRATOR`)**:
   - Đánh dấu **`Show Horizon / Hood guides (Key C)`** để hiển thị đường chân trời FOE (màu vàng) và đường cắt nắp capo (màu cam) lên video.
   - Bạn có thể **kéo thả trực tiếp đường chân trời và vạch nắp capo bằng chuột** ngay trên khung hình video.
   - Bấm **`🎯 Start Auto-FOE`** và lái xe đi thẳng ở tốc độ `>= 13 km/h` (`>= 3.5 m/s`); thanh tiến độ sẽ tự hội tụ lên `100%` dựa trên tia quang lưu nền tĩnh.
2. **Ngoại Tham Số & Kích Thước Xe (`EXTRINSICS · VEHICLE`)**:
   - **`Horizon Y (px)`** & **`Center FOE X`**: Tinh chỉnh tọa độ điểm tụ theo thời gian thực không cần khởi động lại.
   - **`Hood cutoff Y`**: Đặt ngay phía trên mép nắp capo trên camera `16:9` để bộ đo quang lưu KLT và khối cắt độ sâu không bám nhầm vào nắp capo xe.
   - **`Cam height (m)`**, **`Ego width (m)`**, **`Cam lateral (m)`**: Nhập chiều cao lắp camera so với mặt đường, bề rộng xe và độ lệch ngang so với trục tâm xe.
   - **`HFOV (deg)` + `Est. f_u` (`Tính f_u`)**: Nhập góc mở ngang ống kính và bấm **`Est. f_u`** để tự động tính tiêu cự ngang `f_u_px`.
3. **Lưu hoặc Khôi Phục**:
   - Bấm **`💾 Save YAML`** để ghi ngay xuống đĩa (hệ thống cũng tự lưu sau `300 ms`), hoặc **`↺ Defaults`** để quay về thông số mặc định.

---

## 6. Bước 5 — Tùy Biến Chế Độ HUD & Cột Mục Tiêu 3D (Tab `HUD`)

Mở Tab **`HUD`** (hoặc dùng hàng nút radio trên Top Bar / phím số `1`–`4`) để tùy biến lượng thông tin hiển thị phù hợp khi lái xe thực tế hay phân tích kỹ thuật:

![Tab Tùy biến Lớp HUD](media/05_tab_hud_layers.jpg)

1. **4 Chế Độ Hiển Thị Nhanh (`KEYS 1..4`)**:
   - **`1. Minimal` (`Tối giản`)**: Tối ưu cho người lái — chỉ giữ thảm hành lang an toàn, vật thể trong làn và chỉ bật cảnh báo khi có nguy cơ.
   - **`2. Standard` (`Tiêu chuẩn`)**: Chế độ ADAS cân bằng — vạch làn vật lý/ảo, hành lang Clothoid, hộp tốc độ gọn và mục tiêu trong làn.
   - **`3. Full Tech` (`Kỹ thuật`)**: Đầy đủ thông số đo đạc — banner kỹ thuật 2 dòng, toàn bộ lớp vạch làn và cả hai nhóm mục tiêu `[EGO]` + `[OUT]`.
   - **`4. Custom` (`Tùy chỉnh`)**: Tự động kích hoạt khi bạn bật/tắt từng công tắc thành phần bên dưới.
2. **Vật Thể 3D & Cột Mục Tiêu (`E / O / T`)**:
   - **`In-lane [EGO] + ISO TTC (E)`**: Bật/tắt độc lập hộp 3D, nhãn khoảng cách/TTC và các dòng `[EGO]` trong cột mục tiêu.
   - **`Out-of-lane [OUT] side alert (O)`**: Bật/tắt độc lập khung nhận diện, nhãn chữ xanh lá sáng và các dòng `[OUT]` ngoài làn.
   - **`Target stack <= 8 rows (T)`**: Bật/tắt toàn bộ cột danh sách mục tiêu góc phải.
   - **`Stack order`**: Chọn thứ tự sắp xếp `Ghim Lead EGO + Gần -> Xa` (khuyên dùng), `Gần -> Xa` hoặc `Xa -> Gần`.
3. **Vạch Làn & Thông Tin Cảnh Báo**:
   - Bật/tắt độc lập từng lớp `Lane 1`, `Lane 2`, `VL2`, tô nền hành lang, đường biên hành lang, đường tâm Clothoid, banner đỉnh, hộp tốc độ gọn, huy hiệu `[FCW | LDW]` và âm báo khẩn cấp (`Phím M`).

---

## 7. Bước 6 — Điều Chỉnh Ngưỡng An Toàn ISO (Tab `Safety / An toàn`)

Mở Tab **`Safety` (`An toàn`)** để điều chỉnh độ nhạy cảnh báo trong miền ràng buộc an toàn đã kiểm định:

![Tab Ngưỡng An toàn ISO](media/06_tab_safety_iso.jpg)

1. **Cảnh Báo Va Chạm (`ISO 15623`)**:
   - **`Critical brake TTC (s)`** (mặc định `1.60 s`, miền `0.80–2.20 s`): Ngưỡng thời gian va chạm kích hoạt cảnh báo đỏ cấp 2 `CRITICAL_BRAKE` cùng chuỗi 3 tiếng bíp khẩn cấp.
   - **`Early caution TTC (s)`** (mặc định `2.70 s`, miền `1.80–4.00 s`): Ngưỡng kích hoạt cảnh báo cam cấp 1 `CAUTION`. Hệ thống tự động giữ bất biến `Critical TTC <= Caution TTC - 0.20 s`.
2. **Chệch Làn & Bó Vỉa (`ISO 17361`)**:
   - **`LDW offset thresh (m)`** (mặc định `0.70 m`): Độ lệch ngang so với tâm làn để kích hoạt cảnh báo chệch làn.
   - **`Confirm persist (s)`** (mặc định `0.40 s`): Thời gian duy trì liên tục tối thiểu nhằm chống báo giả khi xe lắc nhẹ.
   - **`3D curb height (m)`** (mặc định `0.14 m`): Ngưỡng nhảy độ cao bó vỉa 3D dùng cho thuật toán phát hiện biên ảo mặt đường `VL2`.
3. Bấm **`↺ Restore ISO Defaults`** bất cứ lúc nào để khôi phục toàn bộ ngưỡng chuẩn ISO ban đầu.

---

## 8. Bước 7 — Chế Độ Buồng Lái Toàn Màn Hình Trên Xe (`Cockpit — F11`)

Khi chạy thử trên xe bằng laptop hoặc màn hình cảm ứng 7 inch gắn trên NVIDIA Jetson Orin Nano, bấm **`⛶ Cockpit (F11)`** (hoặc nhấn phím **`F11`**):

![Chế độ Buồng lái Toàn màn hình Cockpit](media/07_cockpit_fullscreen_mode.jpg)

- Ẩn toàn bộ thanh công cụ và bảng kỹ thuật bên phải để hình ảnh mặt đường phủ trọn màn hình.
- Hiển thị thanh cảm ứng cỡ lớn (`>= 48 px`) ở cạnh dưới giúp thao tác 1 chạm:
  - **`▶ START` / `■ STOP`**: Bật hoặc dừng luồng nhận thức trực tiếp ngay trong Cockpit.
  - **`HUD:FULL ⟳`**: Xoay vòng nhanh qua 4 chế độ HUD (`GỌN -> CHUẨN -> ĐẦY ĐỦ -> TÙY Ý`).
  - **`EGO:ON`** / **`OUT:ON`**: Bật/tắt nhanh mục tiêu trong làn và ngoài làn.
  - **`🎯 FOE`**: Kích hoạt tự cân chỉnh đường chân trời Auto-FOE.
  - **`● REC`** & **`🔊`**: Ghi hộp đen và bật/tắt âm báo khẩn cấp.
  - **`FPS | Nhiệt GPU`** & **`⚙ Exit`**: Xem tốc độ/nhiệt độ trực tiếp và thoát về giao diện Desktop (hoặc nhấn **`Esc`** / **`F11`**).

---

## 9. Bước 8 — Ghi Hộp Đen (`REC`), Chụp Nhanh & Chế Độ Không Màn Hình (`--headless`)

### 9.1. Ghi Hộp Đen 5 Tệp (`● REC` hoặc Phím `R`)
Bấm **`● REC`** trong lúc chạy để ghi bất đồng bộ bộ dữ liệu hộp đen vào `adas_app/recordings/session_YYYYMMDD_HHMMSS/`:
- `hud_recording.mp4`: Video đã dựng lớp HUD đầy đủ.
- `pipeline_replay_frames.jsonl`: Nhật ký thông số nhận thức `FrameRecord v1.0.0` cho từng khung hình.
- `per_frame_latency.csv`: Bảng độ trễ chi tiết từng phân hệ (`det, byt, dep, ttc, lan, fus, ui`).
- `active_adas_config.yaml`: Bản sao nguyên trạng tệp cấu hình đang chạy.
- `session_manifest.json` + `SHA256SUMS.txt`: Thông tin phiên ghi và chữ ký toàn vẹn SHA-256.

### 9.2. Chụp Nhanh Khung Hình (Phím `S`)
Nhấn **`S`** bất cứ lúc nào để lưu ngay ảnh khung hình HUD hiện tại (`.png`) kèm dữ liệu `.json` vào `adas_app/recordings/`.

### 9.3. Chạy Dòng Lệnh Không Màn Hình & Phát Luồng MJPEG Trên Jetson
Phù hợp để chạy tự động trên NVIDIA Jetson Orin Nano không gắn màn hình (xem luồng trực tiếp qua trình duyệt Wi-Fi tại `http://<ip-jetson>:8080/`):
```bash
# Chạy xử lý lô không giao diện và xuất video HUD
python -m adas_app.main --headless --source <thu_muc_anh_hoac_video> --hud-preset ADAS_STANDARD --out-mp4 adas_app/recordings/demo.mp4

# Chạy camera CSI trực tiếp trên Jetson và phát luồng HTTP MJPEG qua LAN/Wi-Fi
python3 -m adas_app.main --headless --config adas_app/configs/profiles/jetson_csi_720p_suv.yaml --source csi://0 --mjpeg-host 0.0.0.0 --mjpeg-port 8080
```

---

## 10. Bảng Tra Cứu Nhanh Phím Tắt

| Phím | Chức Năng |
| :---: | :--- |
| `Space` | Tạm dừng / Tiếp tục phát video hoặc chuỗi ảnh |
| `F11` | Bật / Tắt chế độ buồng lái toàn màn hình (`Cockpit Mode`) |
| `Esc` | Thoát chế độ `Cockpit` về giao diện Desktop Split-View |
| `Tab` | Thu gọn / Mở rộng cột điều khiển bên phải |
| `1` / `2` / `3` / `4` | Chuyển nhanh 4 chế độ HUD (`Tối giản` / `Tiêu chuẩn` / `Kỹ thuật` / `Tùy chỉnh`) |
| `E` | Bật / Tắt mục tiêu trong làn `[EGO]` và TTC chuẩn ISO |
| `O` | Bật / Tắt mục tiêu ngoài làn `[OUT]` cảnh giới sườn |
| `T` | Bật / Tắt cột danh sách mục tiêu bên phải (`<= 8` dòng) |
| `C` | Bật / Tắt đường dẫn hướng cân chỉnh Horizon / Capo kéo thả bằng chuột |
| `R` | Bắt đầu / Dừng ghi hộp đen 5 tệp (`REC`) |
| `M` | Tắt / Bật âm thanh cảnh báo khẩn cấp ISO (`Mute`) |
| `S` | Chụp nhanh khung hình HUD hiện tại (`.png` + `.json`) |
