# Implementation Plan: Hoàn Thiện Tài Liệu Đối Chứng Học Thuật Chi Tiết Phân Hệ 1 (MD & HTML)

## 1. Mục tiêu
Hoàn thiện và đồng bộ hóa toàn diện tài liệu đối chứng học thuật của Phân hệ 1 (Object Detection & Tracking) tại cả hai định dạng:
- [reference/TAI_LIEU_DOI_CHUNG_CHI_TIET_PHAN_HE_1_OBJECT_DETECTION_TRACKING.md](file:///e:/KLTN-ADAS/reference/TAI_LIEU_DOI_CHUNG_CHI_TIET_PHAN_HE_1_OBJECT_DETECTION_TRACKING.md)
- [reference/TAI_LIEU_DOI_CHUNG_CHI_TIET_PHAN_HE_1_OBJECT_DETECTION_TRACKING.html](file:///e:/KLTN-ADAS/reference/TAI_LIEU_DOI_CHUNG_CHI_TIET_PHAN_HE_1_OBJECT_DETECTION_TRACKING.html)

Dựa trên 100% dữ liệu thực nghiệm đã kiểm chứng tại:
- `kltn-adas-trained-artifacts/` (4 checkpoints 100 epochs, logs, PR curves, Confusion matrices)
- `artifacts_triet_independent_pipeline.zip` (Pareto report, confirmation memo, ablation study, tracking trajectories, run manifest, video demo).

---

## 2. Kế hoạch Nội dung Điều chỉnh theo Yêu cầu Người dùng

1. **Mục 1.2 & 4: Cập nhật Ngân sách Độ trễ Thực tế**:
   - Thay thế số liệu lý thuyết từ paper bằng số liệu đo đạc thực tế trên GPU Tesla T4 (Detector: 9.98 ms, ByteTrack: 3.47 ms, Tổng Track Latency: 13.45 ms / 74.3 FPS).

2. **Mục 5.1: Điền Toàn bộ Số liệu Thực nghiệm 100 Epochs (BDD100K 10 Classes)**:
   - Xóa bỏ hoàn toàn các trường `*Waiting...*` và `⏳ Đang huấn luyện`.
   - Điền đầy đủ: Params, FLOPs, Size, mAP50, mAP50-95, Precision, Recall, Best Epoch, Val Loss, Forward Latency, NMS Overhead, FPS thực tế cho cả 4 mô hình (YOLOv10n, YOLOv8s, YOLO11s, YOLOv10s).

3. **Mục 5.2: Đổi tên thành `5.2. Xác Thực Đa Thế Hệ (confirmation_multi_generation)`**:
   - Khẳng định tính hội tụ ổn định qua 100 epochs của cả 4 thế hệ mô hình.
   - Luận giải sự vượt trội của YOLOv10s: Cùng mức chính xác với YOLO11s/v8s (30.22% mAP50-95) nhưng cắt giảm 35.7% tham số và triệt tiêu hoàn toàn chi phí NMS.

4. **Mục 7: Khung Đánh giá Bám vết (Tracking Benchmark)**:
   - **Giữ nguyên bảng đối chứng lý thuyết MOT17** của DeepSORT, BoT-SORT và ByteTrack.
   - **Bổ sung một dòng/bảng con đối chứng kết quả thực nghiệm tự thân của ByteTrack trên KITTI Tracking (834 frames)** đối chiếu trực tiếp `label_02` (HOTA, MOTA, IDF1, ID Switches, Tracking Latency, Track FPS).
   - Bổ sung **Mục 7.2: Thí nghiệm Bóc tách (Ablation Study - TR-10)** với 3 ngưỡng `track_low_thresh` (0.1, 0.2, 0.3).
   - Bổ sung **Mục 7.3: Phân loại Ca Lỗi Thực tế (Failure Gallery)** theo 3 kịch bản: Che khuất (Occlusion), Chói đèn ban đêm (Night glare), Vật thể nhỏ ở xa (Small distant objects).

5. **Mục 8: Đổi tên thành `8. BIÊN BẢN NGHIỆM THU THỰC TẾ (DELIVERABLES VERIFICATION)`**:
   - Thay thế *"Kế hoạch tương lai"* bằng bảng kê danh mục Deliverables thực tế đã hoàn thành và nghiệm thu.
   - Cung cấp đầy đủ **Mã băm SHA-256 niêm phong** của từng file deliverable trích xuất từ `run_manifest.json` và tệp nén `artifacts_triet_independent_pipeline.zip`.

6. **Đồng bộ hóa 100% sang tệp HTML**:
   - Cập nhật toàn bộ nội dung Markdown mới vào thẻ template trong `TAI_LIEU_DOI_CHUNG_CHI_TIET_PHAN_HE_1_OBJECT_DETECTION_TRACKING.html`.

---

## 3. Tiêu chí Nghiệm thu (DoD)
- Không còn bất kỳ trường `Waiting...` hoặc nội dung mang tính phỏng đoán nào trong tài liệu.
- 100% số liệu thực nghiệm khớp chuẩn với các file CSV và nhật ký trong artifact.
- Bảng biểu và công thức KaTeX hiển thị hoàn hảo trên cả Markdown Preview và trình duyệt HTML.
- Tuân thủ quy tắc Rule 5 (AGENTS.md): Văn phong học thuật, trung lập, không xưng tên riêng, đường dẫn tương đối.
