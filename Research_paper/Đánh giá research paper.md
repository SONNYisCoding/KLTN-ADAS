1. Những lỗi CHƯA ĐẠT còn tồn đọng (Cần sửa ngay trước khi nộp)
Dù đã nâng cấp rất mạnh, bản thảo vẫn còn 6 lỗi kỹ thuật và nhất quán dữ liệu dễ khiến phản biện nghi ngờ độ tin cậy của bài:

Mâu thuẫn số liệu nghiêm trọng (chênh lệch gấp 10 lần) giữa Hình 6 và Mục 5.3:

Ở Mục 5.3 (trang 5), văn bản báo cáo sai số vận tốc trên 21 chuỗi là 3.66 m/s (Theil-Sen, TTC MAE = 3.10 s) và 3.71 m/s (1D Kalman, TTC MAE = 5.12 s).

Nhưng ngay ở Hình 6(a) (trang 9), biểu đồ lại vẽ sai số vận tốc là 0.21 m/s (Theil-Sen) và 0.33 m/s (1D Kalman) với đường mục tiêu $\le 0.50\text{ m/s}$, còn Hình 6(b) vẽ TTC bám sát LiDAR sai số chỉ ~0.05 s.

Bài báo không hề giải thích mối liên hệ giữa hai bộ số liệu chênh nhau hơn 10 lần này (rõ ràng Hình 6 là ảnh cũ từ bản 1 dùng độ sâu full-res, chưa được đồng bộ với thực nghiệm 21 chuỗi $154 \times 518$ ở bản 2).

Mâu thuẫn độ trễ giữa Bảng 1, Hình 2(a) và Bảng 2:

Bảng 1 ghi độ trễ của YOLOv10s là 9.31 ms, YOLOv8s là 10.57 ms, YOLO11s là 10.83 ms.

Nhưng Hình 2(a) ngay phía trên lại vẽ là 8.82 ms, 9.65 ms, 10.42 ms; còn Bảng 2 ngay phía dưới lại ghi 8.86 ms, 8.76 ms, 9.49 ms. Cả ba cùng nằm trên một trang giấy (trang 6) nên reviewer sẽ phát hiện ra ngay.

Phương trình (1) ở Mục 4.4 không khớp với hệ thống thực tế ở Mục 5.3:
Phương trình (1) vẫn để cứng hệ số $\alpha = 0.997823, \beta = 0.059170$ (của thí nghiệm full-res cũ), trong khi hệ thống thời gian thực $154 \times 518$ thực sự triển khai lại dùng hệ số zero-leakage $\alpha = 0.6434, \beta = -0.0897$. Nên để phương trình (1) ở dạng tổng quát $(\alpha, \beta)$ và đưa giá trị cụ thể vào Mục Thực nghiệm.
Tráo số liệu ở Bảng 8 (Ablation):
Bảng 8 là thực nghiệm trên 3 chuỗi (834 khung hình), nhưng ở dòng Proposed Full, bạn lại điền con số 25.98 ms của lần chạy độc lập 21 chuỗi rồi chú thích nhỏ ở dưới rằng thực đo trong phiên ablation là 27.34 ms. Quy tắc khoa học bắt buộc điền đúng 27.34 ms vào bảng để công bằng với 8 biến thể còn lại.
Hình 10 VẪN BỊ MẤT ẢNH HOÀN TOÀN:
Ở trang 12, chú thích (a) Near-Field Occlusion..., (b) High-Contrast Shadows..., (c) Unmarked Intersection... vẫn trống trơn, không có hình ảnh nào được hiển thị phía trên.
Bảng 3 (CULane) vẫn chỉ kiểm thử trên 315 khung hình:
Dù đã thêm chú thích minh bạch ở chân bảng, nhưng với tốc độ 4.70 ms/khung hình của UFLDv2-R18, việc chạy toàn bộ 34.680 ảnh test của CULane trên GPU T4 chỉ mất chưa đầy 3 phút. Reviewer sẽ đặt câu hỏi tại sao không chạy toàn bộ tập test để so sánh trực diện.


2. Soi dấu vết "AI viết" ở phiên bản 2 (Góc nhìn khó tính)
Bạn đã dọn sạch các dấu vết lộ liễu của bản 1 (lỗi dấu **, tên biến synergistic_v3, v5.4, run_id, cấu trúc gạch đầu dòng rập khuôn ở Mục 4.5 và 6.1). Tuy nhiên, nếu soi thật kỹ, vẫn còn 4 dấu vết tinh vi của LLM:

