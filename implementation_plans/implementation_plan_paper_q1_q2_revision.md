# Implementation Plan: Q1/Q2 Peer-Review Revision & 21-Sequence Scientific Benchmark

> **Scope**: Nâng cấp bản thảo bài báo Springer Nature (`/KLTN-ADAS/Research_paper/sn-article.tex`, `standalone_article.tex`, `sn-bibliography.bib`) và Master Integrated Pipeline Notebook (`/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`) để khắc phục 100% lỗi bóc tách từ 2 báo cáo phản biện độc lập.  
> **Quy chuẩn tuân thủ**: `/KLTN-ADAS/AGENTS.md`, `.agents/rules/00_MASTER_PIPELINE_CONTRACTS.md`, `.agents/rules/04_ACADEMIC_REPORTING.md`.

---

## 1. Mục Tiêu Theo 4 Giai Đoạn

1. **Giai đoạn 1 (Sửa lỗi toán học, mâu thuẫn số liệu, BibTeX & hình ảnh)**:
   - Sửa công thức Optical Looming (`TTC = 2A / (dA/dt)`) đồng bộ giữa bản thảo và mã nguồn (`adas_app/core/perception_pipeline.py`, `THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`).
   - Xóa ký tự Markdown `**...**` sót trong LaTeX; bọc `\resizebox` chống tràn lề Bảng 6 & Bảng 7; thống nhất số lượng `11` gates; chú thích cơ chế CPU-GPU overlap ByteTrack.
   - Tái tạo Hình 3 (bỏ cắt trục y, hết chồng nhãn), Hình 8 (trích xuất khung hình thật `27.6 ms / 27.1 ms` từ `Pipeline_test_v5.5`), và Hình 10 (3 ảnh edge-case thực tế rõ nét).
   - Xác thực BibTeX: khôi phục tác giả `[12]` (Dist-YOLO), sửa `[24]` (DECADE) sang công bố IROS 2024 xác thực (`arXiv:2410.19336`), bổ sung 4 tài liệu SOTA (`ZoeDepth`, `OC-SORT`, `StrongSORT`, `Depth Pro`).
   - Hạ tuyên bố *"ISO compliant"* xuống *"ISO-inspired thresholds"*.
2. **Giai đoạn 2 (5 Thực nghiệm cốt lõi chuẩn Q2 trên Kaggle Tesla T4)**:
   - Sao lưu bản Notebook v5.5 (5 chuỗi) sang `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES_BACKUP_v55_5SEQ.md`.
   - Mở rộng Cell 1 & Cell 5 chạy `ACTIVE_SEQUENCES = "ALL_21"` với cơ chế bảo vệ RAM và phân tách miền **Virtual-KITTI Overlap** vs **Strict Held-Out OOD**.
   - Bổ sung **Cell 9** thực thi 5 thực nghiệm thực đo 100%: `Exp 2A` (Class-Filtered 2-Class KITTI MOT), `Exp 2B` (Sequence-Disjoint 5-Fold CV OLS Depth), `Exp 2C` (VO vs. KITTI OXTS), `Exp 2D` (3D GT FCW Precision/Recall/F1), `Exp 2E` (On-GPU Ablation Study `CASE_1..4` + 4 Module Dropouts), kèm niêm phong `SHA256SUMS.txt`.
3. **Giai đoạn 3 (Chuyển hóa văn phong hàn lâm & xóa sạch dấu vết phần mềm)**:
   - Viết lại Abstract, Mục 1–2, Mục 4–6; xóa sạch `v5.4`, `v5.1`, `run_id`, `CASE_1..4`, `pytest`, `adas_app`; bổ sung đầy đủ mục tác giả, Data/Code Availability, Funding, Conflict of Interest, AI Disclosure.
4. **Giai đoạn 4 (Đòn bẩy nâng hạng Q1 — tùy chọn sau Q2)**:
   - Đối chứng cùng phần cứng với mạng Multi-Task (`YOLOPv2` / `HybridNets`), đánh giá đa miền giao thông hỗn hợp Việt Nam / `nuScenes`, và đo đạc thực địa trên NVIDIA Jetson Orin Nano.

---

## 2. Cổng Nghiệm Thu Tự Động (Verification Gates)
- `python Research_paper/audit_research_paper.py` (14 cổng kiểm toán tiền nộp bài `G01..G14`).
- `python tools/validate_markdown_notebook_cells.py reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` (10/10 cells PASS).
- `pytest adas_app/tests/test_perception_pipeline_m3.py -q` (chống hồi quy sau khi sửa Optical Looming).
- `python scripts/audit_adas_rules.py` (exit `0` — `PASS`).
