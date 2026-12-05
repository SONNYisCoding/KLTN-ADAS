Quy trình nộp bài vào *Journal of Real-Time Image Processing* (JRTIP — Springer Nature) hiện được thực hiện trực tuyến qua hệ thống của Springer Nature (cổng **SNAPP** hoặc **Editorial Manager** tùy đợt chuyển đổi của tạp chí). Dưới đây là hướng dẫn từng bước từ khâu đóng gói file đến khi hoàn tất nộp bài.

## **1\. Chuẩn bị bộ hồ sơ trước khi mở cổng nộp**

Trước khi đăng nhập hệ thống, hãy chuẩn bị sẵn 4 thành phần sau trong một thư mục riêng:

* **Bản thảo PDF hoàn chỉnh:** Đã sửa xong 3 tiểu tiết hiển thị cuối cùng (dấu \<≤ ở Bảng 6, dấu chấm thừa ở chú thích Bảng 8, link DOI tài liệu \[22\]).  
* **Gói mã nguồn LaTeX (nén thành 1 file .zip):** Chứa file .tex chính, file .bib, toàn bộ file ảnh gốc (Fig1–Fig10, định dạng .pdf/.png/.eps độ phân giải $\geq 300dpi$) và các file cấu hình của gói sn-jnl (.cls, .bst).  
* **Cover Letter:** Xuất từ file Markdown sang **PDF** hoặc **Word (.docx)** sạch (không còn ký tự \*\*, \*), đồng thời lưu sẵn một bản text thuần phòng trường hợp hệ thống yêu cầu dán trực tiếp vào ô văn bản.  
* **Thông tin phụ trợ:**  
  * **ORCID iD:** Tạo miễn phí tại orcid.org nếu chưa có (Springer yêu cầu liên kết cho Corresponding Author).  
  * **Danh sách 3–5 phản biện đề xuất (Suggested Reviewers):** Ghi sẵn Họ tên, Trường/Viện, **email công vụ** (tránh dùng Gmail) và lý do ngắn gọn (1 câu). Bạn có thể chọn các tác giả uy tín trong chính mảng ADAS / Real-Time Vision (nhưng không cùng trường, không có quan hệ đồng tác giả trong 3–5 năm gần đây).

## **2\. Truy cập đúng cổng nộp chính thức**

