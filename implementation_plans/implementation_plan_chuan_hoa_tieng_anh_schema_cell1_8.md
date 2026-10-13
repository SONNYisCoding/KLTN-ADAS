# Implementation Plan: Chuẩn Hóa Toàn Diện Tên Trường & Dữ Liệu Sang Tiếng Anh ASCII (Cell 1 - Cell 8)

## 1. Mục tiêu
Chuyển đổi toàn bộ tên cột (Column Headers), khóa từ điển JSON (JSON Keys), nhãn phân loại (Categorical values) và nhãn biểu đồ Matplotlib trong tất cả 8 cells của Master Notebook [reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md](file:///e:/KLTN-ADAS/reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md) sang **tiếng Anh ASCII chuẩn mực học thuật quốc tế**.

## 2. Các điểm cần chuẩn hóa theo từng Cell
1. **Cell 3 (TR-07)**:
   - `Kiến trúc / Paradigm` ➔ `Architecture / Paradigm` trong `record_entry` và `tracking_summary.json`.
2. **Cell 4 (TR-08)**:
   - `Phân loại Chiến lược` ➔ `Strategic Role` trong `pareto_screening_report.csv`.
   - Các giá trị phân loại:
     + `Edge Nano Baseline (NMS-free, High-speed)`
     + `Industrial Predecessor (C2f, NMS)`
     + `Contemporary SOTA (C3k2, NMS)`
     + `Core Proposed Baseline (Balanced, NMS-free)`
   - Nhãn biểu đồ Matplotlib:
     + Tiêu đề: `Pareto Frontier: Accuracy vs Latency Trade-off (4 Evaluated Models)`
     + Trục X: `Detector Latency (ms) - Lower is better`
     + Trục Y: `mAP 50-95 (%) - Higher is better`
     + Chú giải: `Model, Parameters & Paradigm`
3. **Cell 5 (TR-09)**:
   - `confirmation_multi_generation_report.csv`:
     + `Mô hình` ➔ `Model`
     + `Cơ chế` ➔ `Head Mechanism`
     + `Tổng Epochs` ➔ `Total Epochs`
     + `Trạng thái` ➔ `Status`: `"Fully Converged (100 Epochs)"`
   - Báo cáo Markdown `confirmation_multi_generation_report.md` dùng bảng và tiêu đề tiếng Anh học thuật.
4. **Cell 6 (TR-10)**:
   - `ablation_study.csv`:
     + `Mô hình` ➔ `Model`
     + `Ngưỡng Low Track` ➔ `Track Low Thresh`
     + `Tổng Tracks` ➔ `Total Tracks`
     + `Tổng Detections` ➔ `Total Detections`
     + `Ground Truth label_02`: `"Yes"` / `"N/A"` (thay cho `"Có"`)
5. **Cell 8 (TR-12)**:
   - `run_manifest.json`:
     + `metadata.track`: `"Subsystem 1: Real-time Object Detection and Tracking"` (thay cho chuỗi tiếng Việt có dấu).

## 3. Tiêu chuẩn Nghiệm thu (DoD)
- Không còn bất kỳ tên trường CSV hoặc JSON key nào chứa ký tự tiếng Việt có dấu.
- Khi mở file CSV bằng Excel hoặc script Python trên Windows, không còn xuất hiện lỗi charmap / Mojibake.
- Đồ thị Matplotlib `pareto_tradeoff.png` không bị vỡ font (ô vuông tofu).
