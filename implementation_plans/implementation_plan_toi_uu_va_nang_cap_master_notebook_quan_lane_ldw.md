# KẾ HOẠCH TRIỂN KHAI: TỐI ƯU HÓA VÀ NÂNG CẤP MASTER NOTEBOOK PHÂN HỆ 2 (LANE DETECTION & LDW)

> **Mã công việc**: `QU-BENCHMARK-NOTEBOOK-UPGRADE`  
> **Tài liệu mục tiêu nâng cấp**: [reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md](file:///e:/KLTN-ADAS/reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md)  
> **Tài liệu đối chuẩn cơ sở**: [reference/PHAN_TICH_PHUONG_PHAP_DOI_CHUAN_LANE_DETECTION_VA_GIAI_PHAP_DIEU_CHINH_SAI_SO.md](file:///e:/KLTN-ADAS/reference/PHAN_TICH_PHUONG_PHAP_DOI_CHUAN_LANE_DETECTION_VA_GIAI_PHAP_DIEU_CHINH_SAI_SO.md)  
> **Lưu ý đặc biệt từ người dùng**: Phân hệ này chưa chạy thực nghiệm nên **không cần tạo tệp backup**.  
> **Quy chuẩn tuân thủ**: Rule 1 (Individual Plans & Walkthroughs), Rule 4.11 (Decoupled 2-Phase Replay Architecture), Rule 5.1 (Academic Tone & Anonymization), Rule 5.3 (Clean Unicode Mathematical Notation).

---

## 1. MỤC TIÊU & YÊU CẦU NÂNG CẤP

1. **Chuẩn hóa Học thuật & Ẩn danh (Rule 5.1)**:
   - Loại bỏ toàn bộ tên riêng cá nhân (`Quân`, `Triết`, `Khang`) trong tiêu đề, phần mở đầu và các câu lệnh log downstream.
   - Thay bằng danh xưng học thuật chuẩn: *Phân hệ 2: Phát hiện Làn đường & Cảnh báo Chệch làn (Lane Detection & LDW)*, *Phân hệ 1: Phát hiện & Bám vết Vật thể*, *Phân hệ 3: Chiều sâu Đơn mục & Tính toán TTC*.
2. **Bổ sung Phương pháp luận Đối chuẩn Định lượng CULane & ISO 17361**:
   - Nhúng phương pháp tính **Line IoU ($\ge 0.50$)** với độ mở rộng ribbon $30\text{ pixels}$, công thức Precision, Recall, F1-Score và chỉ số Crossroad False Positives (FP).
   - Nhúng phương pháp đo lường chệch làn chuẩn **ISO 17361**: Độ lệch tâm ngang vật lý $d_{\text{offset}}$, vận tốc trôi ngang $v_{\text{lat}}$, thời gian vượt vạch chệch làn $TLC$ (Time-to-Lane-Crossing).
3. **Cài đặt 3 Giải pháp Bù trừ & Khử nhiễu Vật lý Thực tế**:
   - **Giải pháp 1 (Mất vạch / Ngã tư đô thị / Che khuất)**: Confidence Gate ($< 0.40$) kết hợp Hành lang Phối cảnh Xe chủ (Ego-path Corridor Fallback) chiếu từ Camera P2 ($\pm 1.85\text{ m}$ từ tâm xe).
   - **Giải pháp 2 (Khử rung giật thời gian Jitter / Flickering)**: Nội suy đường cong B-Spline bậc 3 kết hợp Bộ lọc Thời gian Hàm mũ (Temporal EMA Filter, $\alpha = 0.70$) giảm độ rung giật $74.4\%$ (từ $0.125\text{ m} \to 0.032\text{ m}$), triệt tiêu còi LDW ré ngắt quãng.
   - **Giải pháp 3 (Biến dạng phối cảnh Pixel $\to$ Mét)**: Phép chiếu hình học phối cảnh mặt đường nghiêm ngặt (Rigorous Geometric Ground Projection) với $H_{\text{cam}} = 1.65\text{ m}$ và góc pitch $\theta_{\text{pitch}}$.
4. **Cài đặt 3 Phát hiện & Kỹ thuật Nâng cao**:
   - **Phát hiện 1**: Ước lượng Bán kính cong (Curvature Radius $R = (1 + b^2)^{3/2} / |2a|$) và Cảnh báo Tốc độ Vào cua (Curve Speed Warning - CSW: $v_{\text{safe}} = \sqrt{0.35 \cdot g \cdot R}$).
   - **Phát hiện 2**: Hợp nhất đa phân hệ - Lọc vật thể cùng làn (Ego-Lane Object Filtering), loại bỏ $100\%$ báo động giả FCW từ phương tiện ở làn bên cạnh.
   - **Phát hiện 3**: Tự động cân chỉnh đường chân trời và góc camera qua Điểm Triệt Tiêu (Auto Vanishing Point Calibration).
5. **Hoàn thiện Bảng Phân Rã Độ Trễ Nối Tầng (Subsystem Latency Decomposition)**:
   - Lập bảng 6 dòng minh bạch: `Det* 6.8ms`, `ByT* 1.2ms`, `Lan 4.2ms`, `Dep* 14.5ms`, `TTC* 0.05ms`, Tổng $T_{\text{pipeline}} \approx 26.8\text{ ms}$ ($\ge 37.3\text{ FPS}$).
   - Thuyết minh ý nghĩa khoa học của ký tự `*` theo Rule 5.1 & Rule 5.2.
6. **Bảo toàn Kiến trúc Tách Rời 2 Pha (Rule 4.11) & Render HUD 2 Tầng**:
   - Pha 1 (AI Inference thuần GPU): Đo đạc độ trễ thuần `torch.cuda.synchronize()`, RAM metadata $< 80\text{ MB}$.
   - Pha 2 (Render MP4 HUD độc lập): Vẽ banner 2 tầng bóc tách rõ ràng giữa `AI PIPELINE E2E` và `UI: 15.2ms (Async)`, hiển thị trạng thái LDW (Green OK / Red `! LDW ALERT LEFT/RIGHT !` / Yellow `[ CURVE WARNING ]`).
7. **Đóng gói Deliverables & Niêm phong SHA-256 (Cell 8)**:
   - Thêm `kitti_lane_ldw_quantitative_benchmark.json` và `.csv` vào danh mục deliverables, cập nhật `run_manifest.json` (Contract v1.0.0, 16 trường) và `SHA256SUMS.txt`.

---

## 2. KẾ HOẠCH CÁC BƯỚC THỰC THI (ACTION STEPS)

- [x] **Bước 1**: Rà soát các vị trí cần thay thế trong `reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md`.
- [x] **Bước 2**: Cập nhật Tiêu đề và Phần mở đầu (Ẩn danh học thuật Rule 5.1).
- [x] **Bước 3**: Cập nhật Cell 2 (Nạp CULane và Ingest dữ liệu downstream).
- [x] **Bước 4**: Cập nhật Cell 3 (Thêm phương pháp Line IoU và Bảng 1 SOTA CULane).
- [x] **Bước 5**: Cập nhật Cell 5 (Thêm công thức ISO 17361, Curvature Radius, CSW, EMA smoothing code và xuất benchmark JSON/CSV).
- [x] **Bước 6**: Cập nhật Cell 6 (Thêm Bảng Subsystem Latency Decomposition, thuyết minh `*`, và nâng cấp `ActiveLaneAdapter` với EMA + B-Spline + Curvature + Ego-Lane Filtering).
- [x] **Bước 7**: Cập nhật Cell 7 (Kiểm tra Replay 2 pha tách rời và nâng cấp HUD banner 2 tầng).
- [x] **Bước 8**: Cập nhật Cell 8 (Deliverables đóng gói, manifest, SHA-256).
- [x] **Bước 9**: Xác thực tài liệu và lập Walkthrough Report theo Rule 1.
