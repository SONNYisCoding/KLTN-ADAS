# **Kiểm tra khối lượng Task 2 trước Review lần 2**

Trước khi báo cáo trước hội đồng review2, mỗi nhóm hãy tự đối chiếu với checklist dưới đây và trả lời tình trạng từng hạng mục:  **đã xong, đang làm, hay chưa làm**. Các bạn, hãy trả lời các câu hỏi phản biện dự kiến) ở cuối mỗi giai đoạn .

## **Giai đoạn 1: Dữ liệu (Dataset Pipeline)**

### **Checklist cần có**

| Mục | Sản phẩm cụ thể phải trình ra được |
| :---- | :---- |
| 1.1 Nguồn dữ liệu | Bảng: nguồn (URL/tên dataset), Online/Offline, số mẫu, định dạng, dung lượng, các trường dữ liệu |
| 1.2 Làm sạch & gán nhãn | Flowchart làm sạch (dedup, noise, missing, chuẩn hóa), công cụ gán nhãn, tiêu chí gán nhãn, Kappa (nếu có nhiều người gán nhãn) |
| 1.3 Thống kê & mất cân bằng | Bảng Train/Val/Test, biểu đồ class distribution, **nhận xét bằng con số** |
| 1.4 Xử lý mất cân bằng | Kỹ thuật áp dụng, biểu đồ trước/sau |
| 1.5 (Nhóm RAG) | Chunking, embedding, vector DB, schema metadata, grounding, file output JSONL/Parquet |

### **Câu hỏi dự kiến**

* **Dữ liệu offline của nhóm có bao nhiêu mẫu?** Nếu nhóm chỉ dùng public dataset thì ghi rõ, không bịa số liệu offline.  
* **Nhận xét mất cân bằng của các em là định lượng hay định tính?** Câu "dữ liệu mất cân bằng nhẹ" sẽ bị trừ điểm. Phải là kiểu: *"Lớp A: 8.200 mẫu (82%), lớp B: 500 mẫu (5%), tỷ lệ imbalance ratio 16:1"*.  
* **Các em chia Train/Val/Test trước hay sau khi augmentation/oversampling?** Nếu augment trước khi chia thì bị **data leakage**. Chỉ được xử lý mất cân bằng trên tập Train. Val/Test giữ nguyên phân bố gốc.  
* **Có kiểm tra trùng lặp giữa các tập không?** Ảnh gần giống nhau nằm ở cả Train và Test làm kết quả ảo.  
* **Nhãn do ai gán, kiểm tra chất lượng thế nào?** Nếu một người gán thì nói rõ, nếu nhiều người thì phải có Cohen's/Fleiss' Kappa.  
* **Vì sao chọn kỹ thuật xử lý mất cân bằng này?** Cần lý do gắn với đặc thù dữ liệu, không phải "vì phổ biến".

### **Với nhóm RAG:**

* Vì sao chọn chunk size và overlap này? Có thử nghiệm so sánh không?  
* Tổng số token là bao nhiêu? Chi phí hoặc thời gian embedding ước tính?  
* Schema metadata gồm những trường nào? Nếu câu hỏi nằm ngoài tài liệu thì hệ thống phản hồi ra sao (chống hallucination)?

## **Giai đoạn 2: Tái dựng 2 Baseline**

### **Checklist**

* Cả 2 baseline **chạy được và có kết quả** trên dataset của nhóm  
* Cấu hình đồng nhất: hardware, seed, learning rate, optimizer, epochs, batch size  
* Bảng so sánh **Paper và Thực nghiệm** cho từng baseline (Accuracy, Precision, Recall, F1, mAP, BLEU... tùy bài toán)  
* Phần **Gap Analysis** bằng văn bản có lập luận

### **Câu hỏi**

* **Kết quả của các em thấp hơn paper bao nhiêu điểm phần trăm?** Thấp hơn không phải là lỗi, nhưng không giải thích được mới là lỗi.  
* **Nguyên nhân chênh lệch là gì?** Hãy phân loại: (a) domain gap, dataset khác paper; (b) hyperparameters khác; (c) tiền xử lý khác; (d) paper dùng pretrained/tập huấn luyện lớn hơn. Có bằng chứng hay chỉ suy đoán?  
* **Chạy mấy lần, seed nào?** Nên chạy ít nhất 3 seed và báo cáo mean ± std. Một lần chạy duy nhất rất dễ bị phản biện.  
* **Baseline đã được tune công bằng chưa?** Nếu baseline chưa tune mà proposed method đã tune thì so sánh thiếu công bằng.  
* **Nếu kết quả thực nghiệm CAO hơn paper thì sao?** Hãy kiểm tra ngay khả năng rò rỉ dữ liệu.

## **Giai đoạn 3: Proposed Method (V1 đến Vn)**

### **Checklist**

* Proposed V1 đã cài đặt và chạy xong  
* Bảng so sánh Baseline 1; Baseline 2 ; V1  
* Trực quan hóa: Confusion Matrix, Loss/Metric curves, Grad-CAM/Attention (nếu phù hợp)  
* **Failure cases**: hình ảnh/văn bản dự đoán sai cụ thể kèm phân tích nguyên nhân  
* Đề xuất V2 (và V3...) **dựa trên lỗi của V1**, có bảng theo dõi tiến trình  
* Đánh giá khả thi: accuracy, latency/FPS, model size, môi trường triển khai Task 3

### **Câu hỏi**

