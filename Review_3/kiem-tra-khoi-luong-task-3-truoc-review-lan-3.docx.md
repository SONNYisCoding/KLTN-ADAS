# **Kiểm tra khối lượng Task 3 trước Review lần 3**

Trước khi bước vào buổi báo cáo chính thức trước Hội đồng Review lần 3 (Bảo vệ Đồ án Tốt nghiệp), mỗi nhóm các bạn phải tự đối chiếu với bảng kiểm tra (checklist) dưới đây. Nhóm cần rà soát và xác định chính xác tình trạng thực hiện từng hạng mục (đã xong, đang làm, hay chưa làm), đồng thời chuẩn bị kỹ kịch bản trả lời các câu hỏi phản biện dự kiến từ phía Hội đồng đánh giá.

## **Giai đoạn 1: Giao diện Người dùng (UI/UX), Đóng gói & Tối ưu hóa Mô hình**

Giai đoạn này đánh giá khả năng đưa mô hình AI từ môi trường thực nghiệm (Notebook/Script) lên ứng dụng hoàn chỉnh, có giao diện tương tác trực quan cho người dùng cuối và đạt chỉ số tối ưu suy luận thực tế.

### **Checklist Hạng mục Bắt buộc**

Các nhóm cần chuẩn bị và trình diễn đầy đủ các sản phẩm cụ thể theo bảng dưới đây:

| Hạng mục | Sản phẩm cụ thể phải trình ra được |
| :---- | :---- |
| **1.1 Thiết kế UI/UX & Input Layer** | Giao diện cho phép nhập liệu đúng chuẩn bài toán: nhập văn bản, tải file tài liệu (PDF/DOCX), tải ảnh/video, thu âm voice. Có cơ chế phản hồi tương tác mượt mà. |
| **1.2 Processing & Streaming Response** | Đối với bài toán LLM/RAG, bắt buộc có tính năng streaming response (hiển thị câu trả lời gõ chữ real-time) để tối ưu trải nghiệm người dùng. |
| **1.3 Trực quan hóa Output & Feedback** | Hiển thị output trực quan: highlight tài liệu nguồn được truy xuất (đối với RAG), bounding box/mask (đối với Computer Vision), biểu đồ phân tích (đối với dữ liệu dạng bảng). Lưu lịch sử hội thoại/dự đoán và có nút thu nhận phản hồi (Thumbs Up/Down, Edit Ground Truth). |
| **1.4 Tối ưu hóa Mô hình (Inference Optimization)** | Báo cáo áp dụng kỹ thuật nén/tối ưu: Quantization (INT8, FP16/BF16), Pruning, Distillation, hoặc chuyển đổi runtime (ONNX Runtime, TensorRT, vLLM, Ollama, TGI). |
| **1.5 Bảng Đo lường Benchmark** | Bảng so sánh chỉ số *Trước* và *Sau* khi tối ưu: Latency (ms/token hoặc FPS), Memory Footprint (RAM/VRAM chiếm dụng) và mức độ ảnh hưởng tới hiệu năng mô hình (Accuracy, F1, BLEU). |
| **1.6 Yêu cầu riêng cho đề tài RAG/LLM** | Trích dẫn (Citation & Attribution) kèm tên file, trang, metadata. Quản lý Context Window (Buffer/Summary Memory). Tích hợp lớp Guardrails ngăn chặn Prompt Injection, Jailbreak và nội dung độc hại. |

### **Câu hỏi Phản biện Dự kiến từ Hội đồng**

**Về Kiến trúc Giao diện & Trải nghiệm:**

* *Vì sao nhóm lựa chọn khung công nghệ UI này (Streamlit/Gradio cho demo hoặc React/Next.js cho production)? Khả năng mở rộng và chịu tải của frontend khi có nhiều truy cập cùng lúc ra sao?*  
* *Cơ chế Streaming response được xử lý như thế nào ở phía Backend API và hiển thị ở Frontend? Có gặp rủi ro mất kết nối hoặc tràn bộ nhớ đệm (buffer memory) không?*

