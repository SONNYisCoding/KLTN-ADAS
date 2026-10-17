# KẾ HOẠCH TRIỂN KHAI: TỐI ƯU HÓA VÀ NÂNG CẤP MASTER NOTEBOOK PHÂN HỆ 3 (MONOCULAR DEPTH & TTC)

> **Mã kế hoạch**: `KH-BENCHMARK-NOTEBOOK-UPGRADE`  
> **Tài liệu mục tiêu nâng cấp**: [reference_khang/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_KHANG.md](file:///e:/KLTN-ADAS/reference_khang/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_KHANG.md)  
> **Tài liệu sao lưu an toàn**: [reference_khang/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_KHANG_BACKUP_PROVEN_RUN.md](file:///e:/KLTN-ADAS/reference_khang/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_KHANG_BACKUP_PROVEN_RUN.md)  
> **Tài liệu đối chuẩn cơ sở**: [reference/PHAN_TICH_PHUONG_PHAP_DOI_CHUAN_DEPTH_TTC_VA_GIAI_PHAP_DIEU_CHINH_SAI_SO.md](file:///e:/KLTN-ADAS/reference/PHAN_TICH_PHUONG_PHAP_DOI_CHUAN_DEPTH_TTC_VA_GIAI_PHAP_DIEU_CHINH_SAI_SO.md)  
> **Quy chuẩn tuân thủ**: Rule 1 (Individual Plans & Walkthroughs), Rule 4.11 (Decoupled 2-Phase Replay Architecture), Rule 5.1 (Academic Tone & Anonymization), Rule 5.3 (Clean Unicode Mathematical Notation).

---

## 1. MỤC TIÊU & NHIỆM VỤ CỐT LÕI

Nâng cấp toàn diện Master Notebook của Phân hệ 3 từ `Cell 1` đến `Cell 8` dựa trên kết quả phân tích chuyên sâu tại tài liệu đối chuẩn:
1. **Bảo tồn tính toàn vẹn của phiên chạy thành công (Proven Run Backup)**:
   - Đã tạo bản sao lưu niêm phong [THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_KHANG_BACKUP_PROVEN_RUN.md](file:///e:/KLTN-ADAS/reference_khang/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_KHANG_BACKUP_PROVEN_RUN.md) trước khi tiến hành chỉnh sửa.
2. **Chuẩn hóa văn phong học thuật & Ẩn danh (Rule 5.1)**:
   - Thay thế toàn bộ tên riêng cá nhân thành danh xưng chuẩn: `Phân hệ 3: Ước lượng Chiều sâu Đơn mục & Tính toán Thời gian Va chạm (Monocular Depth & TTC Engine)`.
3. **Tích hợp Động cơ Đối chuẩn Định lượng Trực tiếp với LiDAR Ground Truth (KITTI Quantitative Benchmarking Engine)**:
   - Nạp nhãn 3D `canonical/KITTI/Tracking/training/label_02/{seq}.txt`, trích xuất cự ly vật lý chuẩn $loc_z$ của từng phương tiện.
   - So sánh trực tiếp giữa $Z_{\text{pred}}$ và $Z_{\text{GT}} = loc_z$: $MAE_Z$, $RMSE_Z$, $AbsRel$, $\delta < 1.25$.
   - Tính toán vận tốc tiếp cận chuẩn $v_{\text{closing\_GT}} = -(Z_{\text{GT}}(t) - Z_{\text{GT}}(t-\Delta t))/\Delta t$ và thời gian va chạm $TTC_{\text{GT}} = Z_{\text{GT}} / v_{\text{closing\_GT}}$.
   - Xuất tệp báo cáo chuẩn hóa: `kitti_depth_ttc_quantitative_benchmark.json` và `.csv`.
4. **Cài đặt 3 Giải pháp Bù trừ & Khử Nhiễu Vật lý Nâng cao**:
   - *Giải pháp 1: Bù trừ góc Pitch động qua Điểm tụ (Dynamic Pitch Compensation via Vanishing Point)*.
   - *Giải pháp 2: Phân vùng cự ly đa tầng (Multi-Zone Distance Partitioning: Near/Mid/Far)*.
   - *Giải pháp 3: Kiểm chứng chéo bằng hiệu ứng nở hình quang học (Optical Looming Effect Cross-Validation)*.
5. **Đồng bộ hóa Replay 2 Pha & Đóng gói Handoff (Rule 4.11 & Rule 4.4)**:
   - Tối ưu hóa Pha 1 (AI Perception GPU) và Pha 2 (Video Render CPU Async).
   - Đăng ký và tính mã băm SHA-256 niêm phong cho toàn bộ deliverables trong `run_manifest.json` và `SHA256SUMS.txt`.

---

## 2. LỘ TRÌNH THỰC HIỆN CHI TIẾT

```
[BƯỚC 1: Sao lưu an toàn Proven Run] (ĐÃ HOÀN THÀNH)
                │
                ▼
[BƯỚC 2: Chuẩn hóa Học thuật & Nạp Ground Truth label_02 trong Cell 3]
                │
                ▼
[BƯỚC 3: Nâng cấp Cell 5 - Động cơ Đối chuẩn Định lượng & 3 Giải pháp Bù trừ]
                │
                ▼
[BƯỚC 4: Hoàn thiện Cell 7 & Cell 8 - Tách rời 2 Pha & Đóng gói Handoff SHA-256]
                │
                ▼
[BƯỚC 5: Kiểm tra Toàn diện & Lập Báo cáo Nghiệm thu Walkthrough]
```

---

## 3. TIÊU CHÍ NGHIỆM THU (DEFINITION OF DONE)
- [x] Bản sao lưu an toàn `THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_KHANG_BACKUP_PROVEN_RUN.md` đã sẵn sàng.
- [ ] Cell 3 tự động tìm kiếm và nạp `canonical/KITTI/Tracking/training/label_02`.
- [ ] Cell 5 xuất đủ 2 file báo cáo: `kitti_depth_ttc_quantitative_benchmark.json` và `.csv`.
- [ ] Tích hợp trọn vẹn 3 giải pháp: Bù trừ Pitch, Phân vùng đa tầng, Hiệu ứng nở hình Looming.
- [ ] Cell 7 tuân thủ kiến trúc tách rời 2 pha (Rule 4.11).
- [ ] Cell 8 nén đủ deliverables mới vào `artifacts_khang_independent_pipeline.zip` và tính băm `SHA256SUMS.txt`.
- [ ] Văn bản tuân thủ Rule 5.1 (Academic tone) và Rule 5.3 (Clean Unicode math).