* **V1 có "tín hiệu cải thiện" không? Ở chỉ số nào, hơn bao nhiêu?** Nếu V1 không tốt hơn baseline, hãy trung thực nói rõ và phân tích. Đó vẫn là kết quả khoa học hợp lệ, miễn là có giải thích và hướng khắc phục.  
* **Cải thiện này có ý nghĩa thống kê không, hay chỉ nằm trong dao động giữa các seed?** Mức tăng 0,3% với std là 0,5% thì chưa kết luận được gì.  
* **V2 sửa lỗi nào của V1?** Mỗi phiên bản phải trả lời được: *"Lỗi X quan sát ở V1 → giả thuyết nguyên nhân → thay đổi Y ở V2 → kết quả"*. Không chấp nhận kiểu "thử thêm cho thử".  
* **Ablation study đã tách riêng đóng góp của từng thành phần chưa?** Bảng cần có từng module thêm vào một, để biết cái nào thực sự hiệu quả.  
* **Failure case các em chọn là ngẫu nhiên hay cherry-pick?** Nên phân nhóm lỗi (ví dụ: 40% do nhiễu nền, 30% do lớp thiểu số, 20% nhãn sai...) thay vì chỉ show vài ví dụ.  
* **Kết luận khả thi của các em dựa trên số liệu nào?** Phải có latency, model size đo thực tế, trên phần cứng cụ thể.

### **Với nhóm RAG**

* Hệ thống đã tách thành các service riêng chưa: Ingestion, Retrieval, LLM Generation, API Gateway/Frontend?  
* docker-compose up có chạy được từ máy sạch không? Có Dockerfile cho từng service không?  
* Pipeline CI/CD (GitHub Actions/GitLab CI) có chạy thật không: lint, unit test, build image, deploy? Cho xem lịch sử Deployment .  
* Đã đánh giá chất lượng retrieval và generation chưa (Recall@k, MRR, faithfulness...)?

## **Phần slide (18–25 slide)**

| Slide | Nội dung bắt buộc |
| :---- | :---- |
| 1-2 | Tiêu đề (tên đề tài, mã nhóm, sinh viên, GVHD) và Agenda |
| 3-6 | Chương I: nguồn dữ liệu, làm sạch/gán nhãn, mất cân bằng, kết quả xử lý (có biểu đồ) |
| 7-9 | Chương II: cấu hình môi trường, bảng Paper vs Group, Gap Analysis |
| 10-14 | Chương III: kiến trúc V1, kết quả V1, failure cases, đề xuất V2, bảng ablation tổng hợp |
| 15-18 | Chương IV: visual results, đánh giá khả thi, kế hoạch Task 3, Cảm ơn và Q\&A |

### **Lỗi thường gặp ở slide**

* Slide chỉ toàn chữ, thiếu biểu đồ và hình minh họa  
* Biểu đồ không có tiêu đề, nhãn trục, chú thích  
* Bảng so sánh không in đậm kết quả tốt nhất, không ghi rõ đơn vị  
* Chữ nhỏ hơn cỡ 18 pt, đọc không được từ cuối phòng  
* Không có slide nào nói thẳng **hạn chế và rủi ro** của đề tài

## **Paper (nếu nhóm viết bài nghiên cứu)**

Link download file Springer Template : 

[https\://drive.google.com/file/d/1Lky-DcJ3GCuiAUVJzIBo\_\_vjSJAh4dbM/view?usp=sharing](https://drive.google.com/file/d/1Lky-DcJ3GCuiAUVJzIBo__vjSJAh4dbM/view?usp=sharing)

* Dùng **Springer Template (LNCS)**, độ dài **6–8 trang**  
* Cấu trúc gợi ý: Abstract, Introduction, Related Work, Dataset, Methodology, Experiments, Results & Discussion, Conclusion, References  
* Bảng và hình phải đúng định dạng của template, trích dẫn nhất quán  
* Kiểm tra đạo văn và trích dẫn đầy đủ cho các baseline

## **Bảng tự đánh giá task 2**

Các nhóm điền trước buổi review:

| Hạng mục | Chưa làm | Đang làm | Xong | Bằng chứng (link/file) |
| :---- | :---: | :---: | :---: | :---- |
| Bảng thống kê nguồn dữ liệu |  |  |  |  |
| Quy trình làm sạch và gán nhãn |  |  |  |  |
| Phân tích mất cân bằng (định lượng) |  |  |  |  |
| Xử lý mất cân bằng, biểu đồ trước/sau |  |  |  |  |
| Baseline 1 chạy xong |  |  |  |  |
| Baseline 2 chạy xong |  |  |  |  |
| Bảng Paper vs Thực nghiệm |  |  |  |  |
| Gap Analysis |  |  |  |  |
| Proposed V1 chạy xong |  |  |  |  |
| Failure case analysis |  |  |  |  |
| V2 (và các bản tiếp theo) |  |  |  |  |
| Bảng ablation tổng hợp |  |  |  |  |
| Đánh giá latency/model size |  |  |  |  |
| Slide 18–25 trang |  |  |  |  |
| (RAG) Docker, microservices, CI/CD |  |  |  |  |
| (Nếu có) Paper Springer 6–8 trang |  |  |  |  |

## **Lưu ý:**

1. **Trung thực với số liệu.** Hội đồng đánh giá cao nhóm nhận ra V1 chưa tốt và biết lý do hơn là nhóm đưa ra kết quả đẹp nhưng không giải thích được.  
2. **Mọi nhận xét phải có con số.** Tránh các câu như "khá tốt", "cải thiện đáng kể", "mất cân bằng nhẹ".  
3. **Mọi kết quả phải tái lập được.** Có code, seed, config được lưu trong repo.  
4. **Phân công trả lời phản biện.** Mỗi thành viên phải hiểu toàn bộ pipeline, không chỉ phần mình làm.  
5. **Tập thuyết trình trước ít nhất một lần,** đúng thời lượng quy định.

Nhóm cần báo cáo cho thầy biết: **nhóm mình đang ở hạng mục nào, và hạng mục nào đang gặp khó khăn nhất?**