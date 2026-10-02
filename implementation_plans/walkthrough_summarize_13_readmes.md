# Walkthrough: Hoàn Thành Lập Tài Liệu Tổng Hợp Toàn Bộ 13 Tệp README.md Thuộc Phân Chia

## 1. Kết quả thực hiện
Đã khởi tạo thành công tài liệu quy chuẩn kỹ thuật toàn diện tại:
👉 [`reference/TONG_HOP_QUY_DINH_HUONG_DAN_13_FILE_README_PHAN_CHIA.md`](file:///e:/KLTN-ADAS/reference/TONG_HOP_QUY_DINH_HUONG_DAN_13_FILE_README_PHAN_CHIA.md)

## 2. Các điểm cốt lõi đã được hệ thống hóa trong tài liệu
1. **Kiểm kê 13 tệp `README.md` + 1 tệp `integration_pipeline_selection_protocol.md`**:
   - Thống kê chi tiết vị trí, dung lượng và phạm vi của từng file.
2. **Quy định chung toàn nhóm (`Phân chia/README.md`)**:
   - Khóa chặt chuỗi xử lý end-to-end, cọc tiêu Frozen Reference Stack, danh sách file cấm sửa.
   - Nguyên lý kiến trúc: *"Checkpoint không phải interface; prediction chuẩn hóa mới là interface."*
3. **Giao thức tích hợp 45 tổ hợp (`integration_pipeline_selection_protocol.md`)**:
   - Cơ chế chạy suy luận offline đúng 1 lần cho mỗi model trên `00_SHARED_INTEGRATION` rồi ghép nối chéo, tiết kiệm tối đa tài nguyên GPU.
   - Hàm mục tiêu tối ưu trên card đồ họa RTX 4060 laptop ($\le 8\text{ GB}$ VRAM).
4. **Quy định chuyên sâu từng track**:
   - Triết: Screening 50ep, confirmation 100ep, tách bạch detector vs tracking.
   - Quân: 5 lane baselines trên CULane 9 scenarios, B-Spline curve smoothing, LDW ISO 17361.
   - Khang: 3 Depth x 4 TTC, KITTI 0 training pair $\rightarrow$ CẤM TUYÊN BỐ FINE-TUNING trước 10/10.
5. **Cơ chế môi trường Conda & Repos ngoài**:
   - Tách biệt 4 môi trường Conda (`detection.yml`, `lane.yml`, `depth.yml`, `carla-windows.yml`), cấm gộp repo cũ vào 1 env.
   - Quy định cấm commit weights vào bundle để giữ repo nhẹ.
6. **Quy trình 4 bước tháo gỡ trạng thái `blocked`**:
   - Hướng dẫn chuyển đổi từ Smoke test sang thực nghiệm GPU thật.
