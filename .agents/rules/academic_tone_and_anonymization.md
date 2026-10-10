# RULE: ACADEMIC TONE & ANONYMIZATION OF RESEARCH DOCUMENTS

Mọi AI Agent khi làm việc trong workspace KLTN-ADAS phải tuân thủ nghiêm ngặt quy tắc về văn phong học thuật và bảo toàn tính trung lập của tài liệu:

1. **Tuyệt đối không đưa tên riêng cá nhân vào tài liệu**:
   - Không đưa tên riêng của các thành viên (ví dụ: `Triết`, `Khang`, `Quân`), mã số sinh viên (MSSV) hay đại từ nhân xưng vào tiêu đề, đề mục, nội dung văn bản hoặc bảng biểu trong các tài liệu nghiên cứu học thuật (`reference/*.md`, `reference/*.html`, báo cáo đối chứng).
   - Chuẩn hóa sang danh xưng phân hệ hoặc vai trò học thuật:
     * `Phân hệ 1: Phát hiện & Bám vết Vật thể Thời gian thực (Object Detection & Tracking)`
     * `Phân hệ 2: Phát hiện Làn đường & Cảnh báo Chệch làn (Lane Detection & LDW)`
     * `Phân hệ 3: Ước lượng Độ sâu Đơn mục & Tính toán Thời gian Va chạm (Monocular Depth & TTC)`
     * `Hệ thống Tích hợp Toàn diện (Master Integrated Pipeline)`
   - Trong văn bản diễn giải phương pháp, sử dụng cụm từ khoa học trung tính: *"Nghiên cứu đề xuất"*, *"Phương pháp đề xuất"*, *"Nhóm tác giả"*.

2. **Loại bỏ hoàn toàn văn phong cường điệu, ảo giác mang tính Agent**:
   - Tuyệt đối CẤM sử dụng các từ ngữ phóng đại, tự khen ngợi hoặc tuyệt đối hóa như: *"tính tin cậy tuyệt đối"*, *"không một vết nứt"*, *"loại trừ ngẫu nhiên may rủi"*, *"điểm ngọt Pareto hoàn hảo"*, *"bức tranh toàn cảnh đỉnh cao"*, *"đột phá vô song"*, *"thần kỳ"*, v.v.
   - CẤM sử dụng các tiền tố khẩu hiệu/PR mang tính Agent như: `[XÁC THỰC THỰC TẾ 100%]`, `[HOÀN HẢO]`, `[ĐỈNH CAO SOTA]`.
   - Diễn đạt khách quan, khiêm tốn học thuật, mọi kết luận kỹ thuật phải đi kèm số liệu đo đạc cụ thể và nguồn trích dẫn.

3. **Chuẩn hóa cú pháp KaTeX / Toán học trong tài liệu Markdown**:
   - Không bọc đơn vị vật lý và kích thước pixel vào thẻ Math KaTeX.
   - Biểu diễn kích thước pixel bằng ký tự Unicode chuẩn (`32 × 32 pixels`), không gõ sai chính tả `\imes`.
   - Viết đơn vị đo lường vật lý ở dạng văn bản thường ngoài khối math (`80 km/h`, `13.85 ms`, `> 30 m`), chỉ dùng thẻ math cho các biến và công thức toán học thực sự ($mAP_{50}$, $v_z = \frac{dZ}{dt}$, $TTC$).

4. **Không đưa tài liệu làm việc nội bộ làm nguồn chứng thực khoa học**:
   - Các kế hoạch nghiên cứu, báo cáo thảo luận nội bộ hay đề cương nhóm (`reference/*.md`, `implementation_plans/*.md`) chỉ là tài liệu tham khảo/thực hiện nội bộ, tuyệt đối KHÔNG đưa vào làm nguồn chứng thực (verification source) cho các số liệu hay khẳng định trong tài liệu học thuật.
   - Cơ sở xác thực khoa học chỉ gồm: (1) Nhật ký thực nghiệm nguyên bản (Raw logs, CSV đo đạc tự thân), và (2) Các công bố khoa học chính thức (arXiv, hội nghị quốc tế, tạp chí) cùng các bộ benchmark chính thống.

5. **Quy chuẩn đường dẫn khả chuyển (Portable Paths)**:
   - Tuyệt đối KHÔNG gắn cứng đường dẫn tuyệt đối chứa tên ổ đĩa máy cá nhân (như `e:/...`, `file:///e:/...`, `c:/...`, `d:/...`).
   - Mọi đường dẫn liên kết tệp tin trong repo phải sử dụng đường dẫn gốc dự án `/KLTN-ADAS/...` hoặc đường dẫn tương đối để đảm bảo tài liệu không bị hỏng liên kết khi clone sang môi trường khác (Kaggle, Google Colab, server Linux).

