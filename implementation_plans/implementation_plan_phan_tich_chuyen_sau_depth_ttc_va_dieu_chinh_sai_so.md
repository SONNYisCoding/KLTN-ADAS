# Kế Hoạch Triển Khai: Tài Liệu Phân Tích Chuyên Sâu Phương Pháp Đối Chuẩn Depth & TTC và Giải Pháp Điều Chỉnh Sai Số

---

## 1. Mục Tiêu & Bối Cảnh
- **Bối cảnh**:
  - Người dùng đánh giá rất cao phân tích chi tiết về phương pháp kiểm tra đối chuẩn Depth & TTC so với Ground Truth KITTI cùng các giải pháp điều chỉnh sai lệch thực tế.
  - Người dùng yêu cầu biên soạn một tài liệu kỹ thuật chuyên biệt mới, lưu lại toàn bộ nội dung phân tích trên một cách chi tiết và bổ sung thêm các phân tích kỹ thuật chuyên sâu mới phát hiện để làm tài liệu nền tảng cho đồ án tốt nghiệp.
- **Mục tiêu**:
  1. Soạn thảo tài liệu chuẩn mực: `reference/PHAN_TICH_PHUONG_PHAP_DOI_CHUAN_DEPTH_TTC_VA_GIAI_PHAP_DIEU_CHINH_SAI_SO.md`.
  2. Tích hợp đầy đủ các nội dung cốt lõi:
     - Nguồn dữ liệu LiDAR 64-tia và `label_02 loc_z` của KITTI.
     - Quy trình ghép cặp hình học IoU và các công thức sai số MAE_Z, RMSE_Z, AbsRel, delta < 1.25.
     - Quy trình đối chuẩn động học vận tốc v_closing và thời gian va chạm TTC_GT.
     - Xác thực cảnh báo va chạm sớm FCW theo chuẩn quốc tế ISO 15623.
     - 3 sai lệch kỹ thuật thực tế và giải pháp điều chỉnh đang dùng trong code (Box Bleeding, Camera Focal Scale Drift, Velocity Differentiation Explosion).
  3. Bổ sung 3 phát hiện kỹ thuật chuyên sâu nâng tầm đồ án:
     - **Phát hiện 1**: Bù trừ góc chúc/ngửa đầu xe (Pitch Angle Dynamic Compensation) thông qua điểm triệt tiêu (Vanishing Point) từ phân hệ làn đường.
     - **Phát hiện 2**: Đường cong suy giảm độ phân giải theo cự ly (Near-field vs Far-field Degradation Curve) và chiến lược phân vùng an toàn 3 tầng (Multi-zone Safety Allocation).
     - **Phát hiện 3**: Cơ chế kiểm chứng chéo độc lập bằng hiệu ứng nở hình quang học (Looming Effect / Optical Expansion Cross-Validation) giúp triệt tiêu 100% báo động giả.
  4. Tuân thủ tuyệt đối Rule 5.1 (không ghi tên riêng) và Rule 5.3 (dùng ký tự Unicode toán học trực quan, không dùng thẻ math KaTeX có tiếng Việt hay đơn vị vật lý).

---

## 2. Các Bước Thực Hiện
1. Tạo tệp kế hoạch `implementation_plans/implementation_plan_phan_tich_chuyen_sau_depth_ttc_va_dieu_chinh_sai_so.md`.
2. Soạn thảo toàn diện tài liệu tại `reference/PHAN_TICH_PHUONG_PHAP_DOI_CHUAN_DEPTH_TTC_VA_GIAI_PHAP_DIEU_CHINH_SAI_SO.md`.
3. Kiểm tra tính toàn vẹn cú pháp và nội dung học thuật.
4. Lập báo cáo nghiệm thu `implementation_plans/walkthrough_phan_tich_chuyen_sau_depth_ttc_va_dieu_chinh_sai_so.md`.