**Về Tối ưu hóa & Hiệu năng Suy luận:**

* *Kỹ thuật Quantization hay Runtime Optimization mà nhóm áp dụng đã làm giảm bao nhiêu ms Latency và bao nhiêu MB/GB VRAM? Sự đánh đổi giữa tốc độ xử lý và độ chính xác (Accuracy/F1-score) là bao nhiêu %?*  
* *Nhóm đo lường chỉ số Latency (ms/token hoặc FPS) trên hạ tầng phần cứng cụ thể nào (GPU/CPU model)? Số liệu này là đo trung bình qua bao nhiêu lượt thử nghiệm?*

**Về Đề tài RAG & LLM Security:**

* *Khi câu hỏi nằm ngoài cơ sở tri thức (Out-of-Domain), hệ thống xử lý như thế nào để ngăn chặn hiện tượng ảo giác (Hallucination) và từ chối trả lời đúng trích dẫn?*  
* *Nhóm đã thử nghiệm các kịch bản tấn công Prompt Injection hoặc Jailbreak chưa? Lớp Guardrails của nhóm hoạt động theo cơ chế nào?*

## **Giai đoạn 2: Hoàn thiện Hạ tầng MLOps & DevOps**

Giai đoạn MLOps và DevOps đo lường năng lực đóng gói phần mềm, tự động hóa quy trình phát triển và khả năng giám sát hệ thống vận hành trong môi trường Production.

### **Checklist Hạng mục Bắt buộc**

| Hạng mục | Sản phẩm cụ thể phải trình ra được |
| :---- | :---- |
| **2.1 Tự động hóa CI/CD Pipeline** | File cấu hình Pipeline (GitHub Actions hoặc GitLab CI). Nhóm phải show được lịch sử chạy tự động: CI (Check Code Style, Linting, Unit Test cho Data & API) và CD (Build Docker Image, push lên Registry, deploy lên Server). |
| **2.2 Đóng gói Microservices** | Cấu hình docker-compose.yml chứa đầy đủ các container dịch vụ riêng biệt: Frontend UI, Backend API Gateway, AI Inference Server, Vector Database (đối với RAG), và Database lưu giữ user/chat history. |
| **2.3 Giám sát & Ghi log (Monitoring & Logging)** | Hệ thống giám sát vận hành: Prometheus \+ Grafana (đo CPU, RAM, GPU, API Response Time) hoặc LangSmith / Phoenix / Arize (đo chỉ số chất lượng RAG/LLM: Latency, Token Cost, Hallucination Score). |

### **Câu hỏi Phản biện Dự kiến từ Hội đồng**

**Về Quy trình CI/CD & Đóng gói Container:**

* *Hội đồng muốn xem trực tiếp lịch sử chạy Deployment trên GitHub Actions/GitLab CI. Lô ppplpNhóm hãy giải thích các bước trong workflow khi có một commit mới vào nhánh main.*  
* *Nếu một máy sạch clone repository của nhóm về và chạy lệnh docker-compose up, hệ thống có khởi chạy thành công ngay lập tức không? Có phụ thuộc vào đường dẫn tuyệt đối hay môi trường cá nhân của các bạn không?*

**Về Kiến trúc Microservices & Giám sát:**

* *Các dịch vụ container giao tiếp với nhau qua giao thức nào (REST API, gRPC, WebSocket)? Khi một dịch vụ như Vector Database bị nghẽn, các dịch vụ còn lại xử lý rủi ro ra sao?*  
* *Nhóm theo dõi chỉ số tài nguyên và chi phí sử dụng Token bằng công cụ nào? Hãy trình diễn Dashboard giám sát thực tế.*

## **Giai đoạn 3: Kiểm thử Hệ thống Toàn diện**

Giai đoạn kiểm thử đảm bảo hệ thống AI hoạt động ổn định, chính xác ở cấp độ mô-đun, chịu được tải cao từ nhiều người dùng đồng thời và đạt mức độ hài lòng thực tế từ người dùng cuối.

### **Checklist Hạng mục Bắt buộc**

