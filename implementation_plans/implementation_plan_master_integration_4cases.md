# Kế Hoạch Triển Khai: Thiết Kế Master Integrated Pipeline Hỗ Trợ 4 Cấu Hình Thực Nghiệm

## 1. Mục Tiêu & Bối Cảnh
Thiết kế tài liệu kỹ thuật và mã nguồn Notebook hoàn chỉnh cho **Hệ thống Tích hợp Toàn diện (Master Integrated Pipeline)**, cho phép kiểm thử và chuyển đổi linh hoạt giữa 4 kịch bản thực nghiệm đối chứng theo ma trận:
```python
CASE_CONFIG = {
    "CASE_1": {"det": "baseline", "depth": "baseline", "lane": "baseline"},
    "CASE_2": {"det": "custom",   "depth": "baseline", "lane": "baseline"},
    "CASE_3": {"det": "custom",   "depth": "baseline", "lane": "custom"},
    "CASE_4": {"det": "custom",   "depth": "custom",   "lane": "custom"},
}
```

## 2. Tiêu Chuẩn & Ràng Buộc Tuân Thủ (AGENTS.md)
1. **Quy chuẩn Danh xưng Học thuật (Mục 5.1 & 5.2)**: Anonymize 100%, sử dụng các danh xưng chuẩn:
   - Phân hệ 1: Phát hiện & Bám vết Vật thể Thời gian thực (Object Detection & Tracking)
   - Phân hệ 2: Phát hiện Làn đường & Cảnh báo Chệch làn (Lane Detection & LDW)
   - Phân hệ 3: Ước lượng Độ sâu Đơn mục & Tính toán Thời gian Va chạm (Monocular Depth & TTC)
   - Hệ thống Tích hợp Toàn diện (Master Integrated Pipeline)
2. **Quy chuẩn Toàn vẹn Dữ liệu (Mục 4.1)**:
   - Chạy đủ 100% khung hình trên 3 chuỗi KITTI Tracking (834 frames: `0000` = 154f, `0001` = 447f, `0002` = 233f).
   - Cơ chế `DRY_RUN`: `True` cho smoke test nhanh 3 frames, `False` cho thực nghiệm toàn diện 834 frames.
3. **Quy chuẩn Hợp đồng Dữ liệu & Manifest (Mục 4.4)**: Xuất `FrameRecord v1.0` và `run_manifest.json` chuẩn hóa.
4. **Quy chuẩn Đường dẫn Khả chuyển (Mục 5.4)**: Dùng đường dẫn tương đối hoặc `/kaggle/working/`, không gắn cứng `e:/...`.

## 3. Các Thành Phần Tài Liệu Cần Xây Dựng
Tài liệu mục tiêu: `reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` bao gồm:
- **Phần 1: Cơ sở Khoa học & Phương pháp luận Đối chứng**:
  + Luận chứng lý thuyết về kiến trúc Modular và ma trận 4 kịch bản.
  + Phân tích lan truyền sai số (Error Propagation) và ngân sách thời gian thực ($< 33.3\text{ ms} \implies \ge 30\text{ FPS}$).
- **Phần 2: Kiến trúc Phần mềm & Hợp đồng Giao tiếp**:
  + Bộ 3 Adapter chuẩn hóa: `DetectionAdapter`, `DepthTTCAdapter`, `LaneAdapter`.
  + Module Hợp nhất Quyết định (Decision & Fusion Engine: `in_ego_lane`, FCW ISO 15623, LDW ISO 17361).
- **Phần 3: Chi tiết Triển khai Notebook Độc lập (Python Executable)**:
  + Cell 1: Môi trường, Seeds, GPU Monitor & Cờ điều khiển kịch bản `ACTIVE_CASE` ("CASE_1" .. "CASE_4").
  + Cell 2: Tải và nạp Model Weights / Artifacts tương ứng với cấu hình đã chọn.
  + Cell 3: Cấu trúc MasterIntegratedPipeline hỗ trợ Dynamic Adapters.
  + Cell 4: Bộ kiểm thử Đơn vị & Cơ chế DRY_RUN (Smoke Test 30s).
  + Cell 5: Vòng lặp Replay toàn diện 834 frames KITTI & Render Video HUD tích hợp.
  + Cell 6: Bảng Tổng hợp Đối chứng Đa Kịch bản (Pareto System Table: Latency, FPS, VRAM, Warning F1).
  + Cell 7: Đóng gói Deliverables & Niêm phong SHA-256 (`run_manifest.json`).

## 4. Kế Hoạch Xác Thực (Verification Plan)
- Kiểm tra cú pháp Python, tính hợp lệ của các module, không có cú pháp lỗi.
- Đảm bảo tuân thủ nghiêm ngặt văn phong học thuật, không lộ tên riêng cá nhân.
- Tạo `walkthrough_master_integration_4cases.md` sau khi hoàn tất.
