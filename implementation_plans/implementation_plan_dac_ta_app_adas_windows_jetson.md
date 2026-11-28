# Kế Hoạch Thực Hiện — Thiết Kế Tài Liệu Đặc Tả Chi Tiết Ứng Dụng ADAS Thời Gian Thực Trên Windows & NVIDIA Jetson

## 1. Mục Tiêu Nhiệm Vụ
Xây dựng tài liệu đặc tả kỹ thuật toàn diện tại `/KLTN-ADAS/reference/DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md` trên cơ sở kết nối trực tiếp:
- Kiến trúc cấu hình `.yaml` 5 khối, tự cân chỉnh điểm tụ `FOE` và bộ vẽ `ConfigurableHUDRenderer` 4 chế độ tại `/KLTN-ADAS/reference/KIEN_TRUC_TICH_HOP_CLOTHOID_V5_YAML_CALIB_HUD_APP_ADAS.md` (dòng 98–221) và `/KLTN-ADAS/scripts/adas_config_hud.py`.
- Kiến trúc tăng tốc suy luận đa nền tảng `ONNX + TensorRT / ORT Auto-Backend` (`<= 35 ms`) và cơ chế cắt dải `Active Driving ROI Band` tại `/KLTN-ADAS/reference/DAC_TA_KIEN_TRUC_TANG_TOC_ONNX_TENSORRT_DA_NEN_TANG.md`.
- Lõi động học góc cua `Clothoid v5.1` đã kiểm chứng thực nghiệm trên 834 khung hình KITTI.

## 2. Phạm Vi Nội Dung Đặc Tả Dành Cho Agent Thực Thi
1. Tổng quan kiến trúc, nền tảng mục tiêu (`Windows 10/11 x64` & `NVIDIA Jetson Linux aarch64`) và 5 bất biến kỹ thuật.
2. Cấu trúc cây thư mục chuẩn của ứng dụng (`/KLTN-ADAS/adas_app/`) và vai trò từng mô-đun.
3. Kiến trúc đa luồng thời gian thực (`Zero-Queue-Lag 3-Thread Pipeline`) và máy trạng thái vòng đời ứng dụng (bao gồm tự kết nối lại camera và biên dịch `.engine` lần đầu).
4. Hợp đồng dữ liệu Đầu vào / Đầu ra chi tiết (`SourceConfig`, `RawFramePacket`, `adas_config.yaml` 6 khối kèm miền hợp lệ, Tensor I/O của 3 tệp `.onnx`, `FramePerceptionResult` tương thích `FrameRecord v1.0.0`, `AudioAlertEvent` và gói ghi hộp đen `Session Output`).
5. Thiết kế Wireframe giao diện trực quan 4 màn hình (`Cold-Start Engine Builder`, `Desktop Split-View Main Window` với 4 Tab điều khiển, `In-Vehicle Fullscreen Cockpit Mode` cho màn hình cảm ứng Jetson, và bảng phím tắt).
6. Giao thức cập nhật nóng cấu hình `.yaml` (`Zero-Restart Hot-Reload` vs `Controlled Reload`), hệ thống âm thanh cảnh báo chuẩn ISO 15623 / ISO 17361, đóng gói triển khai trên Windows / Jetson, thứ tự 6 bước xây dựng cho Agent và 12 tiêu chí nghiệm thu.

## 3. Kiểm Chứng Quy Tắc
- Tuân thủ đường dẫn khả chuyển `/KLTN-ADAS/...`, không dùng tên riêng cá nhân, văn phong kỹ thuật khách quan.
- Chạy `python scripts/audit_adas_rules.py` đạt mã thoát `0` (`PASS`).
