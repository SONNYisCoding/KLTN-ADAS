# Báo Cáo Nghiệm Thu (`walkthrough`) — Bước 4 / Chặng M1: Hợp Đồng Dữ Liệu, Quản Lý `.yaml` 6 Khối & Bộ Đệm Nguyên Tử (`adas_app/core/`)

> **Tệp kế hoạch liên kết**: `/KLTN-ADAS/implementation_plans/implementation_plan_buoc4_m1_core_contracts_yaml.md`  
> **Đặc tả tham chiếu**: `/KLTN-ADAS/reference/DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md` (Mục 1.2, 2, 3, 4, 5.4, 6, 9 — Chặng M1).

---

## 1. Các Mô-Đun & Hồ Sơ Đã Xây Dựng Trong Chặng M1

1. **Khởi tạo Thư Mục Gốc Ứng Dụng Tự Chủ 100% (`Cách 1` + `Bất biến 1`)**:
   - `/KLTN-ADAS/adas_app/__init__.py` & `/KLTN-ADAS/adas_app/.gitignore`: định nghĩa toàn bộ `APP_ROOT`, `CONFIGS_DIR`, `MODELS_DIR`, `ONNX_DIR`, `ENGINE_CACHE_DIR`, `RECORDINGS_DIR` nội bộ bên trong `/KLTN-ADAS/adas_app/` (0 phụ thuộc ngược ra `../scripts` hoặc `../configs`).
   - Chuyển bản gốc duy nhất của `clothoid_depth_vo.py` và `adas_config_hud.py` vào `/KLTN-ADAS/adas_app/core/`; giữ 2 tệp cầu nối re-export siêu mỏng tại `/KLTN-ADAS/scripts/` để các script nghiên cứu tiếp tục chạy bình thường mà không trùng lặp mã nguồn.
2. **Hợp Đồng Dữ Liệu & Máy Trạng Thái Vòng Đời (`/KLTN-ADAS/adas_app/core/contracts.py`)**:
   - `AppLifecycleState` (9 trạng thái Mục 3.2) và hàm kiểm tra chuyển tiếp `is_valid_lifecycle_transition`.
   - `SourceConfig` (`frozen=True`, tích hợp sẵn bộ sinh chuỗi phần cứng `GStreamer` cho camera `CSI` và `USB MJPEG` trên NVIDIA Jetson Orin Nano).
   - `RawFramePacket` (đảm bảo mảng ảnh `uint8 (H, W, 3)` luôn kế tiếp bộ nhớ `C-contiguous`).
   - `FramePerceptionResult` (chuyển đổi hai chiều `.to_json_dict()` / `.from_json_dict()` tương thích `FrameRecord v1.0.0`, chạy trực tiếp với `ConfigurableHUDRenderer` và `offline_replay_benchmark.py`).
3. **Bộ Đệm Nguyên Tử 1 Khe Không Trễ Hàng Đợi (`/KLTN-ADAS/adas_app/core/latest_frame_slot.py`)**:
   - `LatestSlot`, `LatestFrameSlot`, `LatestResultSlot`: ghi đè nguyên tử `Drop-Oldest`, hỗ trợ `peek_last()` phục vụ vẽ lại tức thời khi gạt công tắc HUD ở chế độ `PAUSED`, thống kê chính xác `total_pushed`, `total_consumed`, `dropped_count`.
4. **Quản Lý Cấu Hình `.yaml` 6 Khối & Cập Nhật Nóng (`/KLTN-ADAS/adas_app/core/config_manager.py`)**:
   - `validate_and_clamp_adas_yaml`: kiểm tra và kẹp an toàn toàn bộ miền giá trị vật lý Mục 4.1.4 (bao gồm bất biến `fcw_ttc_critical_s < fcw_ttc_caution_s`).
   - `ADASConfigManager`: đọc không khóa `get_snapshot()` (`< 0.01 ms`), tự động phân biệt `HOT_RELOAD` và `PIPELINE_RELOAD`, ghi đĩa nguyên tử chống dội `Debounce 300 ms` qua tệp tạm `.yaml.tmp`.
5. **Bộ Cấu Hình & Thư Mục Triển Khai Nội Bộ (`/KLTN-ADAS/adas_app/configs/`, `models/`, `recordings/`)**:
   - `adas_app/configs/adas_default_config.yaml` + 3 hồ sơ trong `adas_app/configs/profiles/`:
     - `kitti_p2_calibrated.yaml` (`1242x375 @ 10 Hz`)
     - `usb_dashcam_1080p_sedan.yaml` (`1920x1080 @ 30 Hz`, `depth_top_crop_y_px = 260`, `hood_cutoff_y_px = 880`)
     - `jetson_csi_720p_suv.yaml` (`1280x720 @ 30 Hz` cho Jetson Orin Nano, `depth_top_crop_y_px = 160`, `hood_cutoff_y_px = 590`)
   - Khởi tạo sẵn `adas_app/models/exported_onnx/.gitkeep`, `adas_app/models/engine_cache/.gitkeep`, `adas_app/recordings/.gitkeep`.

---

## 2. Kết Quả Kiểm Chứng Chặng M1
- Chạy `python -m pytest adas_app/tests/test_contracts_and_yaml.py adas_app/tests/test_latest_frame_slot.py -v`: **10/10 bài kiểm thử PASS 100% (`1.61s`)**.
- Kiểm chuẩn hồi quy `offline_replay_benchmark.py` (đảm bảo việc mở rộng khóa HUD trong `scripts/adas_config_hud.py` không ảnh hưởng lõi `v5.4`): **`UNIFIED MASTER ALL_PASS: True`**.
- Kiểm toán quy tắc tĩnh `python scripts/audit_adas_rules.py`: **PASS (Thoát mã `0`)**.
