# Walkthrough: Paper Q1/Q2 Phase 1 Completion & Phase 2 Benchmark Setup

> **Kế hoạch tương ứng**: `/KLTN-ADAS/implementation_plans/implementation_plan_paper_q1_q2_revision.md`  
> **Trạng thái**: Hoàn tất **100% Giai đoạn 1 (`[P01]`–`[P06]`)**, hoàn tất xây dựng bộ kiểm toán `audit_research_paper.py`, và hoàn tất nâng cấp Notebook cho **Giai đoạn 2 (21 chuỗi KITTI + Cell 9 Q2 Benchmark & Ablation Suite)** sẵn sàng chạy trên Kaggle Tesla T4.

---

## 1. Các Hạng Mục Đã Thực Thi & Kiểm Chứng

1. **Tài liệu lộ trình & Bộ kiểm toán tiền nộp bài**:
   - Tạo `/KLTN-ADAS/Research_paper/KE_HOACH_CAI_TIEN_PAPER_Q1_Q2.md` tổng hợp đồng thuận 2 bản phản biện và checklist 18 mục (`[P01]`–`[P18]`).
   - Tạo `/KLTN-ADAS/Research_paper/audit_research_paper.py` (14 cổng `G01–G14`, hỗ trợ `--tex`, `--bib`, `--verify-doi`, `--strict`, `--json-out`) và cập nhật hướng dẫn sử dụng vào `/KLTN-ADAS/Research_paper/README_OVERLEAF.md`.
2. **Hoàn tất Giai đoạn 1 (`[P01]`–`[P06]`)**:
   - Đồng bộ công thức Optical Looming `TTC = 2A / (dA/dt)` trong `sn-article.tex`, `standalone_article.tex`, `adas_app/core/perception_pipeline.py` và `THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`.
   - Xóa Markdown `**...**`, bọc `\resizebox` cho Bảng 6 & Bảng 7, chú thích CPU-GPU overlap (`27.24 ms < 27.63 ms`), thống nhất `11` gates, hạ phát biểu sang `ISO-inspired thresholds`.
   - Xác thực BibTeX: khôi phục tác giả `[12]` (Dist-YOLO), sửa `[24]` (DECADE — Shahzad et al., IROS 2024 `arXiv:2410.19336`), bổ sung `bib25–bib28` (`ZoeDepth`, `OC-SORT`, `StrongSORT`, `Depth Pro`).
   - Tái tạo và kiểm chứng trực quan Hình 3 (`0..95` không cắt trục y), Hình 8 (2 khung hình thật `27.6 ms / 27.1 ms` từ `Pipeline_test_v5.5`), và Hình 10 (3 ảnh edge-case thực tế rõ nét).
3. **Chuẩn bị hoàn chỉnh Giai đoạn 2 trong Master Pipeline Notebook**:
   - Sao lưu bản v5.5 sang `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES_BACKUP_v55_5SEQ.md`.
   - Nâng cấp Cell 1 & Cell 5 hỗ trợ `ACTIVE_SEQUENCES = "ALL_21"`, tách miền `VKITTI_OVERLAP_SEQS` vs `Strict_OOD`, đọc theo luồng SSD khi > 3,000 frames, và cờ `RENDER_HUD_DEMO_VIDEO`.
   - Thêm mới **Cell 9 (Cell 10)** thực thi trọn bộ 5 thí nghiệm Q2 (`Exp 2A..2E`), xuất `q2_scientific_benchmark_report.json`, tự động bổ sung mã băm vào `SHA256SUMS.txt` và đóng gói `artifacts_q2_benchmark_{ACTIVE_CASE}.zip`.

---

## 2. Kết Quả Kiểm Chứng (Definition of Done)
- `python Research_paper/audit_research_paper.py`: Toàn bộ cổng Giai đoạn 1 (`G01`, `G02`, `G03`, `G04`, `G08`, `G13`) đạt **0 lỗi**; chỉ còn các mục thuộc Giai đoạn 2 (`G09_MOT_SANITY`, `42 (35f)`) và Giai đoạn 3 (`G05_SOFTWARE_JARGON`).
- `python tools/validate_markdown_notebook_cells.py reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`: **10/10 PASS**.
- `pytest adas_app/tests/test_perception_pipeline_m3.py -q`: **PASS** (chống hồi quy sau khi sửa Optical Looming).
- `python scripts/audit_adas_rules.py`: **PASS** (mã thoát `0`).
