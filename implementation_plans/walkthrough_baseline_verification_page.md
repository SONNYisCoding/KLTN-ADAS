# Walkthrough: Đồng bộ Speaker Notes Slide 06 với Nội dung Mới (Dataset & Selected Baseline)

## 1. Kết quả thực hiện
Đã cập nhật toàn diện hệ thống **Speaker Notes (Phím N)** cho Slide 06 trong cả 2 bản trình chiếu:
- [adas_review_1_presentation.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation.html)
- [adas_review_1_presentation_en.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation_en.html)

### Chi tiết các phần được nâng cấp:
1. **🗣️ Kịch bản nói (Thuyết trình ngắn gọn):**
   - Đưa trực tiếp bộ 3 thành phần cho từng người: **Baseline 1 vs Baseline 2 ➔ Selected Baseline (Model + Dataset + Kỳ vọng)**.
   - Giúp người thuyết trình tự tin trình bày mạch lạc theo đúng barem yêu cầu của Hội đồng ("Vì sao chọn mô hình này làm cơ sở?").
2. **🔬 Giảng giải chi tiết & Cơ sở kỹ thuật (Phục vụ phản biện):**
   - **Quân**: Giải thích cơ chế lọc gradient của Canny-Hough, hạn chế nghẽn tuần tự slice-by-slice của SCNN (~133 ms), và giải pháp phân loại neo hàng của UFLDv2 kết hợp làm mịn B-Spline.
   - **Triết**: Giải thích phân tích ngân sách tính toán (loại Medium > 60 GFLOPs), điểm nghẽn NMS (+2.5 ~ 4.0 ms, trễ đuôi p95) của YOLOv8s, giới hạn dung lượng 2.27M của YOLOv10n, và sự lựa chọn điểm ngọt YOLOv10s Dual Heads + ByteTrack.
   - **Khang**: Giải thích độ nhạy cơ khí/hiệu chuẩn của StereoSGBM (disparity NaN khi rung lắc), giới hạn vô hướng $[0, 1]$ của Depth Anything V1 (không tính được TTC), và bước đột phá Metric Depth 1 camera của Depth Anything V2 ViT-S tuân thủ ISO 15623.
