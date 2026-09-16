# RULE: PERSISTENCE OF INDIVIDUAL IMPLEMENTATION PLANS AND WALKTHROUGHS

Mọi AI Agent làm việc trong workspace này phải tuân thủ nghiêm ngặt quy tắc quản lý kế hoạch và báo cáo sau:

1. **Lưu trữ Implementation Plan thành từng file riêng biệt**:
   - Mỗi khi tạo một kế hoạch công việc mới, Agent phải lưu kế hoạch đó thành một file riêng biệt có tên chứa chủ đề công việc trong thư mục `implementation_plans/` (ví dụ: `implementation_plans/implementation_plan_<ten_cong_viec>.md`).
   - Không được ghi đè duy nhất một file `implementation_plan.md` chung, để bảo toàn lịch sử kế hoạch cho từng nhiệm vụ.

2. **Lưu trữ Walkthrough tương ứng thành từng file riêng biệt**:
   - Khi hoàn thành một công việc, Agent phải lưu file báo cáo kết quả tương ứng thành một file riêng biệt có tên khớp với tên kế hoạch trong thư mục `implementation_plans/` (ví dụ: `implementation_plans/walkthrough_<ten_cong_viec>.md`).

3. **Bảo toàn lịch sử dự án**:
   - Các cặp file plan và walkthrough riêng biệt này giúp ghi nhận rõ ràng tiến trình thực hiện của từng mốc công việc trong đồ án KLTN-ADAS.