> 1. Mở trang chủ chính thức của *Journal of Real-Time Image Processing* trên **Springer Nature Link**: \[https\://link.springer.com/journal/11554\](https\://link.springer.com/journal/11554)  
> 2. Bấm vào nút **Submit manuscript** ở cột bên phải (hệ thống sẽ tự động chuyển hướng sang cổng nộp chính thức của tạp chí).  
> 3. Đăng nhập bằng tài khoản **Springer Nature** (hoặc đăng ký mới, ưu tiên dùng email @fpt.edu.vn nếu có và liên kết trực tiếp với ORCID).

## **3\. Các bước điền biểu mẫu nộp bài (Step-by-Step)**

> 1. **Chọn loại bài (Article Type):**  
>    Chọn **Original Research** (hoặc *Original Research Paper*). Không chọn *Special Issue* trừ khi bạn đang nộp theo lời mời của một số đặc biệt cụ thể.  
> 2. **Tải tệp lên hệ thống (Upload Files):**  
   * Tải **bản thảo PDF** ở mục chính (**Manuscript**).  
   * Tải **file .zip mã nguồn LaTeX** vào mục nguồn (**LaTeX Source / Editable Manuscript** hoặc *Related files* tùy giao diện cổng). Nếu cổng yêu cầu tải rời từng file để tự biên dịch PDF, hãy tải file .tex, .bib và toàn bộ hình ảnh cùng cấp thư mục, chọn đúng nhãn (*Manuscript*, *Figure*, *LaTeX supporting file*).  
   * Tải file **Cover Letter** ở mục tương ứng (hoặc dán ở bước sau).  
> 3. **Nhập siêu dữ liệu bài báo (Manuscript Details / Metadata):**  
   * **Title:** Dán tiêu đề đầy đủ *MonoClothoid-ADAS: Decoupled Monocular Perception and 3D Clothoid Fusion for Collision and Lane Warning*.  
   * **Abstract:** Dán bản Abstract đã rút gọn (\~198 từ). Lưu ý chuyển các ký hiệu LaTeX như $\leq$, $\times$ sang ký tự Unicode chuẩn (≤, ×, ±) để hiển thị sạch trên trang hệ thống.  
   * **Keywords:** Nhập 4–6 từ khóa cách nhau bằng dấu phẩy (theo đúng danh sách trong bản thảo).  
   * **Classifications / Subject Areas (nếu có):** Chọn các nhóm gần nhất như *Real-Time Image Processing*, *Computer Vision*, *Autonomous Driving / ADAS*, *Deep Learning*.  
> 4. **Khai báo tác giả và đơn vị (Authors & Affiliations):**  
   * Điền đầy đủ tên (Minh-Triet vào First Name, Nguyen vào Last Name), email, ORCID và Affiliation (AiTA Lab, Department of Artificial Intelligence, FPT University, Ho Chi Minh City, Vietnam).  
   * Đánh dấu chọn **Corresponding Author**. (Nếu có đồng tác giả thì thêm đủ và kiểm tra đúng thứ tự đứng tên khớp với bản thảo PDF.)  
> 5. **Điền Cover Letter và các Tuyên bố bắt buộc (Declarations & Compliance):**  
   * Dán hoặc đính kèm **Cover Letter**.  
   * **Funding:** Chọn *No funding was received for conducting this study*.  
   * **Competing Interests:** Chọn *The author has no relevant financial or non-financial interests to disclose*.  
   * **Ethics Approval / Human Participants:** Chọn *Not applicable* (giải thích ngắn: nghiên cứu chỉ sử dụng các bộ dữ liệu giao thông công khai BDD100K, CULane, KITTI).  
   * **Data Availability:** Dán đúng câu trong mục *Declarations* (*available from the corresponding author upon reasonable request*).  
   * **Use of Generative AI:** Khai báo trung thực giống hệt mục *AI-Assisted Writing Disclosure* trong bài (chỉ dùng hỗ trợ biên tập ngữ pháp/trình bày tiếng Anh).  
> 6. **Đề xuất phản biện (Suggested Reviewers — nếu có mục này):**  
   * Nhập 3–4 chuyên gia bạn đã chuẩn bị sẵn. Bạn có thể bỏ qua mục *Opposed Reviewers* nếu không có lý do đặc biệt.  
> 7. **Chọn hình thức xuất bản (Publishing Option — RẤT QUAN TRỌNG):**  
   * Chọn **Subscription / Traditional Publishing** nếu bạn muốn **miễn phí đăng (0 USD)**.  
   * Chỉ chọn *Open Access (Open Choice)* nếu bạn hoặc trường có nguồn chi trả phí APC (khoảng \>2.500–3.000 USD). *(Một số cổng Springer sẽ hỏi bước chọn Open Access sau khi bài được chấp nhận, nhưng nếu hệ thống hỏi ngay lúc nộp, hãy đọc kỹ trước khi tích.)*  
> 8. **Kiểm tra bản dựng cuối cùng và Xác nhận (Review & Submit):**  
   * Bấm **Build PDF / Preview Submission** để hệ thống tạo file tổng hợp cuối cùng.  
   * **Bắt buộc tải file PDF đó về mở kiểm tra từng trang:** xem bảng biểu, hình ảnh, công thức toán và tài liệu tham khảo có bị lỗi hiển thị không.  
   * Khi mọi thứ khớp 100%, bấm **Approve & Submit Manuscript**. Hệ thống sẽ gửi email xác nhận kèm mã số bản thảo (Manuscript ID, dạng JRTIP-D-26-XXXXX hoặc mã UUID của SNAPP).

## **4\. Theo dõi trạng thái sau khi nộp**

Sau khi nộp thành công, bài của bạn sẽ đi qua các mốc trạng thái chính trên cổng tác giả:

* **Submission received / Technical Check (3–7 ngày):** Nhân viên kỹ thuật của Springer kiểm tra trùng lặp (iThenticate), độ phân giải ảnh, thiếu tuyên bố đạo đức/dữ liệu hay lỗi file nguồn. **Hãy kiểm tra email (kể cả mục Spam) hằng ngày trong tuần đầu** — nếu bị trả về sửa kỹ thuật (*Returned to Author*), đây chỉ là yêu cầu bổ sung hành chính, bạn sửa và nộp lại ngay trong 1–2 ngày.  
* **Editor Assigned / With Editor (1–3 tuần):** Tổng biên tập và Biên tập viên chuyên trách đọc Abstract, Cover Letter và lướt bài để quyết định có gửi phản biện hay không.  
* **Under Review (1–3 tháng):** Bài đã vượt qua vòng sàng lọc và đang được gửi cho các phản biện chuyên môn.  
* **Reviews Completed / Decision in Process:** Đủ báo cáo phản biện, biên tập viên đang tổng hợp để ra quyết định (*Minor Revision*, *Major Revision*, hoặc *Reject*).

Nếu đến bước chuẩn bị danh sách **Suggested Reviewers** mà bạn muốn mình gợi ý tiêu chí lọc nhanh 3–4 nhà nghiên cứu phù hợp từ chính danh mục tài liệu tham khảo trong bài, cứ nhắn mình nhé.