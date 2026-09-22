Xin chào các bạn,

Trong thời gian từ ngày **21/9 đến ngày 26/9**, thầy bận công việc nên không thể trực tiếp hướng dẫn các nhóm. Trong thời gian này, **Hội đồng Review Khóa luận tốt nghiệp sẽ tiến hành Review lần 1**.

Vì vậy, các nhóm cần chủ động chuẩn bị nội dung và slide thật đầy đủ để trình bày trước Hội đồng.

---

### I. Mục tiêu của Review lần 1

Review lần 1 tập trung vào việc đánh giá:

* Nhóm đã xác định rõ bài toán AI hay chưa.  
* Bài toán có ý nghĩa thực tiễn và/hoặc giá trị nghiên cứu hay không.  
* Nhóm có hiểu được tình hình nghiên cứu hiện tại và SOTA hay chưa.  
* Nhóm đã xác định được Research Question và Research Gap hay chưa.  
* Phương pháp AI/ML/DL dự kiến có phù hợp với bài toán hay không.  
* Dataset và phương pháp xây dựng dữ liệu có khả thi hay không.  
* Kế hoạch thực hiện Khóa luận có rõ ràng và khả thi hay không.  
* Nhóm đã nhận diện được các rủi ro, khó khăn và phương án xử lý hay chưa.

---

### II. Nội dung cần chuẩn bị cho Review lần 1

Các nhóm nên trình bày theo đúng thứ tự dưới đây.

#### 1\. Thông tin đề tài và thành viên

**Slide 1 – Title**

* Tên đề tài  
* Mã đề tài  
* Tên nhóm  
* Họ tên các thành viên  
* Mentor/Giảng viên hướng dẫn

**Slide 2 – Team Information**

Trình bày ngắn gọn:

* Thành viên 1 – nhiệm vụ chính  
* Thành viên 2 – nhiệm vụ chính  
* ...  
* Mentor/Giảng viên hướng dẫn

#### 2\. Problem Statement – Bài toán cần giải quyết

Nhóm cần giải thích rõ:

* Bài toán của nhóm là gì?  
* Vấn đề thực tế nào cần giải quyết?  
* Tại sao bài toán này cần sử dụng AI/ML/DL?  
* Đối tượng/người dùng nào sẽ sử dụng kết quả của hệ thống?

Đặc biệt cần làm rõ:

**Input $\\rightarrow$ AI/ML Pipeline $\\rightarrow$ Output**

Ví dụ:

Input là gì?

Model xử lý như thế nào?

Output cuối cùng là gì?

Nên có sơ đồ tổng quan bài toán để Hội đồng dễ hình dung.

#### 3\. Research Question và Research Gap

Nhóm cần xác định:

**Research Question**

* Câu hỏi nghiên cứu chính của đề tài là gì?  
* Nếu có nhiều câu hỏi nghiên cứu, cần phân biệt:  
* Main Research Question  
* Sub Research Questions

**Research Gap**

Nhóm cần chỉ ra:

* Các nghiên cứu hiện tại đã giải quyết được vấn đề gì?  
* Vấn đề nào chưa được giải quyết tốt?  
* Hạn chế của các nghiên cứu hiện tại là gì?  
* Đề tài của nhóm sẽ tập trung giải quyết khoảng trống nào?

Lưu ý: Không nên viết:

*"Chưa có nghiên cứu nào thực hiện vấn đề này."*

Nhóm cần có evidence từ các nghiên cứu trước để chứng minh Research Gap.

#### 4\. Related Work và SOTA

Nhóm cần tìm hiểu và trình bày:

* Hiện tại SOTA của bài toán là gì?  
* Những phương pháp/model nào đang được sử dụng?  
* Những nghiên cứu quan trọng liên quan đến đề tài?  
* Dataset nào thường được sử dụng?  
* Evaluation Metrics nào thường được sử dụng?  
* Kết quả đạt được của các nghiên cứu trước?

Nên trình bày dưới dạng bảng so sánh:

| PAPER | YEAR | METHOD/MODEL | DATASET | METRIC | RESULT | LIMITATION |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- |

Không cần đưa quá nhiều paper. Quan trọng là chọn các nghiên cứu thực sự liên quan và có giá trị làm cơ sở cho đề tài.

#### 5\. Baseline Models

Mỗi nhóm cần trình bày ít nhất 2 Baseline đã tham khảo.

