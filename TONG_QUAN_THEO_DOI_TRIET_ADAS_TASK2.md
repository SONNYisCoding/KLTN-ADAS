# TỔNG QUAN BẢNG THEO DÕI PIPELINE ADAS CỦA TRIẾT (TASK 2)

- **Tệp nguồn Excel**: [Theo-doi-Triet-ADAS-Task2.xlsx](file:///e:/KLTN-ADAS/Theo-doi-Triet-ADAS-Task2.xlsx)
- **Tệp trích xuất CSV**: [Theo-doi-Triet-ADAS-Task2.csv](file:///e:/KLTN-ADAS/Theo-doi-Triet-ADAS-Task2.csv) | [reference/Theo-doi-Triet-ADAS-Task2.csv](file:///e:/KLTN-ADAS/reference/Theo-doi-Triet-ADAS-Task2.csv)
- **Repository**: [https://github.com/quanntm1206/FA26AI71-vision-adas](https://github.com/quanntm1206/FA26AI71-vision-adas)
- **Khung thời gian thực hiện**: 29/09/2026 – 08/11/2026
- **Quy tắc nghiệm thu**: **Quân và Khang cùng duyệt**. Chỉ khi **cả hai cùng tích duyệt** và có **GitHub URL + Commit SHA** thì task mới được coi là ĐÃ DUYỆT.

---

## 1. THỐNG KÊ TỔNG QUAN

| Tiêu chí | Số lượng | Tỷ lệ | Ghi chú |
| :--- | :---: | :---: | :--- |
| **Tổng số Task** | **37** | 100% | TR-P0-01 đến TR-A1-03 |
| **Priority P0 (Bắt buộc tối cao)** | 33 | 89.2% | Cốt lõi của hệ thống và hồ sơ nghiệm thu |
| **Priority P1 (Quan trọng)** | 4 | 10.8% | Phân tích bổ sung (TR-V2-05, TR-S1-01, TR-S1-02, TR-S1-03) |
| **Trạng thái hiện tại** | 37 Chưa làm | 100% | Bắt đầu kích hoạt từ 29/09/2026 |

---

## 2. PHÂN BỔ 37 TASKS THEO 6 GIAI ĐOẠN

```
┌────────────────────────────────────────────────────────────────────────┐
│             LỘ TRÌNH 37 TASKS PIPELINE ADAS TASK 2 (TRIẾT)             │
│                       (29/09/2026 ➔ 08/11/2026)                        │
└──────────────────────────────────┬─────────────────────────────────────┘
                                   │
 ┌─────────────────────────────────┼─────────────────────────────────┐
 │                                 │                                 │
 ▼                                 ▼                                 ▼
[A. Khóa kiến trúc]        [B. Dataset pipeline]             [C. Pipeline V1]
(TR-P0-01 .. TR-P0-04)     (TR-D1-01 .. TR-D1-07)            (TR-V1-01 .. TR-V1-07)
4 tasks (29/09 - 02/10)    7 tasks (03/10 - 10/10)           7 tasks (12/10 - 21/10)
                                   │
 ┌─────────────────────────────────┼─────────────────────────────────┐
 │                                 │                                 │
 ▼                                 ▼                                 ▼
[D. Failure & V2]          [E. Feasibility & Repro]          [F. Slide & Demo]
(TR-F1-01 .. TR-V2-05)     (TR-E1-01 .. TR-R1-03)            (TR-S1-01 .. TR-A1-03)
7 tasks (23/10 - 31/10)    5 tasks (31/10 - 03/11)           7 tasks (04/11 - 08/11)
```

### Chi tiết từng giai đoạn:

### Giai đoạn A: Khóa kiến trúc (4 tasks: TR-P0-01 -> TR-P0-04)
- **TR-P0-01** (P0, 29/09): Lập requirement matrix và khóa phạm vi công việc của Triết.
- **TR-P0-02** (P0, 30/09): Đề xuất 2-3 tổ hợp model cho pipeline ADAS đầy đủ.
- **TR-P0-03** (P0, 01/10): Khóa model combination và kiến trúc được Quân, Khang duyệt.
- **TR-P0-04** (P0, 02/10): Định nghĩa architecture, contracts, coordinates, timestamps và failure policy.

### Giai đoạn B: Dataset pipeline (7 tasks: TR-D1-01 -> TR-D1-07)
- **TR-D1-01** (P0, 03/10): Thống kê toàn bộ dataset online/offline dùng cho pipeline.
- **TR-D1-02** (P0, 05/10): Xây dựng và báo cáo quy trình làm sạch dữ liệu.
- **TR-D1-03** (P0, 07/10): Khóa labeling protocol, class map và label quality checks.
- **TR-D1-04** (P0, 08/10): Freeze train/validation/test manifests và kiểm leakage.
- **TR-D1-05** (P0, 09/10): Phân tích class distribution và mức mất cân bằng bằng số liệu.
- **TR-D1-06** (P0, 10/10): Đề xuất và đánh giá cách xử lý mất cân bằng.
- **TR-D1-07** (P0, 10/10): Đóng gói dataset card và dataset evidence manifest.

### Giai đoạn C: Pipeline V1 (7 tasks: TR-V1-01 -> TR-V1-07)
- **TR-V1-01** (P0, 12/10): Khóa environment, repository scaffold, configs và deterministic run command.
- **TR-V1-02** (P0, 14/10): Tích hợp object detector và tracker.
- **TR-V1-03** (P0, 16/10): Tích hợp lane detection và ego-lane visualization.
- **TR-V1-04** (P0, 18/10): Tích hợp depth hoặc geometric range cùng calibration.
- **TR-V1-05** (P0, 20/10): Tích hợp ego-lane association, TTC và warning logic.
- **TR-V1-06** (P0, 21/10): Chạy pipeline V1 end-to-end trên recorded video.
- **TR-V1-07** (P0, 21/10): Báo cáo V1 accuracy, latency/FPS, memory, model size và visual results.

### Giai đoạn D: Failure analysis và V2 (7 tasks: TR-F1-01 -> TR-V2-05)
- **TR-F1-01** (P0, 23/10): Tạo failure gallery của V1 theo từng module.
- **TR-F1-02** (P0, 24/10): Phân tích nguyên nhân gốc của failure cases V1.
- **TR-V2-01** (P0, 25/10): Đề xuất V2 ánh xạ từng thay đổi tới failure evidence.
- **TR-V2-02** (P0, 27/10): Cài đặt V2 với config/test/output tách biệt V1.
- **TR-V2-03** (P0, 29/10): Chạy controlled ablation V1-V2.
- **TR-V2-04** (P0, 30/10): Chọn Final configuration bằng validation evidence.
- **TR-V2-05** (P1, 31/10): Tổng hợp positive/negative results và final failure taxonomy.

### Giai đoạn E: Feasibility và reproducibility (5 tasks: TR-E1-01 -> TR-R1-03)
- **TR-E1-01** (P0, 31/10): Benchmark Final accuracy, p50/p95 latency, FPS, model size, memory và stability.
- **TR-E1-02** (P0, 01/11): Kết luận product feasibility và kế hoạch chuyển giao Task 3.
- **TR-R1-01** (P0, 02/11): Hoàn thiện README, environment, configs, model card và runbook.
- **TR-R1-02** (P0, 02/11): Chạy clean-run và lập reproducibility report.
- **TR-R1-03** (P0, 03/11): Phát hành GitHub Release và complete release manifest.

### Giai đoạn F: Slide và demo (7 tasks: TR-S1-01 -> TR-A1-03)
- **TR-S1-01** (P1, 04/11): Hoàn thiện slide dataset và editable source figures.
- **TR-S1-02** (P1, 04/11): Hoàn thiện slide V1 architecture, results và failure cases.
- **TR-S1-03** (P1, 05/11): Hoàn thiện slide V2, ablation, Final và feasibility.
- **TR-S1-04** (P0, 05/11): Lập bản đồ slide tới toàn bộ artifact GitHub.
- **TR-A1-01** (P0, 06/11): Chạy recorded-video dry run và đóng issue list.
- **TR-A1-02** (P0, 07/11): Chạy live-camera smoke và recovery test.
- **TR-A1-03** (P0, 08/11): Freeze final demo, commit, Release, slides và acceptance manifest.

---

## 3. CÁC CỘT DỮ LIỆU CHÍNH TRONG TỆP CSV

Mỗi hàng trong tệp [Theo-doi-Triet-ADAS-Task2.csv](file:///e:/KLTN-ADAS/Theo-doi-Triet-ADAS-Task2.csv) chứa đầy đủ 21 trường dữ liệu:
1. `Task ID`
2. `Giai đoạn`
3. `Priority` (P0 / P1)
4. `Nội dung công việc`
5. `Cách thực hiện`
6. `Yêu cầu đầu ra`
7. `Definition of Done` (Tiêu chuẩn hoàn thành)
8. `Paper/Dataset evidence`
9. `Dependency` (Task phụ thuộc)
10. `Deadline`
11. `Trạng thái`
12. `Blocker`
13. `Evidence Github URL`
14. `Commit SHA`
15. `Release/Artifact URL`
16. `Quân duyệt`
17. `Giải thích/Yêu cầu sửa - Quân`
18. `Khang duyệt`
19. `Giải thích/Yêu cầu sửa - Khang`
20. `Kết quả duyệt`
21. `Ngày cập nhật cuối`
