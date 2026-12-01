# Implementation Plan: Springer Nature Research Paper Upgrade (v5.4)

## 1. Objective & Scope
Upgrade the Springer Nature manuscript package located at `/KLTN-ADAS/Research_paper/` (`sn-article.tex`, `standalone_article.tex`, `sn-bibliography.bib`, `generate_report_figures.py`, and `springer_nature_overleaf_package.zip`) from the earlier Task 2 draft (`30.27 ms / 33.00 FPS`) to the finalized, verified `v5.4` system (`27.24 ms / 36.71 FPS`, `P95 = 32.92 ms`, `Peak VRAM = 1736.88 MB`, `ClothoidDepthVOEngine v5.1`, `11/11 UNIFIED MASTER ALL_PASS`).

## 2. Strict Compliance with Agent Rules (`/KLTN-ADAS/AGENTS.md` & `04_ACADEMIC_REPORTING.md`)
1. **Zero Mock / Empirical Grounding**:
   - Remove all synthetic `np.random` data simulation and hardcoded metric arrays from `generate_report_figures.py`.
   - Stage authentic raw benchmark logs into `/KLTN-ADAS/Research_paper/data/` (including the 4,294 LiDAR-monocular point pairs, 834-frame `Pipeline_test_v5.4` per-frame latencies, 12-combo TTC matrix, ByteTrack `track_low_thresh` ablation, and BDD100K 100-epoch multi-generation reports) and generate all PDF/PNG figures directly from those verified files.
   - Explicitly distinguish `[Published Ref]` baselines from `[Measured T4]` empirical evaluations across all tables and captions.
2. **Anonymization & Neutral Academic Tone**:
   - Zero personal team member names or student IDs anywhere in `/KLTN-ADAS/Research_paper/` or `/KLTN-ADAS/implementation_plans/`.
   - Eliminate hyperbolic phrasing (`catastrophically`, `near-perfect`, `flawless`, `completely eliminates`); maintain an objective, measured academic register.
3. **Portable Paths**:
   - Replace hardcoded personal drive paths in `generate_report_figures.py` with relative `Path(__file__).resolve().parent` resolution.
4. **Temporal & Edge-Case Rigor**:
   - Include the 11-gate differential temporal and kinodynamic verification (`H1–H5`, `G1–G6`, `SAFETY`), sequential curve-exit unwind visual evidence (`Seq 0001` frame `0242`), and honest disclosure of residual edge cases and hardware scope boundaries.

## 3. Planned Deliverables
- `/KLTN-ADAS/Research_paper/data/`: Verified empirical CSV/JSON benchmark logs.
- `/KLTN-ADAS/Research_paper/generate_report_figures.py`: Portable, 100% data-driven vector PDF + 300 DPI PNG figure generator.
- `/KLTN-ADAS/Research_paper/figures/`: Complete set of publication figures (`.pdf` and `.png` / `.jpg`).
- `/KLTN-ADAS/Research_paper/sn-bibliography.bib`: Expanded BibTeX database covering ISO 15623, ISO 17361, SOTA perception, and runtime references.
- `/KLTN-ADAS/Research_paper/sn-article.tex` & `standalone_article.tex`: Synchronized full manuscripts updated to `v5.4`.
- `/KLTN-ADAS/Research_paper/springer_nature_overleaf_package.zip`: Self-contained Overleaf compilation archive (including `sn-jnl.cls` and `.bst` files from `1_mat1.zip`).
- Static LaTeX integrity check + `python scripts/audit_adas_rules.py` exit `0` (`PASS`).
