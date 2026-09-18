# WORKSPACE AGENT RULES (KLTN-ADAS)

## 1. PERSISTENCE OF INDIVIDUAL PLANS & WALKTHROUGHS
- Mỗi nhiệm vụ phải lưu một file `implementation_plan_<ten_nhiem_vu>.md` riêng trong `j:\Capstone\KLTN-ADAS\implementation_plans\`.
- Mỗi nhiệm vụ phải lưu một file `walkthrough_<ten_nhiem_vu>.md` riêng tương ứng trong `j:\Capstone\KLTN-ADAS\implementation_plans\`.
- Không ghi đè chung một file duy nhất để duy trì lịch sử từng công việc.

## 2. STRICT BASELINE FOCUS
- Tuyệt đối tuân thủ hướng phát triển Baseline gốc trong `Phân chia/` (`Triết`, `Quân`, `Khang`).
- Không thêm các thư viện hay mô hình cải tiến Multitask SOTA trừ khi có chỉ đạo trực tiếp từ người dùng.

## 3. STRICT FACTUAL VERIFICATION & NO GUESSING
- Tuyệt đối KHÔNG trả lời phỏng đoán, suy diễn chủ quan, hoặc phóng đại sai sự thật.
- Khi người dùng yêu cầu rà soát/kiểm tra thư mục hoặc tệp tin, Agent BẮT BỘC phải trực tiếp kiểm tra tỉ mỉ thực tế, đọc kỹ nội dung để hiểu chính xác bản chất trước khi đưa ra nhận định.
- Mọi câu trả lời và giải pháp đưa ra phải dựa trên bằng chứng kỹ thuật thực tế 100%, không suy đoán cảm tính.
