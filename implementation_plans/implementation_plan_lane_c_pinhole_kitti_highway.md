# IMPLEMENTATION PLAN: NÂNG CẤP LANE C THEO PHỐI CẢNH PINHOLE & CHẠY 3 CHUỖI KITTI (0002, 0018, 0020)

## 1. MỤC TIÊU & YÊU CẦU
- **Mục tiêu 1**: Cập nhật công thức xây dựng trục tim `Lane C` dựa trên ngoại suy phối cảnh hình học Pinhole liên tục:
  + Khoảng dời chuẩn d_ref_hood được tính bằng Mode/Median của 5 điểm neo gần nắp ca-pô nhất (k trong [67..71]) giữa tâm xe c_u và tim làn đường x_road(y).
  + Ngoại suy liên tục trên toàn bộ 53 hàng neo: x_C(y_i) = x_road(y_i) + d_ref_hood * S(y_i).
  + Duy trì cơ chế cờ chuyển đổi hoặc khối đối chiếu để bảo toàn 100% phương án cũ khi cần thiết.
- **Mục tiêu 2**: Mở rộng cấu hình Replay trong Cell 7 để chạy trọn vẹn cả 3 video có cung đường chuẩn mực nhất trong KITTI:
  + `Sequence 0002`: 233 frames (đường ngoại ô, 100% có vạch).
  + `Sequence 0018`: 339 frames (cao tốc Autobahn, vạch sơn phản quang tiêu chuẩn).
  + `Sequence 0020`: 837 frames (cao tốc chuẩn kinh điển trong Virtual KITTI benchmark).
  + Tổng cộng: 233 + 339 + 837 = 1,409 frames.
- **Mục tiêu 3**: Cập nhật tài liệu kiến trúc kỹ thuật `KIEN_TRUC_HE_THONG_LAN_0123_CLR_VA_PHAN_QUYET_LDW_V2.md`:
  + Ghi nhận đầy đủ Phương án v2.1 (Pinhole Perspective Coupling) song song với Phương án v2.0 cũ (Multi-Zone Hybrid S-curve) để đối chiếu học thuật.

## 2. CÁC TỆP TIN THỰC HIỆN
1. `reference_quan/KIEN_TRUC_HE_THONG_LAN_0123_CLR_VA_PHAN_QUYET_LDW_V2.md`:
   - Thêm Mục 3.1.B mô tả Phương án v2.1 (Ngoại suy phối cảnh hình học Pinhole).
   - Giữ nguyên Mục 3.1.A mô tả Phương án v2.0 cũ.
2. `reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md`:
   - Cập nhật hàm `build_five_lane_system` trong Cell 6 với cờ `method="perspective_ratio"` (mặc định) và hỗ trợ fallback `method="hybrid_s_curve"`.
   - Cập nhật Cell 7 hỗ trợ danh sách `target_seqs = ["0002", "0018", "0020"]` kèm ghi chú bảo toàn danh sách cũ `["0000", "0001", "0002"]`.

