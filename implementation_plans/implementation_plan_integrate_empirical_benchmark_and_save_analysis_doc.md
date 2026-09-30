# Kế hoạch Thực hiện: Tích hợp Toàn diện Benchmark Thật vào CONG_VIEC_KHANG_DEPTH_TTC.md và Lưu Báo cáo Phân tích Thảo luận

## 1. Mục tiêu
1. Cập nhật trực tiếp nội dung Giai đoạn 2 (Thực nghiệm Benchmark Model & Dữ liệu thật + Adapter tích hợp) vào tệp chính [CONG_VIEC_KHANG_DEPTH_TTC.md](file:///e:/KLTN-ADAS/reference_khang/CONG_VIEC_KHANG_DEPTH_TTC.md), phân định rõ ràng giữa Giai đoạn 1 (Smoke Test) và Giai đoạn 2 (Empirical Benchmark).
2. Tạo một tài liệu mới chuyên biệt [BAO_CAO_PHAN_TICH_KET_QUA_SMOKE_TEST_VA_LO_TRINH_BENCHMARK_KHANG.md](file:///e:/KLTN-ADAS/reference_khang/BAO_CAO_PHAN_TICH_KET_QUA_SMOKE_TEST_VA_LO_TRINH_BENCHMARK_KHANG.md) để lưu trữ toàn bộ nội dung phân tích, thảo luận chuyên sâu về kết quả chạy thực tế trên Kaggle, đánh giá tính khả thi bàn giao và đối chiếu với chuẩn Review 1 (`adas_review_1_presentation_en.html`).

## 2. Các tệp tin tác động
- `reference_khang/CONG_VIEC_KHANG_DEPTH_TTC.md`: Thêm Mục 5 (Giai đoạn 2: Master Notebook Thực nghiệm thật 7 Cells + Mục 5.1 DepthAnythingV2Adapter).
- `reference_khang/BAO_CAO_PHAN_TICH_KET_QUA_SMOKE_TEST_VA_LO_TRINH_BENCHMARK_KHANG.md` [NEW]: Tài liệu tổng hợp toàn bộ kết quả thảo luận và phân tích kỹ thuật.

## 3. Nội dung chi tiết
- **Cập nhật `CONG_VIEC_KHANG_DEPTH_TTC.md`**:
  - Giữ nguyên Mục 4 (Giai đoạn 1: Smoke Test 7 Cells).
  - Bổ sung Mục 5 (Giai đoạn 2: Empirical Benchmark trên `Depth Anything V2 Metric Small`, dữ liệu thật `KITTI Depth`, chuỗi TTC thật, xuất `frames.jsonl`).
  - Bổ sung Mục 5.1: Class `DepthAnythingV2Adapter(BaseAdapter)` để tích hợp vào Full Pipeline.
- **Biên soạn tài liệu phân tích mới**:
  - Ghi nhận chi tiết kết quả chạy Cell 4, 5, 6 trên Kaggle.
  - Phân tích bản chất: dữ liệu hardcoded mock data, tại sao chưa thể bàn giao.
  - Phân tích đối chiếu tương quan với Triết & Quân.
  - Đối chiếu yêu cầu trong `adas_review_1_presentation_en.html`.
  - Kết luận và khuyến nghị kỹ thuật.

## 4. Xác minh
Đảm bảo tính toàn vẹn của tệp `CONG_VIEC_KHANG_DEPTH_TTC.md`, các liên kết chéo và định dạng Markdown chuẩn mực.
