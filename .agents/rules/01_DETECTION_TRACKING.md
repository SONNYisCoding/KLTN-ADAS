# RULE 01: OBJECT DETECTION & MULTI-OBJECT TRACKING

> **Phân hệ**: Phân hệ 1 — Phát hiện Vật thể & Bám vết Đa đối tượng Thời gian thực.  
> **Kiến trúc cốt lõi**: YOLOv10s (Anchor-free, NMS-free) + ByteTrack (Two-stage Association).  
> **Bộ dữ liệu chuẩn**: BDD100K 10-Class (Detection) & KITTI Tracking 834 frames (Tracking & Replay).

---

## 1. Bộ Dữ Liệu BDD100K 10 Lớp Chuẩn (BDD100K 10-Class Taxonomy)

- **Cấm Bỏ Sót Lớp**:
  + Bắt buộc dùng trọn vẹn 10 lớp: `[pedestrian, rider, car, truck, bus, train, motorcycle, bicycle, traffic light, traffic sign]`.
  + Tuyệt đối không dùng bộ nhãn cũ bị drop 755.927 nhãn dẫn đến 0 instance của người đi bộ và xe hai bánh.
  + Dữ liệu chính thức nằm trong dataset `kltn-adas-merged-data` (`canonical/BDD100K/images/100k/` và `canonical/BDD100K/labels/100k/`).

---

## 2. Quy Chuẩn Đánh Giá Bám Vết Trên KITTI Tracking (Full Sequence Integrity)

- **Cấm Cắt Xén Khung Hình Heuristic**:
  + Tuyệt đối CẤM dùng `[:100]`, `[:150]`, `[:50]`.
  + Đánh giá bám vết BẮT BỘC chạy trọn vẹn 100% trên cả 3 chuỗi KITTI (Tổng cộng 834 frames):
    * Sequence `0000`: 154 frames
    * Sequence `0001`: 447 frames
    * Sequence `0002`: 233 frames
- **Các Chỉ Số Đánh Giá Bắt Buộc**:
  + HOTA, DetA, AssA, MOTA, IDF1, ID Switches (IDSW), False Positives (FP), False Negatives (FN).
  + Xuất file quỹ đạo chuẩn: `trajectories_0000.jsonl`, `trajectories_0001.jsonl`, `trajectories_0002.jsonl`.
  + Tệp tóm tắt: `tracking_summary.json` và nhật ký gốc `raw_tracking_evaluation.log`.

---

## 3. Quy Chuẩn Nghiên Cứu Triệt Tiêu (Ablation Study) Cho ByteTrack

- **Trọng Tâm Bài Toán Bám Vết**:
  + Bài toán Ablation bắt buộc là đánh giá ngưỡng bám vết cấp hai `track_low_thresh` (ví dụ: 0.1 vs 0.2 vs 0.3) để khảo sát sự đánh đổi giữa `ID Switches` và `False Positive Tracks`.
  + Tuyệt đối CẤM đánh tráo bài toán sang detector confidence threshold.
- **Thư Viện Trường Hợp Thất Bại (Failure Gallery)**:
  + Phải phân loại rõ ràng 3 nhóm kịch bản thực tế:
    1. Vật thể bị che khuất một phần hoặc hoàn toàn (Occlusion).
    2. Ban đêm chói đèn xe ngược chiều (Night Glare / High Contrast).
    3. Vật thể kích thước nhỏ ở khoảng cách xa (Small Distant Objects).

---

## 4. Bảng Đánh Đổi Pareto Toàn Diện (Pareto Trade-off Table)

- Bảng Pareto bắt buộc bóc tách đầy đủ các cột: Model Name, Input Size, HOTA, MOTA, IDF1, ID Switches, Precision, Recall, mAP50, mAP50-95, Latency GPU (ms), FPS, Peak VRAM (MB), Model Parameters (M), FLOPs (G).
- Mọi số đo Latency và VRAM phải đo đạc thực tế trên phần cứng, tuyệt đối không gán cứng.
