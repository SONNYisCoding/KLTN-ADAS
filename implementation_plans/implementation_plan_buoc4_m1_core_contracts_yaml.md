# Kế Hoạch Triển Khai (`implementation_plan`) — Bước 4 / Chặng M1: Hợp Đồng Dữ Liệu, Quản Lý `.yaml` 6 Khối & Bộ Đệm Nguyên Tử (`adas_app/core/`)

> **Căn cứ đặc tả**: `/KLTN-ADAS/reference/DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md` (Mục 1.2, 2, 3, 4, 5.4, 6, 9 — Chặng M1).

## 1. Phạm Vi Chặng M1
1. Đồng bộ bổ sung 7 khóa lớp hiển thị mục tiêu của Mục 4.1.4 & 5.4 (`show_in_lane_objects_dist`, `show_out_of_lane_objects_dist`, `show_right_target_stack`, `target_stack_max_rows`, `target_stack_sort_mode`, `target_stack_fadeout_s`, `target_stack_swap_hysteresis_m`) vào `/KLTN-ADAS/configs/adas_default_config.yaml` và `/KLTN-ADAS/scripts/adas_config_hud.py`, đồng thời khởi tạo 3 hồ sơ mẫu trong `/KLTN-ADAS/configs/profiles/`:
   - `kitti_p2_calibrated.yaml` (`1242x375 @ 10 Hz`)
   - `usb_dashcam_1080p_sedan.yaml` (`1920x1080 @ 30 Hz`, `h_cam = 1.28 m`, `hood_cutoff_y_px = 880`)
   - `jetson_csi_720p_suv.yaml` (`1280x720 @ 30 Hz` cho NVIDIA Jetson Orin Nano, `h_cam = 1.68 m`, `hood_cutoff_y_px = 590`)
2. Xây dựng `/KLTN-ADAS/adas_app/core/contracts.py`:
   - Máy trạng thái vòng đời `AppLifecycleState` (9 trạng thái Mục 3.2) kèm hàm kiểm tra chuyển tiếp hợp lệ.
   - Hợp đồng đầu vào `SourceConfig` (`frozen=True`), `RawFramePacket` (kiểm tra mảng BGR `uint8` kế tiếp bộ nhớ).
   - Hợp đồng đầu ra `FramePerceptionResult` tương thích hai chiều với `FrameRecord v1.0.0`, `ConfigurableHUDRenderer` và `offline_replay_benchmark.py`.
3. Xây dựng `/KLTN-ADAS/adas_app/core/latest_frame_slot.py`:
   - Khe nhớ nguyên tử 1 phần tử (`LatestFrameSlot` / `LatestResultSlot`, chính sách `Drop-Oldest`) đảm bảo không tích lũy độ trễ bộ đệm giữa luồng Camera, luồng Suy luận GPU và luồng GUI.
4. Xây dựng `/KLTN-ADAS/adas_app/core/config_manager.py`:
   - Tái sử dụng trực tiếp `load_adas_yaml`, `save_adas_yaml`, `yaml_to_adas_config_bridge` từ `/KLTN-ADAS/scripts/adas_config_hud.py` (Bất biến 1).
   - Thực thi đầy đủ bảng ràng buộc miền hợp lệ Mục 4.1.4 (`validate_and_clamp_adas_yaml`).
   - Thực thi giao thức cập nhật nóng Mục 6 (`ConfigSnapshot` đọc không khóa `< 0.01 ms`, phân loại `HOT_RELOAD` và `PIPELINE_RELOAD`, ghi đĩa nguyên tử chống dội `Debounce 300 ms`).
5. Xây dựng bộ kiểm thử tự động tại `/KLTN-ADAS/adas_app/tests/`:
   - `test_contracts_and_yaml.py`
   - `test_latest_frame_slot.py`
