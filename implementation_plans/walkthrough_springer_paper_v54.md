# Walkthrough: Springer Nature Research Paper Upgrade (v5.4)

## 1. Summary of Completed Work
The research paper package at `/KLTN-ADAS/Research_paper/` has been upgraded to align 100% with the finalized `Master Pipeline v5.4` architecture (`ClothoidDepthVOEngine v5.1`, Mixed-FP16 ONNX/TensorRT Parity & Speed Gates, 11-gate kinodynamic oracle, and `adas_app v1.0.0` edge runtime) while strictly enforcing all invariants in `/KLTN-ADAS/AGENTS.md` and `/KLTN-ADAS/.agents/rules/04_ACADEMIC_REPORTING.md`.

## 2. Key Technical & Methodological Upgrades
1. **100% Empirical Data-Driven Figure Generation (`/KLTN-ADAS/Research_paper/generate_report_figures.py`)**:
   - Eliminated all synthetic `np.random` point generation and hardcoded drive paths.
   - Staged authentic raw CSV/JSON logs in `/KLTN-ADAS/Research_paper/data/` (`4,294` synchronized 64-beam LiDAR--monocular pairs, `834`-frame `Pipeline_test_v5.4` per-frame latencies, `run_manifest_v54.json`, `ablation_study.csv`, `ttc_12_matrix_benchmark.csv`, `kitti_tracking_benchmark_report.csv`, and CULane validation/reference tables).
   - Exported 8 vector `.pdf` and 300 DPI `.png` figures (`fig_arch_master_v54`, `fig_detection_pareto`, `fig_bytetrack_ablation`, `fig_culane_scenarios`, `fig_lidar_crossval`, `fig_ttc_velocity_analysis`, `fig_latency_optimization_v54`, `fig_system_comparison`) plus 2 qualitative validation figures (`fig_clothoid_curve_exit.jpg`, `fig_failure_gallery.jpg`).
2. **Full Manuscript Upgrade (`sn-article.tex` & `standalone_article.tex`)**:
   - Updated Abstract, Introduction, Proposed Methodology, Experimental Results (`Tables 1–8`, `Figures 1–10`), Failure Analysis, Scope Boundaries, and Conclusion to `v5.4` (`27.24 ms / 36.71 FPS`, `P95 = 32.92 ms`, `Peak VRAM = 1736.88 MB`, `MAE_Z = 0.671 m`, `MAE_TTC = 0.05 s`, `11/11 UNIFIED MASTER ALL_PASS = True`).
   - Added complete mathematical formulations and evaluations for `ClothoidDepthVOEngine v5.1`, `VL2` virtual curb synthesis, `Auto-FOE` online horizon calibration, pure-NumPy `StandaloneByteTracker`, and Mixed-FP16 Parity/Speed Gates.
   - Explicitly labeled `[Ref]` (published baseline) vs. `[Measured T4]` (empirical run) across all comparative tables and charts.
   - Maintained double-blind/consortium anonymization (zero personal member names or student IDs) and neutral, non-hyperbolic academic prose.
3. **Expanded BibTeX Database (`sn-bibliography.bib`) & Overleaf Archive**:
   - Expanded bibliography to `24` verified entries (`bib1`–`bib24`, including ISO 15623, ISO 17361, LaneATT, DECADE, YOLOv10, ByteTrack, UFLDv2, Depth Anything V2, UniDepth, Metric3D v2, BDD100K, KITTI).
   - Packaged `/KLTN-ADAS/Research_paper/springer_nature_overleaf_package.zip` for one-click upload and compilation on Overleaf.

## 3. Verification Gates
- Static LaTeX integrity verification (`\begin`/`\end` balance, brace balance, `\label`/`\ref` resolution, `\cite` vs. `.bib` resolution, figure existence, zero unescaped `%` in text/tables, zero personal names, zero drive-letter paths).
- Visual inspection of all generated charts confirming zero overlapping labels or clipped legends.
- Deterministic repository static audit (`python scripts/audit_adas_rules.py`) exit code `0` (`PASS`).
