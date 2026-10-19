# Kế Hoạch Tái Cấu Trúc Cell 3 & Cell 4 Notebook Phân Hệ 2 (Tuân Thủ Quy Tắc Số 1)

## 1. Mục Tiêu & Yêu Cầu Kỹ Thuật
Thực thi nghiêm ngặt **Quy tắc Số 1 Tối thượng** trong [AGENTS.md](file:///e:/KLTN-ADAS/.agents/AGENTS.md):
- **Tuyệt đối không gán cứng số liệu giả**: Xóa bỏ hoàn toàn mảng tĩnh `lane_benchmarks = [...]`.
- **Đo đếm thực nghiệm thực chất 100%**:
  + Nạp mô hình PyTorch `UFLD-ResNet18` từ checkpoint `culane_res18.pth`.
  + Nạp ảnh thật từ `kltn-adas-culane-eval`, tiền xử lý tensor, forward pass qua GPU Tesla T4.
  + Đo Latency thuần GPU bằng `torch.cuda.synchronize()`, đo Peak VRAM bằng `torch.cuda.max_memory_allocated()`.
  + Giải mã vạch kẻ từ tensor `preds`, đọc file nhãn Ground Truth `.lines.txt` thật để tính Line IoU và F1 thực nghiệm.
  + Chạy thuật toán cổ điển Canny + Hough ROI trên cùng tập ảnh thật để đo đạc đối sánh.
- **Phân định minh bạch với số liệu bài báo gốc**:
  + Tách thành 2 bảng riêng: Bảng thực đo trên máy (`screening_measured_culane.csv`) và Bảng tham chiếu lý thuyết (`screening_literature_references.csv`).
  + Trong biểu đồ Pareto ở Cell 4: Phân biệt rõ điểm thực đo (Solid marker) và điểm tham chiếu bài báo (Hollow marker).

---

## 2. Kế Hoạch Các Bước Thực Hiện Chi Tiết

- [x] **Task 1: Xây dựng bộ đo đạc thực nghiệm thực chất trong Cell 3 (`THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md`)**:
  - [x] 1.1. Khởi tạo mạng UFLD-ResNet18 standalone PyTorch và nạp trọng số `culane_res18.pth`.
  - [x] 1.2. Viết hàm giải mã Row-Anchor classification và hàm tính Line IoU diện tích giao thoa dải vạch (ribbon dilation 30px) với Ground Truth `.lines.txt`.
  - [x] 1.3. Chạy vòng lặp đo đạc trên tập ảnh đại diện từ `kltn-adas-culane-eval`: đo Latency GPU từng frame, đo Peak VRAM và tính F1 thực tế.
  - [x] 1.4. Chạy thuật toán Canny-Hough thật trên tập ảnh để lấy số đo đối chứng.
  - [x] 1.5. Tách biệt rõ ràng bảng số liệu tham chiếu lý thuyết từ các bài báo gốc (RESA, CLRNet, LaneATT, SCNN).
- [x] **Task 2: Cập nhật Cell 4 biểu đồ Pareto kết hợp thực đo & tham chiếu**:
  - [x] 2.1. Đọc dữ liệu từ cả 2 nguồn (thực đo và tham chiếu bài báo).
  - [x] 2.2. Vẽ biểu đồ Pareto phân định rõ ràng giữa "Đo thực tế trên GPU T4" và "Tham chiếu bài báo gốc".
- [x] **Task 3: Cập nhật tài liệu đối chứng học thuật và đồng bộ HTML**:
  - [x] 3.1. Cập nhật Bảng 5.1 trong [TAI_LIEU_DOI_CHUNG_CHI_TIET_PHAN_HE_2_LANE_DETECTION.md](file:///e:/KLTN-ADAS/reference/TAI_LIEU_DOI_CHUNG_CHI_TIET_PHAN_HE_2_LANE_DETECTION.md).
  - [x] 3.2. Đồng bộ tệp HTML đối chứng bằng `sync_html_docs.py`.
- [x] **Task 4: Lập Báo cáo Nghiệm thu (`walkthrough_tai_cau_truc_cell3_cell4_quan_zero_mock.md`)**.