Đối với mỗi Baseline, cần trả lời:

1. Paper/model này giải quyết bài toán như thế nào?  
2. Model/architecture được sử dụng là gì?  
3. Dataset nào được sử dụng?  
4. Kết quả đạt được như thế nào?  
5. Ưu điểm của phương pháp?  
6. Hạn chế của phương pháp?  
7. Nhóm học được gì từ nghiên cứu này?  
8. Nhóm có kế thừa hoặc cải tiến phương pháp này không?

Cuối cùng cần giải thích:

Tại sao nhóm chọn Baseline A/B làm cơ sở để phát triển đề tài?

#### 6\. Proposed Method – Phương pháp dự kiến

Sau khi phân tích SOTA và Baseline, nhóm cần trình bày phương pháp mà nhóm dự kiến thực hiện.

Ví dụ:

* Build model from scratch  
* Transfer Learning  
* Fine-tuning  
* Prompt Engineering  
* RAG  
* Reinforcement Learning  
* Knowledge Distillation  
* Ensemble Learning  
* Hybrid approach  
* Hoặc phương pháp khác phù hợp với bài toán.

Cần trình bày:

**Baseline $\\rightarrow$ Proposed Method $\\rightarrow$ Expected Improvement**

Nhóm cần giải thích:

* Nhóm sẽ sử dụng model nào?  
* Tại sao chọn model đó?  
* Sẽ thay đổi/cải tiến phần nào?  
* Điểm mới của phương pháp là gì?  
* Nhóm kỳ vọng cải thiện metric nào?

#### 7\. Dataset và Data Engineering

Đây là phần rất quan trọng đối với các đề tài AI.

Nhóm cần trình bày:

**Dataset Source**

Dataset lấy từ đâu?

Ví dụ:

* Kaggle  
* Hugging Face  
* GitHub  
* Public Dataset  
* Dataset tự thu thập  
* Dataset tự xây dựng

**Dataset Characteristics**

* Số lượng dữ liệu  
* Các feature  
* Các class/label  
* Train/Validation/Test split  
* Đặc điểm dữ liệu  
* Các vấn đề của dataset

**Data Processing**

Trình bày pipeline:

**Raw Data $\\rightarrow$ Data Cleaning $\\rightarrow$ Preprocessing $\\rightarrow$ Labeling $\\rightarrow$ Data Validation $\\rightarrow$ Train/Validation/Test**

Cần giải thích:

* Xử lý missing data như thế nào?  
* Xử lý duplicate như thế nào?  
* Xử lý noise/outlier như thế nào?  
* Data augmentation có sử dụng không?  
* Label dữ liệu như thế nào?  
* Có nguy cơ data leakage không?  
* Dataset có mất cân bằng không và xử lý như thế nào?

Nếu nhóm tự labeling dữ liệu thì cần trình bày rõ quy trình labeling và tiêu chí gán nhãn.

#### 8\. Evaluation Strategy

Nhóm cần xác định trước:

* Đánh giá model bằng metric nào?  
* Vì sao chọn metric đó?  
* Baseline được đánh giá như thế nào?  
* Proposed Method được đánh giá như thế nào?  
* Có cần Ablation Study không?  
* Có cần Error Analysis không?

Ví dụ:

Accuracy / Precision / Recall / F1-score / ROC-AUC / mAP / BLEU / ROUGE / BERTScore / RMSE / MAE / RAGAS metrics...

Tùy từng bài toán, nhóm lựa chọn metric phù hợp.

#### 9\. Project Plan – Kế hoạch thực hiện Khóa luận

Nhóm cần trình bày kế hoạch thực hiện toàn bộ KLTN.

Cần xác định:

* Các giai đoạn thực hiện  
* Deliverables của từng giai đoạn  
* Thời gian bắt đầu/kết thúc  
* Người phụ trách  
* Dependency giữa các công việc

Nhóm có thể lựa chọn mô hình quản lý dự án phù hợp, ví dụ:

* Waterfall  
* Agile  
* Scrum  
* Iterative Development  
* Hybrid

Khuyến khích các nhóm sử dụng Gantt Chart để trình bày tiến độ.

Ví dụ:

Literature Review $\\rightarrow$ Dataset $\\rightarrow$ Baseline $\\rightarrow$ Experiment $\\rightarrow$ Proposed Model $\\rightarrow$ Evaluation $\\rightarrow$ Deployment $\\rightarrow$ Thesis $\\rightarrow$ Presentation

