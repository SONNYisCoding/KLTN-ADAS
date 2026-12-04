# Springer Nature & Standalone Two-Column Overleaf Package

This package maintains **two strictly decoupled layout standards** sharing the exact same verified empirical figures (`figures/`) and bibliographic ground truth (`sn-bibliography.bib`) with **zero layout cross-contamination**:

## Option A: Zero-Dependency 1-Column Academic Layout (`standalone_1col.tex`) — Recommended for Blank Overleaf Projects
- **Profile**: `1col` (`\documentclass[11pt]{article}`, zero external `.cls`/`.bst` required)
- **How to Compile on Overleaf**:
  1. Upload `springer_nature_overleaf_package.zip` directly as a new Overleaf project.
  2. Set Main Document to `standalone_1col.tex` (`pdfLaTeX`) and click **Recompile**.

## Option B: Zero-Dependency 2-Column Academic Layout (`standalone_article.tex`)
- **Profile**: `2col` (`\documentclass[10pt,twocolumn]{article}`, zero external `.cls`/`.bst` required)
- **Float & Equation Standard**: Full-width multi-column tables (`\begin{table*}[tbp]`) and multi-panel figures (`\begin{figure*}[tbp]`), single-column plots constrained to `width=\columnwidth`, `aligned` multi-line equations fitted to `3.3 in` column width, and complete IEEE/Springer-formatted `\bibitem` entries with every co-author and verified DOI included.
- **How to Compile on Overleaf**:
  1. Upload `springer_nature_overleaf_package.zip` directly as a new Overleaf project.
  2. Set Main Document to `standalone_article.tex` (`pdfLaTeX`) and click **Recompile**.

## Option C: Official Springer Nature Template Submission (`sn-article.tex`)
- **Profile**: `1col` (`\documentclass[sn-mathphys-num]{sn-jnl}`)
- **Note**: Requires Springer Nature's `sn-jnl.cls` and `sn-mathphys-num.bst` (not hosted on CTAN).
- **How to Compile on Overleaf**:
  1. Open Overleaf's official **Springer Nature LaTeX Template** (**New Project → Templates → Springer Nature**), which already includes `sn-jnl.cls` and `sn-mathphys-num.bst`.
  2. Upload and overwrite `sn-article.tex`, `sn-bibliography.bib`, and the `figures/` directory from this archive.
  3. Set Main Document to `sn-article.tex` (`pdfLaTeX`) and click **Recompile**.

---

## Pre-Submission Quality & Cross-Variant Parity Audit

Run `Research_paper/audit_research_paper.py` from `/KLTN-ADAS` before uploading to Overleaf:

```powershell
# 1. Recommended: Audit BOTH 1-col and 2-col profiles + Cross-Variant Scientific Parity (G14)
python Research_paper/audit_research_paper.py --audit-all --strict

# 2. Audit both profiles + live Crossref / DataCite DOI verification
python Research_paper/audit_research_paper.py --audit-all --strict --verify-doi

# 3. Audit individual layout profile explicitly
python Research_paper/audit_research_paper.py --tex Research_paper/sn-article.tex --profile 1col --strict
python Research_paper/audit_research_paper.py --tex Research_paper/standalone_article.tex --profile 2col --strict
```

### Supported CLI Flags

| Flag | Default | Purpose |
| :--- | :--- | :--- |
| `--audit-all` | `False` | Audit `sn-article.tex` (`1col`), `standalone_article.tex` (`2col`), and verify 100% citation/label/numeric parity (`G14`). |
| `--profile {auto,1col,2col}` | `auto` | Enforce layout-specific float, column-width, and equation rules. |
| `--tex <path>` | `Research_paper/sn-article.tex` | Target LaTeX manuscript when auditing a single file. |
| `--bib <path>` | `Research_paper/sn-bibliography.bib` | Authoritative BibTeX bibliography source. |
| `--compare-tex <path>` | *(disabled)* | Compare scientific citations, labels, and numbers against a second `.tex` file. |
| `--verify-doi` | `False` | Verify all DOIs online via Crossref and DataCite APIs (`HTTP 200`). |
| `--strict` | `False` | Fail (`exit 1`) on any `WARN` in addition to `FAIL`. |
| `--json-out <path>` | *(disabled)* | Export structured JSON audit report. |

> **Packaging Note**: Keep `audit_research_paper.py`, `KE_HOACH_CAI_TIEN_PAPER_Q1_Q2.md`, and `audit_report.json` local only — do **not** include them inside `springer_nature_overleaf_package.zip`.
