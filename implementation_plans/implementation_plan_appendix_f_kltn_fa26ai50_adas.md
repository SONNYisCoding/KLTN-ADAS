# Implementation Plan — Appendix F (`KLTN-FA26AI50-ADAS`) Standalone Markdown & DOCX Package

## 1. Objective
Deliver a self-contained **Appendix F** package inside `/KLTN-ADAS/Review_Appendices/` to append after `Appendix E` of the group Capstone report (`FA26AI50_GFA26AI09.docx`), documenting the Edge-GPU experimental investigation on Kaggle NVIDIA Tesla T4 and cross-platform deployment onto Windows (`DirectML` / `TensorRT`) and NVIDIA Jetson Orin Nano (`JetPack 6 aarch64`).

## 2. Hard Constraints & Scope Boundaries
- **System Identifier**: Exclusively `KLTN-FA26AI50-ADAS` (`0` occurrences of `MonoClothoid-ADAS`).
- **Source Boundary**: Strictly derived from `/KLTN-ADAS/Review_3/FA26AI50_ADAS_Thesis_Documentation.md` and `/KLTN-ADAS/Review_3/media/` (`0` metrics or baselines leaked from `/KLTN-ADAS/Research_paper/`).
- **Spotlight Section (`F.3`)**: Emphasize multi-generation YOLO training on 10-class `BDD100K` (`100` epochs, 3-seed confirmation) and cross-dataset multi-object tracking evaluation on `KITTI Tracking` (`StandaloneByteTracker`, `track_low_thresh` sweep, full 21 sequences / `8,008` frames).
- **Non-Invasive Exporter**: Create a standalone exporter `/KLTN-ADAS/Review_Appendices/export_appendix_f_docx.py` stripped of Cover Page and TOC front-matter without modifying `/KLTN-ADAS/scripts/export_fpt_thesis_docx.py` or `/KLTN-ADAS/Review_Appendices/FA26AI50_GFA26AI09.{md,docx}`.

## 3. Deliverables in `/KLTN-ADAS/Review_Appendices/`
1. `/KLTN-ADAS/Review_Appendices/media/` — 23 core figures copied from `/KLTN-ADAS/Review_3/media/`.
2. `/KLTN-ADAS/Review_Appendices/Appendix_F_KLTN_FA26AI50_ADAS.md` — Hierarchical `Appendix F` (`F.1`–`F.7`, `Heading 2/3/4`, `Table F.x.y.`, `Figure F.x.y.`, `Source:` notes).
3. `/KLTN-ADAS/Review_Appendices/export_appendix_f_docx.py` — Standalone OpenXML DOCX compiler without cover/TOC front-matter.
4. `/KLTN-ADAS/Review_Appendices/Appendix_F_KLTN_FA26AI50_ADAS.docx` — Compiled Word document (`5.86 MB`, 16 tables, 23 embedded figures, OMML equations).