Một Gantt Chart rõ ràng sẽ giúp Hội đồng dễ đánh giá tính khả thi của kế hoạch.

#### 10\. Khả năng thực hiện Paper

Nếu nhóm có định hướng viết Research Paper, cần trình bày:

* Dự kiến tên paper  
* Research Question  
* Research Gap  
* Proposed Method  
* Expected Contribution  
* Dataset  
* Experimental Plan  
* Target Conference/Journal (nếu đã xác định)

Nếu có nhiều Research Question thì cần xác định rõ tối đa khoảng 3 RQ chính và mối quan hệ giữa RQ – Gap – Experiment.

Nếu nhóm không có kế hoạch thực hiện paper, chỉ cần ghi rõ:

*"The team does not plan to develop a research paper as part of this capstone project."*

Việc không thực hiện paper không phải là vấn đề, nhưng nhóm cần xác định rõ phạm vi và mục tiêu của Khóa luận.

#### 11\. Risk, Challenges & Mitigation Plan

Nhóm cần chủ động nhận diện các khó khăn có thể xảy ra.

Ví dụ:

| Risk/Challenge | Impact | Mitigation |
| :---- | :---- | :---- |
| Dataset không đủ | High | Bổ sung dataset/augmentation |
| Model training quá lâu | Medium | Transfer Learning/Reduce model size |
| GPU hạn chế | High | Cloud GPU/Model optimization |
| Data imbalance | Medium | Resampling/Class weighting |
| Model không đạt baseline | High | Hyperparameter tuning/alternative model |
| Data leakage | High | Review data splitting pipeline |
| Deployment khó khăn | Medium | Docker/API optimization |

Quan trọng là:

**Không chỉ nêu khó khăn, phải đưa ra phương án khắc phục.**

#### 12\. Expected Outcome – Kết quả dự kiến

Nhóm cần trình bày rõ sau khi hoàn thành KLTN sẽ tạo ra những gì.

Ví dụ:

* Trained AI model  
* Dataset/Data Pipeline  
* Training pipeline  
* Evaluation report  
* AI application/API  
* Web/Mobile Demo  
* Dockerized application  
* Source code  
* Technical documentation  
* Research paper (nếu có)

#### 13\. Conclusion

Cuối cùng, nhóm cần tổng kết ngắn gọn:

1. **Problem:** Nhóm giải quyết bài toán gì?  
2. **Research Gap:** Khoảng trống nghiên cứu là gì?  
3. **Baseline:** Nhóm dựa trên những nghiên cứu nào?  
4. **Proposed Method:** Nhóm dự kiến giải quyết như thế nào?  
5. **Dataset:** Dữ liệu được xây dựng/xử lý ra sao?  
6. **Evaluation:** Đánh giá bằng phương pháp nào?  
7. **Expected Outcome:** Kết quả cuối cùng là gì?  
8. **Risk:** Khó khăn lớn nhất và phương án xử lý?

---

### III. Thứ tự Slide gợi ý

Để bài trình bày có logic và mang tính học thuật, thầy đề nghị các nhóm không trình bày theo thứ tự tùy ý, mà nên đi theo flow sau:

1. Title & Team  
2. Problem Statement  
3. Research Questions  
4. Research Gap  
5. Related Work & SOTA  
6. Baseline Models  
7. Proposed Method  
8. Dataset & Data Processing  
9. Evaluation Strategy  
10. Project Plan & Gantt Chart  
11. Paper Plan – nếu có  
12. Risks & Mitigation  
13. Expected Outcomes  
14. Conclusion

**Một lưu ý quan trọng**

Các bạn nên xây dựng slide theo **logic nghiên cứu**, không phải chỉ liệt kê những việc nhóm đã làm.

Hội đồng cần nhìn thấy được một chuỗi logic:

**Problem $\\rightarrow$ Research Question $\\rightarrow$ Research Gap $\\rightarrow$ SOTA/Related Work $\\rightarrow$ Baseline $\\rightarrow$ Proposed Method $\\rightarrow$ Dataset $\\rightarrow$ Experiment $\\rightarrow$ Evaluation $\\rightarrow$ Expected Contribution**

Nếu nhóm không chứng minh được mối liên hệ giữa các phần trên, đề tài sẽ rất khó thể hiện được tính nghiên cứu và tính khả thi.

&nbsp;