3. **📚 Tra cứu chi tiết tại Sub-page minh chứng:**
   - Hướng dẫn tra cứu tức thì qua badge `🔗 Link connect source ↗` dẫn sang [adas_baseline_verification.html](file:///e:/KLTN-ADAS/reference/adas_baseline_verification.html) với bảng đối chứng 3 hàng rõ ràng.


## 2. Khắc phục lỗi vỡ render ký tự toán học (LaTeX Corruption)
- **Nguyên nhân**: Trong JavaScript template literal (chuỗi bọc bằng dấu backtick \`...\`), các ký tự gạch chéo ngược như `\frac`, `\text`, `\le`, `\implies` bị trình biên dịch JS thông dịch thành ký tự điều khiển (ví dụ `\f` bị biến thành Form Feed `\x0C` hiển thị dạng mũi tên đỏ `⭡`, `\t` biến thành Tab `\t`, `\l` thành `l`). KaTeX nhận chuỗi bị sai lệch nên báo lỗi cú pháp bằng chữ đỏ gạch chéo.
- **Giải pháp**:
  - Chuẩn hóa toàn bộ công thức và ký hiệu toán học trong Speaker Notes thành ký tự Unicode và HTML entities hiển thị trực tiếp:
    - `Z = (f · B) / d` (thay cho `\frac{f \cdot B}{d}`)
    - `v_z = dZ/dt` (thay cho `\frac{dZ}{dt}`)
    - `TTC = Z / v_z` (thay cho `\frac{Z}{v_z}`)
    - `0.1 ≤ conf < 0.25` (thay cho `0.1 \le \text{conf} < 0.25`)
    - `d ∈ [0, 1]` (thay cho `d \in [0, 1]`)
    - `F1 < 40%`, `F1 ≥ 76.5%`
    - `mAP₅₀ ≈ 62.5%`, `mAP₅₀ ≥ 58 ~ 60%`
    - Dấu suy ra dạng mũi tên: `➔`
  - Đảm bảo hiển thị hoàn hảo 100%, không phụ thuộc thư viện KaTeX khi mở Drawer Speaker Notes, cỡ chữ to rõ ràng, tự nhiên và tiện lợi nhất cho người thuyết trình đọc trực tiếp.

## 3. Kiểm tra thực tế
- Mở [adas_review_1_presentation.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation.html) hoặc [adas_review_1_presentation_en.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation_en.html).
- Điều hướng tới **Slide 06**.
- Bấm phím **N** (hoặc nút **Notes (N)** trên thanh top bar) để mở ngăn kéo Speaker Notes.
- Xác nhận toàn bộ công thức toán học và ký hiệu hiển thị sắc nét, không còn hiện tượng ký tự đỏ hay mũi tên gạch chéo `\uparrow rac`.

## 4. Nâng cấp Bảng SOTA Benchmark Slide 05 (Paper Badges & Tối ưu bố cục)
- **Thu hẹp & Tối ưu cột Core Limitations**: Rút gọn các cụm từ mô tả hạn chế cốt lõi để chiếm 13% độ rộng, tránh việc cột này chiếm diện tích quá lớn của toàn bảng.
- **Nới rộng cột Model / Publication (24%)**: Tạo đủ không gian cho tên mô hình in đậm và badge liên kết học thuật.
- **Tích hợp Badge Minh chứng Bài báo (Phương án A - Venue + Năm + Icon ↗)**:
  - **YOLOv10** `[arXiv 2024 ↗]`: [arXiv:2405.14458](https://arxiv.org/abs/2405.14458)
  - **ByteTrack** `[ECCV 2022 ↗]`: [arXiv:2110.06864](https://arxiv.org/abs/2110.06864)
  - **UFLDv2** `[TPAMI 2022 ↗]`: [arXiv:2206.07389](https://arxiv.org/abs/2206.07389)
  - **CLRNet** `[CVPR 2022 ↗]`: [arXiv:2203.10350](https://arxiv.org/abs/2203.10350)
  - **Depth Anything V2** `[arXiv 2024 ↗]`: [arXiv:2406.09414](https://arxiv.org/abs/2406.09414)
  - **YOLOPv2** `[arXiv 2022 ↗]`: [arXiv:2208.11434](https://arxiv.org/abs/2208.11434)
- **Hiệu ứng trực quan**: Áp dụng class `.badge-paper-sm` bo góc, nền mờ phát sáng viền cyan neon khi rê chuột (`hover: translateY(-1px)`), mở trực tiếp trong tab mới (`target="_blank"`), đồng bộ hoàn toàn trên cả 2 phiên bản tiếng Việt và tiếng Anh.

## 5. Nâng cấp Toàn diện Speaker Notes Slide 05 (Phân tích Chi tiết 6 Hạn chế Cốt lõi)
- **Bổ sung đủ 6/6 mô hình** (trước đây chỉ có 4 mô hình, thiếu CLRNet và YOLOPv2).
- **Phân tách 2 tầng nội dung**:
  1. *Kịch bản nói (Thuyết trình ngắn gọn)*: Điểm danh nhanh đột phá và hạn chế cốt lõi của từng mô hình theo đúng thứ tự bảng.
  2. *Giảng giải chi tiết & Cơ sở kỹ thuật (Phục vụ phản biện)*: Đi sâu vào bản chất toán học/thuật toán của từng hạn chế:
     - **YOLOv10**: Bản chất thiếu bộ nhớ không-thời gian (Temporal Tracking), gây hiện tượng nhảy loạn ID Switches và không tính được đạo hàm $v_z$.
     - **ByteTrack**: Bản chất phụ thuộc 100% vào Bounding Box của Detector (không có Re-ID), dễ sinh False Tracks nếu Detector rung giật.
     - **UFLDv2**: Giả định hình học quét ngang ($N_{\text{row}} = 72$) thất bại khi góc cua gắt ($> 90^\circ$) hoặc ngã tư phân nhánh.
     - **CLRNet**: Cơ chế Cross-Layer FPN nặng nề ngốn băng thông bộ nhớ, chỉ đạt ~ 35 FPS gây sập hệ thống khi chạy cùng Detection/Depth.
     - **Depth Anything V2**: Đầu ra độ sâu tương đối $d \in [0, 1]$, thiếu đơn vị mét vật lý để tính $TTC = Z / v_z$ theo chuẩn an toàn quốc tế ISO 15623.
     - **YOLOPv2**: Hiện tượng xung đột Gradient (Gradient Conflict) giữa nhánh Segmentation (texture/màu sắc diện rộng) và Detection (viền sắc nhọn cục bộ) trong kiến trúc dùng chung 1 backbone.
- **Chuẩn hóa hiển thị**: 100% sử dụng ký tự Unicode và toán học an toàn, không bị lỗi vỡ font hay ký tự điều khiển trong JS.