| Hạng mục | Sản phẩm cụ thể phải trình ra được |
| :---- | :---- |
| **3.1 Unit Testing & Integration Testing** | Tập kịch bản test (Test Scripts) và báo cáo chạy kiểm thử thành công các mô-đun quan trọng: Data Ingestion Pipeline, các Endpoint của API Backend, và Model Inference Pipeline. |
| **3.2 Kiểm thử Hiệu năng & Tải (Load & Stress Testing)** | Báo cáo kiểm thử bằng công cụ chuyên dụng (Locust, JMeter, K6) với các chỉ số định lượng: Số lượng người dùng đồng thời (Concurrent Users), Throughput (RPS \- Requests Per Second), Average Response Time, và Tỷ lệ lỗi (Failure Rate) dưới tải cao. |
| **3.3 Kiểm thử Trải nghiệm Người dùng (UAT)** | Kết quả khảo sát đánh giá thực tế từ tập người dùng/chuyên gia (User Acceptance Test) được đo lường qua các chỉ số tiêu chuẩn như CSAT hoặc SUS (System Usability Scale). |

### **Câu hỏi Phản biện Dự kiến từ Hội đồng**

**Về Khả năng Chịu tải & Giới hạn Hệ thống:**

* *Hệ thống của nhóm chịu được tối đa bao nhiêu người dùng đồng thời (Concurrent Users) trước khi thời gian phản hồi vượt ngưỡng chấp nhận được hoặc bị sập?*  
* *Chỉ số RPS (Requests Per Second) lớn nhất mà API Backend xử lý thành công là bao nhiêu? Tỷ lệ lỗi (Failure Rate) khi đẩy tải lên đỉnh điểm là bao nhiêu %?*

**Về Đánh giá UAT & Trải nghiệm Thực tế:**

* *Khảo sát UAT của nhóm được thực hiện trên bao nhiêu người dùng? Điểm số SUS/CSAT đạt được là bao nhiêu và điểm yếu lớn nhất mà người dùng phản hồi là gì?*

## **Giai đoạn 4: Quyển Báo cáo Đồ án Tốt nghiệp (Thesis Documentation)**

Quyển báo cáo là công trình khoa học toàn diện phản ánh toàn bộ kết quả nghiên cứu, thiết kế, thực nghiệm và triển khai đồ án, có độ dài từ 60 đến 100 trang và tuân thủ strictly cấu trúc quy chuẩn Academic.

### **Checklist Bố cục 6 Chương Bắt buộc**

Nhóm cần tự kiểm tra sự đầy đủ của quyển báo cáo theo cấu trúc chuẩn sau:

| Phần / Chương | Nội dung bắt buộc phải có |
| :---- | :---- |
| **Phần Đầu** | Trang bìa, Trang phụ bìa, Nhiệm vụ Đồ án, Lời Cam đoan, Lời Cảm ơn, Mục lục, Danh mục Bảng/Hình/Từ viết tắt, Abstract (tiếng Việt & tiếng Anh). |
| **Chương 1: Mở đầu** | Lý do chọn đề tài, Tính cấp thiết của bài toán, Mục tiêu đề tài, Phạm vi & Đối tượng nghiên cứu, Bố cục quyển báo cáo. |
| **Chương 2: Cơ sở Lý thuyết & Tổng quan Nghiên cứu** | Tổng quan các nghiên cứu liên quan (SOTA, Related Works), Cơ sở lý thuyết về mô hình, giải thuật (ML, Deep Learning, LLM, RAG, Vector DB...). |
| **Chương 3: Phân tích & Thiết kế Hệ thống** | Bài toán chi tiết, Phương pháp đề xuất (Proposed Method), Quy trình xử lý dữ liệu (Data Pipeline), Thiết kế kiến trúc hệ thống (System Architecture, Microservices, Sequence Diagram, Database Schema). |
| **Chương 4: Thực nghiệm & Đánh giá Kết quả** | Thống kê Dataset, Xử lý mất cân bằng, Môi trường & Hyperparameters, Metrics đánh giá, Bảng kết quả 2 Baseline vs Proposed V1/V2, Failure Cases Analysis, Ablation Study, Trực quan hóa kết quả. |
| **Chương 5: Cài đặt Sản phẩm & Triển khai** | Mô tả giao diện UI/UX (Screenshots & Workflows), Triển khai DevOps/MLOps (Docker, CI/CD, Monitoring), Kết quả kiểm thử hệ thống (Latency, Load testing, UAT). |
| **Chương 6: Kết luận & Hướng Phát triển** | Tóm tắt các kết quả cốt lõi đã đạt được, Nhìn nhận thẳng thắn những hạn chế tồn đọng, Đề xuất hướng nâng cấp tiếp theo. |
| **Phần Cuối Quyển** | Tài liệu Tham khảo (trích dẫn chuẩn IEEE hoặc APA), Phụ lục (Link Source code, Hướng dẫn cài đặt, Bảng số liệu chi tiết). |

