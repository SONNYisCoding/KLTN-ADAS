Phiên bản 6 đã chuyển sang đúng template chuẩn của Springer Nature (sn-jnl), tinh gọn Abstract rất tốt và cập nhật gọn gàng phần Hình 1 \+ Mục 6.2. Tuy nhiên, quá trình chuyển đổi template và soạn Cover Letter phát sinh **3 lỗi nghiêm trọng (nguy cơ bị trả bài ngay vòng kiểm duyệt kỹ thuật — Desk Check)** cùng một số lỗi biên tập nhỏ cần sửa dứt điểm trước khi nộp.

### **1\. Lỗi nghiêm trọng — Bắt buộc sửa ngay**

* **Tràn lề và cắt mất cột ở TOÀN BỘ 10 bảng (Table 1 – Table 10):** Khi chuyển từ bố cục rộng sang template 1 cột hẹp của Springer (sn-jnl), hầu hết các bảng đều vượt quá bề rộng trang giấy và bị cắt cụt bên phải:  
  * **Table 1 (tr. 5):** Mất hoàn toàn 4 cột cuối (Net Fwd, NMS, Total Det, Track FPS).  
  * **Table 2 (tr. 7):** Mất 3 cột cuối (IDF1, HOTA, Net Fwd) và bị cắt chữ tiêu đề MOTA.  
  * **Table 3 (tr. 7):** Mất cột Overall F1 / Speed, cột Cross (FP) bị vỡ dấu ngoặc.  
  * **Table 4 (tr. 9):** Mất 3 cột cuối (Cal. AbsRel, δ \< 1.25, Track MAE) và cắt đôi cột Cal. MAE.  
  * **Table 5 (tr. 9\) & Table 6 (tr. 10):** Bị cắt mất hoàn toàn cột cuối (Gate Decision ở Bảng 5 và Mean Share (%) ở Bảng 6).  
  * **Table 7 (tr. 11):** Mất toàn bộ nửa phải (MAE\_ω, Pearson r, Safety/Lock, Recall, F1, Specificity).  
  * **Table 8 (tr. 11):** Mất cột VL2 / LDW Stby, Horizon Err. và cắt cụt cột Jitter.  
  * **Table 9 (tr. 11):** Cắt nhẹ mép phải cột Status (Statu, Passe, All Pas).  
  * **Table 10 (tr. 13):** Mất 2 cột cuối (3D FCW F1, Adj.-Lane Supp.) và cắt cụt dòng ghi chú chân bảng.  
  * **Cách sửa trong LaTeX:** Bọc từng bảng trong \\resizebox{\\textwidth}{\!}{...} (kèm \\setlength{\\tabcolsep}{3pt}), hoặc chuyển các bảng quá rộng (Bảng 1, 4, 7, 8, 10\) sang bảng xoay ngang \\begin{sidewaystable}...\\end{sidewaystable} của gói rotating. Ngoài ra, bạn có thể kiểm tra tùy chọn 2 cột iicol của sn-jnl (\\documentclass\[sn-mathphys-num,iicol\]{sn-jnl}) kết hợp \\begin{table\*} cho bảng rộng toàn trang — đây là cách hiển thị đẹp và gọn nhất cho các tạp chí Springer.  
* **Mâu thuẫn đơn vị công tác (Affiliation) giữa Bản thảo và Cover Letter:**  
  * Trong bản thảo PDF (tr. 1), cả hai tác giả cùng ghi 1 đơn vị duy nhất là AiTA Lab, Department of Artificial Intelligence, FPT University, Ho Chi Minh City, Vietnam.  
  * Trong Cover Letter, tác giả liên hệ **Dinh-Hung Nguyen** lại ghi đơn vị là GECT Co., Ltd., Ho Chi Minh City, Vietnam.  
  * **Cách sửa:** Bắt buộc đồng nhất 100% đơn vị của tác giả liên hệ trên cả Bản thảo, Cover Letter và form nộp bài trên hệ thống Springer Editorial Manager (nếu thầy thuộc cả hai nơi thì khai báo 2 affiliation 1,2 trên trang đầu bài báo).  
* **Mâu thuẫn cam kết về Dữ liệu bổ sung (Supplementary Data):**  
  * Cover Letter ghi: *"archived in our supplementary data package"* (ngụ ý bạn sẽ tải kèm gói dữ liệu bổ sung khi nộp bài).  
  * Mục *Data and Code Availability* trong bài báo (tr. 15\) lại ghi: *"available upon reasonable request"*.  
  * **Cách sửa:** Nếu bạn không định nộp kèm file zip dữ liệu bổ sung lên hệ thống, hãy sửa lại câu cuối trong Cover Letter thành *"available from the corresponding author upon reasonable request"* để khớp hoàn toàn với bài báo.

### **2\. Lỗi biên tập & Tài liệu tham khảo trong bản PDF v6**

* **Hỏng link DOI ở tài liệu \[21\] (RESA, tr. 17):** Link hiện bị đứt đoạn thành \[https\://doi.org/10.1609/aaai.v35i4\](https\://doi.org/10.1609/aaai.v35i4).. (thiếu mã đuôi 16469). Cần sửa lại trong file .bib thành 10.1609/aaai.v35i4.16469.  
* **Lỗi viết thường sau dấu hỏi ở tài liệu \[29\] (KITTI, tr. 17):** Tiêu đề đang hiển thị "Are we ready for autonomous driving? the KITTI vision benchmark suite." do BibTeX tự động chuyển chữ thường. Bạn bọc ngoặc nhọn {The} (và tương tự {Depth Anything V2} ở \[27\]) trong file .bib để giữ đúng chữ hoa.  
* **Chưa đồng nhất Fig. và Figure:** Template Springer tự động đặt chú thích hình là Fig. 1, Fig. 2..., trong khi phần văn bản vẫn gọi là Figure 1, Figure 2.... Theo chuẩn Springer, bạn nên dùng Fig. X khi đứng giữa câu và chỉ dùng Figure X khi đứng đầu câu.  
* **Kiểm tra ký hiệu đầu dòng ở Mục 1 (tr. 2):** Trong bản PDF trích xuất, 2 gạch đầu dòng đầu tiên của danh sách đóng góp (We formulate... và We introduce...) không hiện rõ ký hiệu chấm tròn • như gạch đầu dòng thứ 3 — bạn nhớ kiểm tra trực quan file PDF xem định dạng \\begin{itemize} có bị lỗi không.

### **3\. Chỉnh sửa nhanh cho Cover Letter (COVER\_LETTER\_JRTIP\_SPRINGER.md)**

* **Xóa sạch cú pháp Markdown và LaTeX thô:** Trước khi xuất Cover Letter sang PDF/Word (hoặc dán vào ô Cover Letter trên Editorial Manager), cần xóa toàn bộ dấu backtick (\`YOLOv10s\`, \`1 \-\> 3 \-\> 2 \-\> 4\`, \`VL2\`) và chuyển các công thức LaTeX ($\leq 35.0ms$, $3.25\times --3.77\times$) sang ký tự chuẩn (≤ 35.0 ms, 3.25×–3.77×).  
* **Bỏ chi tiết thừa để gọn trong 1 trang A4:** Nội dung Cover Letter hiện viết rất đúng trọng tâm *JRTIP* (nhấn mạnh GPU T4 70W, Parity/Speed Gates, đối chứng cùng GPU trên 8.008 khung hình), chỉ cần lược bớt một vài con số chi tiết đã có trong Abstract (như dải phần trăm lặp lại ở gạch đầu dòng thứ 3\) và đồng nhất lại phần chữ ký affiliation là đạt chuẩn nộp bài.
