# RULE 04: ACADEMIC REPORTING, ANONYMIZATION & WORKSPACE MANAGEMENT

> **Phạm vi áp dụng**: Mọi báo cáo học thuật, tài liệu đối chứng (`reference/`), bài thuyết trình và quản lý nhiệm vụ.

---

## 1. Giấu Tên Riêng Cá Nhân & Trung Lập Học Thuật (Anonymization)

1. **Tuyệt Đối Không Đưa Tên Riêng Vào Tài Liệu**:
   - Không đưa tên riêng thành viên (`Triết`, `Khang`, `Quân`), MSSV hay đại từ nhân xưng vào tiêu đề, đề mục, nội dung, bảng biểu của các tài liệu học thuật (`reference/*.md`, `reference/*.html`, slide).
   - Chuẩn hóa sang tên gọi phân hệ chuyên môn:
     * `Phân hệ 1: Phát hiện & Bám vết Vật thể Thời gian thực (Object Detection & Tracking)`
     * `Phân hệ 2: Phát hiện Làn đường & Cảnh báo Chệch làn (Lane Detection & LDW)`
     * `Phân hệ 3: Ước lượng Độ sâu Đơn mục & Tính toán Thời gian Va chạm (Monocular Depth & TTC)`
     * `Hệ thống Tích hợp Toàn diện (Master Integrated Pipeline)`
   - Diễn giải phương pháp bằng đại từ trung tính: *"Phương pháp đề xuất"*, *"Nghiên cứu này"*, *"Nhóm tác giả"*.

2. **Loại Bỏ Hoàn Toàn Văn Phong Cường Điệu Phóng Đại**:
   - Tuyệt đối CẤM từ ngữ tự khen ngợi: *"tính tin cậy tuyệt đối"*, *"không một vết nứt"*, *"loại trừ ngẫu nhiên may rủi"*, *"điểm ngọt Pareto hoàn hảo"*, *"bức tranh toàn cảnh đỉnh cao"*, *"đột phá vô song"*, *"thần kỳ"*.
   - CẤM các tiền tố khẩu hiệu: `[XÁC THỰC THỰC TẾ 100%]`, `[HOÀN HẢO]`, `[ĐỈNH CAO SOTA]`.
   - Diễn đạt khách quan, khiêm tốn, mọi kết luận đều phải có số liệu đo đạc cụ thể và nguồn trích dẫn.

---

## 2. Quy Chuẩn Không Dùng Dấu Đô-la Trong Tin Nhắn Trao Đổi (Zero-Dollar Chat Rule)

- **Lý do kỹ thuật**: Ký tự đô-la khi kết hợp với tiếng Việt, ký hiệu `%`, đơn vị vật lý thường làm vỡ parser KaTeX của giao diện IDE, gây lỗi hiển thị toàn bộ tin nhắn.
- **Quy tắc**: Trong toàn bộ tin nhắn chat với Người dùng, CẤM dùng dấu đô-la để bao công thức toán.
- Biểu diễn bằng văn bản thường hoặc Unicode: ví dụ `Z_calib = alpha * Z_pred + beta`, `TTC <= 2.0s`, `FPS >= 30`, `15m`, `20%`.
- Chỉ sử dụng KaTeX chuẩn tắc bên trong các tệp tài liệu báo cáo `.md`.

---

## 3. Quy Chuẩn Đường Dẫn Khả Chuyển (Portable Paths)

- Tuyệt đối KHÔNG gắn cứng đường dẫn chứa ổ đĩa máy cá nhân (`e:/...`, `c:/...`, `d:/...`, `file:///...`).
- Mọi đường dẫn liên kết tài liệu phải sử dụng `/KLTN-ADAS/...` hoặc đường dẫn tương đối để tương thích khi chạy trên Kaggle, Google Colab hay Linux server.

---

## 4. Quản Lý Kế Hoạch & Báo Cáo Nhiệm Vụ (Plans & Walkthroughs)

- Mỗi nhiệm vụ phải lưu thành cặp file riêng biệt trong thư mục `implementation_plans/`:
  + Kế hoạch: `implementation_plans/implementation_plan_<ten_nhiem_vu>.md`
  + Báo cáo kết quả: `implementation_plans/walkthrough_<ten_nhiem_vu>.md`
- Không ghi đè chung một file `implementation_plan.md` duy nhất.

---

## 5. Nguồn Chứng Thực Khoa Học Độc Lập

- Các tài liệu thảo luận nội bộ (`reference/*.md`, `implementation_plans/*.md`) chỉ là tài liệu làm việc nội bộ, KHÔNG được dùng làm nguồn chứng thực (verification source) cho các khẳng định khoa học.
- Nguồn chứng thực hợp lệ duy nhất:
  1. Nhật ký thực nghiệm nguyên bản (Raw logs, CSV đo đạc từ GPU thật).
  2. Các công bố khoa học chính thức (paper arXiv, CVPR, ECCV, IEEE TPAMI...) và benchmark chuẩn.