Nhịp điệu câu "Gạch ngang dài (Em-dash) + Đuôi phân từ (-ing)": Đây là cấu trúc câu cực kỳ đặc trưng của các mô hình ngôn ngữ lớn khi viết tiếng Anh học thuật, lặp lại dày đặc ở Mục 1 và Mục 2:

"predict no dense metric depth map—precluding physical range Z... while remaining vulnerable to..."

"The central hypothesis of this study is that decoupling...—while tightly coupling them geometrically...—achieves..."

"Recent zero-shot metric depth foundation models—ZoeDepth [25]...—resolve focal-scale ambiguity..."

Từ vựng mang sắc thái "kịch tính/báo chí" đặc trưng của AI:

"exposes a fundamental architectural tension" (Mục 1)

"Compounding these issues," (Mục 1)

"slashes error from 5.36 m to 1.44 m" (Mục 5.3 — trong văn phong IEEE, tác giả thường dùng "reduces", rất ít khi dùng "slashes")

"For complete transparency," (Mục 5.3) và "warrant explicit discussion" (Mục 6.2).

Các trạng từ mở đầu câu kiểu nhấn mạnh thành tích: "Notably,", "Crucially,", "Most importantly," xuất hiện liên tiếp ở Mục 5.4 và 5.5.

Sót lại các mã nội bộ chưa được giải thích (Artifacts từ log/code):

Bảng 4 ghi "Transparent Tier-3" nhưng toàn bài không hề định nghĩa Tier-1 và Tier-2 là gì.

Bảng 9 dùng các mã "H1/H3", "H4/H5", "G1"–"G6" mà không có chỗ nào trong bài giải thích chữ H và G viết tắt của cái gì.

Chú thích Hình 6 nhắc đến "12-combination matrix" nhưng không còn xuất hiện hay giải thích ở bất kỳ đâu trong phần nội dung.

Hình 8 vẫn còn nhãn [CASE_4] trên thanh HUD.

Cụm từ mang hơi hướng Agentic AI ở mục Declarations:
Cụm "static manuscript auditing" trong phần AI-Assisted Writing Disclosure và "SHA-256-sealed benchmark manifests" trong Data Availability nghe rất giống thuật ngữ quy trình làm việc của AI Agent hơn là văn phong công bố học thuật thông thường.


3. Checklist chỉnh sửa nhanh để chốt bản nộp
Ưu tiên 1 (Chống Reject ngay vòng đầu):

Chèn đủ 3 ảnh cho Hình 10.

Đồng bộ lại Hình 6 (hoặc giải thích rõ Hình 6(a) đo trên bộ full-res LiDAR 4.294 cặp, còn số liệu 3.66/3.71 m/s ở Mục 5.3 đo trên toàn bộ 21 chuỗi compressed $154 \times 518$).

Cập nhật lại cột Det (ms) ở Bảng 1 cho khớp với Hình 2(a) và Bảng 2.

Đổi 25.98 ms trong ô Proposed Full của Bảng 8 về đúng 27.34 ms thực đo.

Xóa giá trị cứng $\alpha = 0.997823, \beta = 0.059170$ khỏi Phương trình (1).

Ưu tiên 2 (Khử mùi AI và trau chuốt học thuật):

Thay toàn bộ mã nội bộ H1/H3, G1–G6 trong Bảng 9 bằng tên nhóm tiêu chí rõ nghĩa (ví dụ: Spatial Stability, Temporal Consistency, Corridor Geometry); bỏ chữ Tier-3 ở Bảng 4 và bỏ cụm 12-combination matrix ở chú thích Hình 6.

Cắt ngắn các câu dùng cặp dấu — ... — ở Mục 1 và Mục 2 thành các câu đơn/câu ghép ngắn gọn hơn; thay các từ "slashes", "exposes a fundamental architectural tension", "warrant explicit discussion" bằng văn phong khoa học khô ráo, trung tính ("reduces", "creates a trade-off", "We note three limitations").

Ở phần AI-Assisted Writing Disclosure, viết gọn lại theo đúng mẫu chuẩn của IEEE/Elsevier: "Generative AI tools were used solely for English grammar and readability editing; the authors reviewed and edited all content and take full responsibility for the publication."