### **Câu hỏi Phản biện Dự kiến từ Hội đồng**

**Về Tính Học thuật & Chuẩn mực Trích dẫn:**

* *Trích dẫn tài liệu tham khảo trong quyển báo cáo có nhất quán theo chuẩn IEEE/APA không? Các công trình nghiên cứu được dùng làm Baseline ở Task 1 và Task 2 đã được trích dẫn đầy đủ chưa?*  
* *Kết quả kiểm tra đạo văn (Plagiarism check) của quyển báo cáo là bao nhiêu %? Nhóm có đảm bảo tính nguyên bản của các đoạn văn phân tích không?*

**Về Sự Thống nhất giữa Thiết kế và Cài đặt:**

* *Sơ đồ kiến trúc phần mềm và Database Schema ở Chương 3 có khớp hoàn toàn với mã nguồn triển khai thực tế được trình bày ở Chương 5 không?*

## **Giai đoạn 5: Bộ Slide & Thuyết trình Bảo vệ Chính thức (Final Defense Slide)**

Bộ slide thuyết trình là phương tiện truyền tải chính trong 15–20 phút báo cáo trước Hội đồng. Bộ slide cần gói gọn từ 20 đến 25 slide, tập trung vào đóng góp cốt lõi, kết quả thực nghiệm và demo sản phẩm.

### **Checklist Khung Slide Chuẩn (20–25 Slide)**

| Phần Slide | Slide | Nội dung bắt buộc phải trình bày |
| :---- | :---- | :---- |
| **Trang Bìa** | 1 | Tên đề tài Đồ án Tốt nghiệp, các bạn thực hiện, Giảng viên hướng dẫn, Tên Hội đồng / Khoa / Trường. |
| **Phần 1: Đặt Vấn đề & Mục tiêu** | 2–3 | Thực trạng bài toán, các hạn chế hiện có (Pain points). Mục tiêu và 3–4 đóng góp cốt lõi (Key Contributions) của đồ án. |
| **Phần 2: Phương pháp Đề xuất** | 4–6 | Sơ đồ End-to-End Pipeline từ Input → Model → Output. Phương pháp cải tiến cốt lõi so với Baseline (Kiến trúc, Loss function, RAG Optimization). Cơ chế Data Engineering & Vector DB (nếu RAG). |
| **Phần 3: Kết quả Thực nghiệm** | 7–11 | Thống kê Dataset & Xử lý Imbalance. Bảng so sánh Benchmark giữa Baseline 1, Baseline 2, Proposed V1, Proposed V2. Ablation Study, Phân tích lỗi (Failure Cases), Trực quan hóa (Confusion Matrix, Loss Curves, t-SNE). |
| **Phần 4: Artifact & Kiến trúc Sản phẩm** | 12–15 | Sơ đồ Kiến trúc Hệ thống & Microservices Docker. Quy trình MLOps/DevOps (CI/CD Pipeline). Báo cáo kiểm thử hệ thống (Load testing, UAT). Demo Sản phẩm (Live Demo hoặc Video Clip). |
| **Phần 5: Kết luận & Hướng Phát triển** | 16–17 | Tổng kết đóng góp cốt lõi và tự đánh giá mức độ hoàn thành. Nhìn nhận hạn chế và định hướng phát triển tương lai. |
| **Trang Kết thúc** | 18 | Lời Cảm ơn đến Hội đồng, GVHD và Q\&A. |

