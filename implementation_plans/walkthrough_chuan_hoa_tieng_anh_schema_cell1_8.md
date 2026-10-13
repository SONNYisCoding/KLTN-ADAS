# Walkthrough: Chuẩn Hóa Toàn Diện Tên Trường & Dữ Liệu Sang Tiếng Anh ASCII (Cell 1 - Cell 8)

## 1. Mục đích
Walkthrough này tổng kết các chỉnh sửa đã hoàn tất trong [reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md](file:///e:/KLTN-ADAS/reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md), nhằm loại bỏ hoàn toàn các ký tự tiếng Việt có dấu trong tên trường, khóa JSON và nhãn biểu đồ, giải quyết triệt để lỗi sai font (mojibake) và lỗi mã hóa charmap trên Windows/Kaggle.

---

## 2. Chi tiết Các Thay Đổi Đã Thực Hiện

### Cell 3 (TR-07): Benchmark Bám vết ByteTrack
- Cập nhật khóa từ điển `record_entry`:
  ```diff
  - "Kiến trúc / Paradigm": spec["paradigm"],
  + "Architecture / Paradigm": spec["paradigm"],
  ```
- Đồng bộ hóa định dạng cho tệp `tracking_summary.json` và tệp nhật ký `raw_tracking_evaluation.log`.

### Cell 4 (TR-08): Pareto Screening & Biểu đồ Trade-off
- Cập nhật hàm phân loại chiến lược `classify_role(name)`:
  ```python
  def classify_role(name):
      n = name.lower()
      if "v10n" in n: return "Edge Nano Baseline (NMS-free, High-speed)"
      if "v8s" in n:  return "Industrial Predecessor (C2f, NMS)"
      if "11s" in n:  return "Contemporary SOTA (C3k2, NMS)"
      if "v10s" in n: return "Core Proposed Baseline (Balanced, NMS-free)"
      return "Standard"
  ```
- Cột bổ sung trong `pareto_screening_report.csv`:
  ```diff
  - rec_copy["Phân loại Chiến lược"] = classify_role(rec_copy["Model"])
  + rec_copy["Strategic Role"] = classify_role(rec_copy["Model"])
  ```
- Chuẩn hóa nhãn đồ thị Matplotlib (`pareto_tradeoff.png`):
  + Tiêu đề: `"Pareto Frontier: Accuracy vs Latency Trade-off (4 Evaluated Models)"`
  + Trục hoành: `"Detector Latency (ms) - Lower is better"`
  + Trục tung: `"mAP 50-95 (%) - Higher is better"`
  + Chú giải: `"Model, Parameters & Paradigm"`

### Cell 5 (TR-09): Xác thực Đa Thế Hệ 100 Epochs
- Cập nhật các cột trong `confirmation_multi_generation_report.csv`:
  + `Model`, `Run Key`, `Head Mechanism`, `Seed`, `Total Epochs`, `Best Epoch`, `mAP50 (%)`, `mAP50-95 (%)`, `Precision (%)`, `Recall (%)`, `Val Box Loss`, `Status`.
  + Giá trị trường `Status`: `"Fully Converged (100 Epochs)"`.
- Cập nhật tiêu đề và bảng trong `confirmation_multi_generation_report.md` sang tiếng Anh học thuật.

### Cell 6 (TR-10): Ablation Study Ngưỡng ByteTrack
- Cập nhật các cột trong `ablation_study.csv`:
  + `Model`, `Track Low Thresh`, `Total Tracks`, `Total Detections`, `ID Switches`, `MOTA (%)`, `IDF1 (%)`, `HOTA (%)`, `Tracking Latency (ms)`, `Tracking FPS`, `p95 Latency (ms)`, `Ground Truth label_02`.
  + Giá trị `Ground Truth label_02`: `"Yes"` / `"N/A"`.

### Cell 8 (TR-12): Chứng thực Tái lập RunManifest
- Cập nhật trường siêu dữ liệu trong `run_manifest.json`:
  ```diff
  - "track": "Phân hệ 1: Phát hiện & Bám vết Vật thể Thời gian thực (Object Detection & Tracking)",
  + "track": "Subsystem 1: Real-time Object Detection and Tracking",
  ```

---

## 3. Kết luận
Mã nguồn 8 cells của Master Notebook hiện đã hoàn toàn đồng bộ theo chuẩn tiếng Anh ASCII quốc tế. Khi xuất các file `.csv`, `.json`, `.png`, hệ thống sẽ:
1. Không còn xảy ra bất kỳ lỗi sai font (mojibake) nào khi mở bằng Microsoft Excel trên Windows.
2. Không còn gặp lỗi `charmap codec can't encode character` khi chạy script Python xử lý dữ liệu.
3. Đồ thị Matplotlib hiển thị sắc nét, chuyên nghiệp, không bị lỗi ô vuông thiếu glyph.
