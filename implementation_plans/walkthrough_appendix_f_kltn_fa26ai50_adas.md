# Walkthrough — Appendix F (`KLTN-FA26AI50-ADAS`) Standalone Markdown & DOCX Delivery

## 1. Completed Artifacts (`/KLTN-ADAS/Review_Appendices/`)
- `/KLTN-ADAS/Review_Appendices/media/` (`23` figures verified visually to contain zero prohibited system names).
- `/KLTN-ADAS/Review_Appendices/Appendix_F_KLTN_FA26AI50_ADAS.md` (`F.1`–`F.7`, `37` references to `KLTN-FA26AI50-ADAS`, spotlighting `BDD100K` 10-class multi-generation YOLO training and cross-dataset `KITTI Tracking` evaluation in `Section F.3`).
- `/KLTN-ADAS/Review_Appendices/export_appendix_f_docx.py` (dedicated copy derived from `/KLTN-ADAS/scripts/export_fpt_thesis_docx.py` with Cover Page, TOC, and `titlePg` removed, `Heading2`–`Heading4` aligned to `FA26AI50_GFA26AI09.docx`, and unused template image relationships pruned).
- `/KLTN-ADAS/Review_Appendices/Appendix_F_KLTN_FA26AI50_ADAS.docx` (`35` pages, `5,856.1 KB`, full edition with `16` formatted tables and `23` centered drawings).
- `/KLTN-ADAS/Review_Appendices/Appendix_F_KLTN_FA26AI50_ADAS_Concise.md` & `/KLTN-ADAS/Review_Appendices/Appendix_F_KLTN_FA26AI50_ADAS_Concise.docx` (`18` pages `< 20`-page target, preserving 100% of `F.1–F.4` and the `BDD100K -> KITTI` Detection & MOT spotlight while condensing `F.5–F.7` to executive summaries with only `2` flagship figures across `F.5–F.7`).
- `/KLTN-ADAS/Review_Appendices/merge_appendix_f_into_report.py`, `/KLTN-ADAS/Review_Appendices/FA26AI50_GFA26AI09_with_Appendix_F.docx` (`7.06 MB`, `123` pages), and `/KLTN-ADAS/Review_Appendices/FA26AI50_GFA26AI09_with_Appendix_F.pdf` (`4.48 MB`, `123` pages): lossless OpenXML + 2-pass Word COM integration preserving 100% of the original Cover Page, 58 tables, 23 figures, and 23 OMML equations while justifying body prose (`jc="both"`), synchronizing all 8 Appendix F tables to the native clear-header bordered style, appending clickable `TOC` (`+8`), `List of tables` (`+8`), and `List of figures` (`+10`) entries, and synchronizing all `187` page numbers (`0` residual drift on pass 2).

## 2. Verification Summary
- **Zero Forbidden Terms**: Confirmed `0` occurrences of `MonoClothoid`, `YOLOPX`, personal member names, student IDs, or hardcoded drive paths (`e:/`, `c:/`) across both `.md` and `.docx`.
- **Zero Regression on Existing Files**: Confirmed `/KLTN-ADAS/scripts/export_fpt_thesis_docx.py`, `/KLTN-ADAS/Review_Appendices/FA26AI50_GFA26AI09.md`, `/KLTN-ADAS/Review_Appendices/FA26AI50_GFA26AI09.docx`, and `/KLTN-ADAS/Review_3/` remain completely untouched.
- **Static Rule Audit**: Verified via `python scripts/audit_adas_rules.py` (`PASS`, exit code `0`).