### **Các Lỗi Thường Gặp ở Slide Cần Tránh**

**Các điểm trừ cần khắc phục ngay trước buổi bảo vệ:**

* **Slide dày đặc chữ:** Thiếu biểu đồ, mô hình khối và hình ảnh trực quan hóa.  
* **Bảng số liệu thiếu chuyên nghiệp:** Không in đậm chỉ số tốt nhất, không ghi rõ đơn vị đo (ms, %, FPS, MB, RPS).  
* **Cỡ chữ quá nhỏ:** Chữ nhỏ hơn 18 pt gây khó theo dõi cho thành viên Hội đồng ngồi xa.  
* **Thiếu tính phê bình tự thân:** Không có slide trình bày thẳng thắn về hạn chế và rủi ro kỹ thuật của đề tài.  
* **Không có kịch bản dự phòng:** Không chuẩn bị sẵn Video Demo quay màn hình thao tác mượt mà khi mạng hoặc server gặp sự cố trong buổi bảo vệ trực tiếp.

## **Giai đoạn 6: Hồ sơ & Bàn giao Sản phẩm Task 3**

Trước ngày bảo vệ chính thức, các nhóm phải đóng gói hoàn chỉnh và bàn giao toàn bộ sản phẩm đồ án (Artifacts) cho Khoa/Hội đồng.

### **Checklist Hồ sơ Bàn giao**

| STT | Hồ sơ / Sản phẩm bàn giao | Chi tiết yêu cầu |
| :---- | :---- | :---- |
| **6.1** | **Repository Mã nguồn Chính thức** | Mã nguồn trên GitHub/GitLab tổ chức theo cấu trúc chuẩn (src/, tests/, configs/, docker/, docs/). File README.md chuyên nghiệp hướng dẫn chạy docker-compose up, Swagger API Docs, và các bước tái lập kết quả thực nghiệm. |
| **6.2** | **Quyển Báo cáo Đồ án Tốt nghiệp** | File PDF Báo cáo chính thức \+ Quyển báo cáo in bìa cứng mạ vàng đúng số lượng quy định của Khoa. |
| **6.3** | **Model & Artifact Storage** | Checkpoints/Weights của mô hình tốt nhất được lưu trữ công khai/truy cập được (HuggingFace Hub, Google Drive, hoặc S3/MinIO) cùng tập dữ liệu chuẩn đã qua xử lý. |
| **6.4** | **Slide & Video Demo** | File Slide thuyết trình chính thức (định dạng PPTX và PDF) cùng Video Demo (độ dài 3–5 phút) quay lại toàn bộ thao tác trải nghiệm UI/UX thực tế. |

### **Câu hỏi Phản biện Dự kiến từ Hội đồng**

**Về Khả năng Tái lập (Reproducibility):**

* *Mã nguồn và Model Checkpoint của nhóm đã được đóng gói đầy đủ chưa? Người ngoài có thể tự clone repository và chạy lại đúng kết quả thực nghiệm mà nhóm đã báo cáo không?*

## **Bảng Tự Đánh giá Khối lượng Task 3 trước Review lần 3**

Các nhóm bắt buộc hoàn thành việc tự đánh giá và điền link/file bằng chứng chứng minh trước buổi báo cáo Review lần 3:

