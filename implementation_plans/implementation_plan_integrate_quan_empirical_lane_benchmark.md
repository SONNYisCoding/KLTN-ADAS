# Kế hoạch Thực hiện: Tích hợp Thực nghiệm UFLDv2 Thật, B-Spline, LDW và Lưu Báo cáo Phân tích cho Quân

## 1. Mục tiêu
1. Biên soạn tệp báo cáo phân tích kỹ thuật độc lập [BAO_CAO_PHAN_TICH_KET_QUA_SMOKE_TEST_VA_LO_TRINH_LANE_QUAN.md](file:///e:/KLTN-ADAS/reference_quan/BAO_CAO_PHAN_TICH_KET_QUA_SMOKE_TEST_VA_LO_TRINH_LANE_QUAN.md) để ghi nhận chi tiết thực trạng kiểm thử khói hiện tại, phân tích bản chất mock data, đối chiếu với cam kết trong bài thuyết trình Review 1 ([adas_review_1_presentation_en.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation_en.html)).
2. Cập nhật tệp hướng dẫn chính [CONG_VIEC_QUAN_LANE_INTEGRATION.md](file:///e:/KLTN-ADAS/reference_quan/CONG_VIEC_QUAN_LANE_INTEGRATION.md):
   - Phân định rõ Mục 3 là Giai đoạn 1 (Smoke Test & Canny Baseline).
   - Bổ sung Mục 4 (Giai đoạn 2: Khung Notebook Thực nghiệm Chuyên sâu UFLDv2 ResNet-18, Thuật toán B-Spline, Cảnh báo Lệch làn LDW và Hợp đồng Full Pipeline).
   - Bổ sung Mục 4.1: Định nghĩa lớp Adapter tích hợp chuẩn `UFLDv2Adapter(BaseAdapter)`.
   - Bổ sung Mục 5: Tiêu chuẩn nghiệm thu Definition of Done cho nhánh Lane & Integration.

## 2. Các tệp tin tác động
- `reference_quan/BAO_CAO_PHAN_TICH_KET_QUA_SMOKE_TEST_VA_LO_TRINH_LANE_QUAN.md` [NEW]: Báo cáo phân tích chuyên sâu nhánh Quân.
- `reference_quan/CONG_VIEC_QUAN_LANE_INTEGRATION.md`: Cập nhật cấu trúc phân kỳ và thêm Giai đoạn 2.

## 3. Nội dung kỹ thuật chi tiết
- **Mô hình cốt lõi**: `UFLDv2 ResNet-18` trên CULane (`culane_res18.pth` ~45 MB, 72 dòng neo, $F_1 \ge 76.5\%$, tốc độ $> 120\text{ FPS}$).
- **Thuật toán đề xuất**:
  - Nội suy làm mịn B-Spline (`scipy.interpolate`) trên các điểm vạch làn để triệt tiêu rung lắc qua các frame.
  - Tính tâm làn đường $x_{center} = (x_{left} + x_{right}) / 2$, tính độ lệch ngang $|y_{offset}|$, kích hoạt cảnh báo lệch làn `LDW Alert` khi $|y_{offset}| > 0.45\text{m}$.
- **Giao diện tích hợp**:
  - Triển khai `UFLDv2Adapter(BaseAdapter)` với các hàm `_load`, `_predict`, `_close`.
  - Xuất tệp `frames.jsonl` chuẩn `FrameRecord v1.0` có chứa `LaneEstimate`, `polylines` và `LanePoint`.

## 4. Xác minh
Đảm bảo tính toàn vẹn cú pháp Python, đối chiếu chặt chẽ với schema `contracts.py` và các yêu cầu trong `adas_review_1_presentation_en.html`.
