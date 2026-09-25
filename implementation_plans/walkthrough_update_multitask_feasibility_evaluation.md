# Walkthrough: Hoàn tất Cập nhật Báo cáo Đánh giá Tính Khả thi Mạng Đa nhiệm

## 1. Mục đích thực hiện
Cập nhật tài liệu tham chiếu [DANH_GIA_KHANH_CONG_VA_TINH_KHA_THI_MULTITASK_BLUEPRINT.md](file:///e:/KLTN-ADAS/reference/DANH_GIA_KHANH_CONG_VA_TINH_KHA_THI_MULTITASK_BLUEPRINT.md) dựa trên các phát hiện thực chứng từ khảo sát SOTA và ràng buộc thực tế của dự án, nhằm định hướng nghiên cứu một cách khoa học, tỉnh táo và khả thi nhất.

---

## 2. Các thay đổi và nâng cấp quan trọng
1. **Khảo cứu SOTA thế giới**:
   - Chỉ ra rằng các mạng Multi-Task nổi tiếng (YOLOP, YOLOPv2, HybridNets) chỉ tích hợp *Detection + Drivable Area + Lane* trên tập BDD100K, hoàn toàn không có nhánh *Depth Estimation*.
2. **Làm rõ 3 Rào cản kỹ thuật cốt lõi**:
   - *Rào cản 1 (Dữ liệu bất đối xứng)*: BDD100K thiếu Metric Depth, CULane thiếu BBox, KITTI thiếu Lane.
   - *Rào cản 2 (Xung đột Gradient & Negative Transfer)*: Sự giằng co giữa các hàm Loss làm sụt giảm mAP, F1 và AbsRel so với mô hình đơn nhiệm.
   - *Rào cản 3 (Giới hạn hạ tầng GPU)*: VRAM 8GB–16GB bị lỗi CUDA OOM khi tích tụ gradient 3 heads; giới hạn Kaggle 12h/session không đủ cho 80–120h train cần thiết.
3. **Hiệu chỉnh nhận định lạc quan hóa quá mức**:
   - Thay thế các khẳng định "HOÀN TOÀN KHẢ THI KHỦNG" trong bản thảo cũ bằng phân tích thực chứng khách quan.
4. **Xây dựng Ma trận 3 Phương án hành động**:
   - *Phương án A (Train 3-task từ đầu)*: Khả thi <20%, rủi ro vỡ đề tài cao.
   - *Phương án B (Dual-Core Hybrid: YOLOPv2 + Depth Anything V2)*: Khả thi ~85-90%, khuyến nghị cao nhất cho hướng mở rộng.
   - *Phương án C (Modular Baseline + TensorRT FP16)*: Khả thi 100%, an toàn tuyệt đối cho đồ án.
5. **Cung cấp Câu trả lời mẫu bảo vệ học thuật**:
   - Cung cấp lập luận khoa học sắc sảo giúp nhóm tự tin trả lời Hội đồng khi bị chất vấn về việc không dùng Multi-Task ngay từ đầu.

---
*Biên bản được hoàn tất theo đúng quy định Rule 1 của dự án.*