| STT | Hạng mục công việc | Chưa làm | Đang làm | Hoàn thành | Bằng chứng cụ thể (Link / File / Commit) |
| :---- | :---- | :---- | :---- | :---- | :---- |
| **1** | Giao diện UI/UX (nhập liệu, hiển thị, lịch sử, feedback) |  |  |  |  |
| **2** | Tích hợp Streaming Response (cho đề tài LLM/RAG) |  |  |  |  |
| **3** | Tối ưu hóa mô hình (Quantization/Runtime/Nén model) |  |  |  |  |
| **4** | Bảng đo lường Benchmark Latency & Memory Footprint |  |  |  |  |
| **5** | Trích dẫn nguồn (Citation) & Lớp Guardrails (cho RAG) |  |  |  |  |
| **6** | Pipeline CI/CD tự động (GitHub Actions / GitLab CI) |  |  |  |  |
| **7** | Kiến trúc Microservices với Docker Compose |  |  |  |  |
| **8** | Hệ thống Monitoring & Logging (Grafana/LangSmith) |  |  |  |  |
| **9** | Kiểm thử Unit Test & Integration Test |  |  |  |  |
| **10** | Kiểm thử Tải & Hiệu năng (Load/Stress Test \- RPS, Latency) |  |  |  |  |
| **11** | Kiểm thử Trải nghiệm Người dùng (UAT \- CSAT/SUS) |  |  |  |  |
| **12** | Quyển Báo cáo Đồ án Tốt nghiệp (60–100 trang, 6 chương) |  |  |  |  |
| **13** | Kiểm tra trích dẫn IEEE/APA & Đạo văn (Plagiarism) |  |  |  |  |
| **14** | Bộ Slide Thuyết trình Bảo vệ (20–25 slide, 5 phần) |  |  |  |  |
| **15** | Rà soát lỗi trình bày Slide (Font, Bảng, Trực quan hóa) |  |  |  |  |
| **16** | Repository mã nguồn chuẩn hóa (README, Docker, API Docs) |  |  |  |  |
| **17** | Lưu trữ Model Checkpoints & Dataset công khai |  |  |  |  |
| **18** | Video Demo thao tác sản phẩm (3–5 phút) |  |  |  |  |

## **Lưu ý Quan trọng cho các Nhóm các bạn**

Dựa trên kinh nghiệm đánh giá đồ án tốt nghiệp, Hội đồng đưa ra những lưu ý cốt lõi giúp nhóm đạt kết quả tối ưu trong buổi bảo vệ:

1. **Trung thực với Số liệu Thực nghiệm:**  
    Hội đồng đánh giá rất cao nhóm nhận diện rõ các hạn chế về độ trễ (latency), tải hệ thống hoặc failure cases và giải thích được nguyên nhân kỹ thuật, thay vì đưa ra các con số đẹp nhưng không thể tái lập hoặc chứng minh được.  
2. **Mọi Nhận xét phải Định lượng bằng Con số:**  
    Tất cả báo cáo tối ưu và kiểm thử phải có con số cụ thể. Tránh sử dụng các từ định tính chung chung như "chạy nhanh hơn", "tối ưu đáng kể", "chịu tải tốt". Hãy báo cáo rõ ràng: *"Thời gian phản hồi giảm 42% (từ 350ms xuống 203ms)", "VRAM giảm 3.2GB nhờ Quantization INT8", "Hệ thống chịu được tối đa 150 concurrent users với RPS đạt 85"*.  
3. **Tính Tái lập (Reproducibility) là Bắt buộc:**  
    Mọi kết quả công bố trong báo cáo và slide phải tái lập được. Toàn bộ mã nguồn, file cấu hình Docker, seed, hyperparameters phải được commit đầy đủ trên repository chính thức.  
4. **Phân công Trả lời Phản biện:**  
    Mỗi thành viên trong nhóm phải nắm rõ toàn bộ kiến trúc hệ thống từ Data Pipeline, Model Inference, đến DevOps và UI/UX, không chỉ riêng phần việc cá nhân phụ trách.  
5. **Tập Luyện Thuyết trình & Kịch bản Dự phòng:**  
    Nhóm cần chủ động chạy thử thuyết trình toàn bộ slide đúng thời lượng quy định (15–20 phút). Đồng thời, bắt buộc quay sẵn Video Demo 3–5 phút chất lượng cao để sẵn sàng trình chiếu nếu đường truyền internet hoặc server demo gặp sự cố kỹ thuật tại hội trường.

