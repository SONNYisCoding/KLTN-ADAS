#!/usr/bin/env python3
"""
`Research_paper/audit_research_paper.py` — Layout-Aware Peer-Review Pre-Submission Auditor
==========================================================================================
Enforces deterministic technical, mathematical, bibliographic, layout-profile (`1col` vs `2col`),
and cross-variant scientific parity gates derived from Q1/Q2 peer-review standards.

Usage:
    python Research_paper/audit_research_paper.py --audit-all --strict
    python Research_paper/audit_research_paper.py --tex Research_paper/sn-article.tex --profile 1col
    python Research_paper/audit_research_paper.py --tex Research_paper/standalone_article.tex --profile 2col
    python Research_paper/audit_research_paper.py --audit-all --verify-doi
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple


@dataclass
class AuditIssue:
    gate_id: str
    severity: str  # "FAIL" | "WARN"
    location: str
    message: str


@dataclass
class AuditReport:
    tex_path: str
    bib_path: str
    profile: str
    issues: List[AuditIssue] = field(default_factory=list)

    @property
    def fail_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == "FAIL")

    @property
    def warn_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == "WARN")


def _strip_tex_comments(lines: List[str]) -> List[Tuple[int, str]]:
    """Return `(1-based line_no, uncommented_line)` preserving escaped `\\%`."""
    out: List[Tuple[int, str]] = []
    for idx, raw in enumerate(lines, 1):
        cleaned = re.sub(r"(?<!\\)%.*$", "", raw)
        out.append((idx, cleaned))
    return out


def _detect_layout_profile(uncommented_text: str, requested_profile: str = "auto") -> str:
    if requested_profile in ("1col", "2col"):
        return requested_profile
    m = re.search(r"\\documentclass(?:\[([^\]]*)\])?\{([^}]+)\}", uncommented_text)
    if not m:
        return "1col"
    opts = (m.group(1) or "").lower()
    cls = (m.group(2) or "").lower()
    if "twocolumn" in opts or cls in ("ieeetran", "acmart"):
        return "2col"
    return "1col"


def _extract_brace_content(text: str, macro_name: str) -> Optional[str]:
    """Extract balanced `{...}` content for a LaTeX macro such as `\\title` or `\\abstract`."""
    m = re.search(rf"\\{macro_name}(?:\[[^\]]*\])?\s*\{{", text)
    if not m:
        return None
    start = m.end()
    depth = 1
    pos = start
    while pos < len(text) and depth > 0:
        ch = text[pos]
        if ch == "{" and (pos == 0 or text[pos - 1] != "\\"):
            depth += 1
        elif ch == "}" and (pos == 0 or text[pos - 1] != "\\"):
            depth -= 1
        pos += 1
    if depth == 0:
        return text[start : pos - 1]
    return None


def _clean_latex_words(snippet: str) -> List[str]:
    txt = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?", " ", snippet)
    txt = re.sub(r"[{}~]", " ", txt)
    return re.findall(r"[A-Za-z0-9]+(?:[-'][A-Za-z0-9]+)*", txt)


# ---------------------------------------------------------------------------
# G00: LaTeX Brace Balance, Environment Matching & Plain-Text Underscore Check
# ---------------------------------------------------------------------------

def check_g00_latex_syntax_and_braces(tex_lines: List[Tuple[int, str]], issues: List[AuditIssue]) -> None:
    brace_stack: List[int] = []
    env_stack: List[Tuple[str, int]] = []
    makeatletter_active = False

    for ln_no, ln in tex_lines:
        if "\\makeatletter" in ln:
            makeatletter_active = True
        if not makeatletter_active:
            for m_at in re.finditer(r"\\[a-zA-Z]*@[a-zA-Z@]+", ln):
                issues.append(
                    AuditIssue(
                        "G00_AT_MACRO_LEAK",
                        "FAIL",
                        f"tex:L{ln_no}",
                        f"Internal `@` control sequence `{m_at.group(0)}` used outside `\\makeatletter...\\makeatother` (causes Undefined control sequence!).",
                    )
                )
        if "\\makeatother" in ln:
            makeatletter_active = False

        # Track curly braces (ignoring \{ and \})
        i = 0
        while i < len(ln):
            ch = ln[i]
            if ch == "\\":
                i += 2
                continue
            if ch == "{":
                brace_stack.append(ln_no)
            elif ch == "}":
                if not brace_stack:
                    issues.append(
                        AuditIssue(
                            "G00_LATEX_SYNTAX",
                            "FAIL",
                            f"tex:L{ln_no}",
                            f"Unmatched closing brace `}}` (will trigger LaTeX compile error): {ln.strip()[:90]}",
                        )
                    )
                else:
                    brace_stack.pop()
            i += 1

        # Track \begin{...} / \end{...}
        for m in re.finditer(r"\\(begin|end)\{([^}]+)\}", ln):
            kind, env_name = m.group(1), m.group(2).strip()
            if kind == "begin":
                env_stack.append((env_name, ln_no))
            else:
                if not env_stack:
                    issues.append(
                        AuditIssue(
                            "G00_LATEX_SYNTAX",
                            "FAIL",
                            f"tex:L{ln_no}",
                            f"Unmatched `\\end{{{env_name}}}` with empty environment stack.",
                        )
                    )
                else:
                    top_env, top_ln = env_stack.pop()
                    if top_env != env_name:
                        issues.append(
                            AuditIssue(
                                "G00_LATEX_SYNTAX",
                                "FAIL",
                                f"tex:L{ln_no}",
                                f"Mismatched environment: `\\begin{{{top_env}}}` at L{top_ln} closed by `\\end{{{env_name}}}` at L{ln_no}.",
                            )
                        )

    for open_ln in brace_stack[:5]:
        issues.append(
            AuditIssue(
                "G00_LATEX_SYNTAX",
                "FAIL",
                f"tex:L{open_ln}",
                f"Unclosed opening brace `{{` starting at line {open_ln}.",
            )
        )
    for env_name, open_ln in env_stack[:5]:
        issues.append(
            AuditIssue(
                "G00_LATEX_SYNTAX",
                "FAIL",
                f"tex:L{open_ln}",
                f"Unclosed environment `\\begin{{{env_name}}}` starting at line {open_ln}.",
            )
        )


# ---------------------------------------------------------------------------
# G01 .. G13: Quality, Layout Profile, Bibliography, Math & Style Gates
# ---------------------------------------------------------------------------

def check_g01_markdown_leak(tex_lines: List[Tuple[int, str]], issues: List[AuditIssue]) -> None:
    for ln_no, ln in tex_lines:
        if re.search(r"\*\*[^*\n]{2,}\*\*", ln):
            issues.append(AuditIssue("G01_MARKDOWN_LEAK", "FAIL", f"tex:L{ln_no}", f"Raw Markdown bold `**...**` leaked in LaTeX: {ln.strip()[:95]}"))
        if re.search(r"`[^`\n]{2,}`", ln) and "\\verb" not in ln:
            issues.append(AuditIssue("G01_MARKDOWN_LEAK", "FAIL", f"tex:L{ln_no}", f"Raw Markdown backticks leaked in LaTeX: {ln.strip()[:95]}"))


def check_g02_image_integrity(tex_text: str, tex_lines: List[Tuple[int, str]], base_dir: Path, issues: List[AuditIssue]) -> None:
    inc_pat = re.compile(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}")
    for ln_no, ln in tex_lines:
        for m in inc_pat.finditer(ln):
            rel_img = m.group(1).strip()
            candidates = [base_dir / rel_img]
            if Path(rel_img).suffix == "":
                for ext in (".pdf", ".png", ".jpg", ".jpeg", ".eps"):
                    candidates.append(base_dir / f"{rel_img}{ext}")
            found = next((p for p in candidates if p.is_file()), None)
            if found is None:
                issues.append(AuditIssue("G02_IMAGE_INTEGRITY", "FAIL", f"tex:L{ln_no}", f"Missing image file referenced by \\includegraphics: `{rel_img}`"))
            elif found.stat().st_size < 1024:
                issues.append(AuditIssue("G02_IMAGE_INTEGRITY", "FAIL", f"tex:L{ln_no}", f"Image file is suspiciously small/empty ({found.stat().st_size} B): `{rel_img}`"))

    fig_pat = re.compile(r"\\begin\{figure\*?\}(.*?)\\end\{figure\*?\}", re.DOTALL)
    for m in fig_pat.finditer(tex_text):
        body = m.group(1)
        start_line = tex_text[: m.start()].count("\n") + 1
        if "\\includegraphics" not in body and "\\begin{tikzpicture}" not in body:
            issues.append(
                AuditIssue(
                    "G02_IMAGE_INTEGRITY",
                    "FAIL",
                    f"tex:L{start_line}",
                    "Figure environment contains NO \\includegraphics (empty figure / placeholder boxes detected).",
                )
            )
        if "\\fbox{" in body and "\\includegraphics" not in body:
            issues.append(
                AuditIssue(
                    "G02_IMAGE_INTEGRITY",
                    "FAIL",
                    f"tex:L{start_line}",
                    "Figure environment uses placeholder \\fbox instead of real figure images.",
                )
            )


def _estimate_math_visual_width(expr: str) -> int:
    """Estimate rendered horizontal character width of a single display-math line."""
    s = expr
    # Remove sizing / formatting wrappers that add zero horizontal width
    s = re.sub(r"\\(?:left|right|bigl|bigr|Bigl|Bigr|biggl|biggr|Biggl|Biggr|displaystyle|textstyle|!)\b", "", s)
    s = re.sub(r"\\(?:text|texttt|textbf|mathrm|mathbf|mathcal|operatorname)\{([^}]*)\}", r"\1", s)
    # Replace \frac{num}{den} with max(len(num), len(den))
    for _ in range(3):
        s = re.sub(
            r"\\frac\{([^{}]*)\}\{([^{}]*)\}",
            lambda m: "X" * max(len(m.group(1).strip()), len(m.group(2).strip()), 1),
            s,
        )
    # Strip subscripts/superscripts under/over operators like \operatorname{median}_{...}
    s = re.sub(r"_(?:\{[^{}]*\}|[a-zA-Z0-9])", "x", s)
    s = re.sub(r"\^(?:\{[^{}]*\}|[a-zA-Z0-9])", "x", s)
    # Replace Greek / symbol macros with 1 char
    s = re.sub(r"\\[a-zA-Z]+", "M", s)
    s = re.sub(r"[{}]", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return len(s)


def check_g03_layout_profile_floats_and_equations(tex_text: str, profile: str, issues: List[AuditIssue]) -> None:
    """Enforce strictly decoupled 1-column (`1col`) vs 2-column (`2col`) float and equation rules."""
    is_sn_jnl = bool(re.search(r"\\documentclass(?:\[[^\]]*\])?\{sn-jnl\}", tex_text))
    if is_sn_jnl and re.search(r"\\usepackage\[[^\]]+\]\{geometry\}", tex_text):
        issues.append(
            AuditIssue(
                "G03_1COL_LAYOUT",
                "FAIL",
                "tex (preamble)",
                "`\\usepackage[...]{geometry}` causes Option Clash in `sn-jnl.cls`; use `\\geometry{...}` instead.",
            )
        )

    # 1. Inspect all table / table* environments
    tbl_pat = re.compile(r"\\begin\{(table\*?)\}(.*?)\\end\{\1\}", re.DOTALL)
    for m in tbl_pat.finditer(tex_text):
        env_name = m.group(1)
        body = m.group(2)
        start_line = tex_text[: m.start()].count("\n") + 1
        col_m = re.search(r"\\begin\{tabular\*?\}(?:\{[^}]*\})?\{([^}]+)\}", body)
        col_spec = re.sub(r"@\{[^}]*\}", "", col_m.group(1)) if col_m else ""
        n_cols = len(re.findall(r"[lcrpXmS]", col_spec))
        has_width_guard = any(
            tok in body
            for tok in ("\\resizebox", "\\adjustbox", "\\begin{tabularx}", "\\begin{tabular*}", "\\scriptsize", "\\tiny", "\\footnotesize")
        ) or ("\\def\\tablefont" in tex_text) or ("\\tablebodyfont" in tex_text)
        max_row_len = max((len(re.sub(r"\\[a-zA-Z]+|\{|\}|\$", "", r)) for r in body.splitlines() if "&" in r), default=0)

        if profile == "1col":
            if is_sn_jnl and ("\\resizebox" in body or "\\adjustbox" in body or "\\begin{tablenotes}" in body):
                issues.append(
                    AuditIssue(
                        "G03_1COL_LAYOUT",
                        "FAIL",
                        f"tex:L{start_line}",
                        "`\\resizebox` / `\\adjustbox` / `tablenotes` inside `\\begin{table}` conflicts with `sn-jnl.cls` `threeparttable` hook (drops all tables!). Use top-level `\\begin{tabular*}{\\textwidth}{@{\\extracolsep\\fill}...}` with `L{}`/`C{}` wrapped columns and `\\renewcommand{\\tablebodyfont}{\\normalfont...}`.",
                    )
                )
            if is_sn_jnl:
                ts_m = re.search(r"\\begin\{tabular\*\}\{\\textwidth\}\{([^\n]+)\}(.*?)\\end\{tabular\*\}", body, re.DOTALL)
                if not ts_m:
                    issues.append(
                        AuditIssue(
                            "G03_1COL_LAYOUT",
                            "FAIL",
                            f"tex:L{start_line}",
                            "`sn-jnl.cls` table must use top-level `\\begin{tabular*}{\\textwidth}{@{\\extracolsep\\fill}...}`.",
                        )
                    )
                else:
                    cspec_raw = re.sub(r"@\{[^}]*\}", "", ts_m.group(1)).strip()
                    col_tokens = re.findall(r"[LCRp]\{([0-9.]+)cm\}|([lcr])", cspec_raw)
                    rows_chk = [
                        [c.strip() for c in re.split(r"(?<!\\)&", re.sub(r"\\\\.*$", "", r.strip()))]
                        for r in ts_m.group(2).splitlines()
                        if re.search(r"(?<!\\)&", r) and not r.strip().startswith(("\\toprule", "\\midrule", "\\botrule", "\\cmidrule"))
                    ]
                    est_total_pt = 2.0 * max(len(col_tokens) - 1, 1) * 1.5
                    for c_idx, (cm_val, plain_c) in enumerate(col_tokens):
                        if cm_val:
                            est_total_pt += float(cm_val) * 28.3465
                        else:
                            mx_chars = max(
                                (len(re.sub(r"\\[a-zA-Z]+\*?|\{|\}|\$|~", "", r[c_idx])) for r in rows_chk if c_idx < len(r)),
                                default=4,
                            )
                            est_total_pt += mx_chars * 6.7 * 0.52
                    if est_total_pt > 445.0:
                        issues.append(
                            AuditIssue(
                                "G03_SN_TABLE_WIDTH",
                                "FAIL",
                                f"tex:L{start_line}",
                                f"`sn-jnl` table estimated width `{est_total_pt:.1f}pt` exceeds safe `445.0pt` (`\\textwidth = 453.5pt`) — wrap wide columns with `L{{...cm}}`/`C{{...cm}}`.",
                            )
                        )
            if env_name == "table*":
                issues.append(
                    AuditIssue(
                        "G03_1COL_LAYOUT",
                        "FAIL",
                        f"tex:L{start_line}",
                        "Starred `\\begin{table*}` used in 1-column layout — use `\\begin{table}` to prevent float drift.",
                    )
                )
            if (n_cols >= 6 or max_row_len >= 115) and not has_width_guard:
                issues.append(
                    AuditIssue(
                        "G03_1COL_LAYOUT",
                        "FAIL",
                        f"tex:L{start_line}",
                        f"Wide 1-col table ({n_cols} cols, ~{max_row_len} chars) lacks width protection (`\\resizebox` / `tabularx`).",
                    )
                )
        else:  # profile == "2col"
            if env_name == "table":
                if "\\textwidth" in body:
                    issues.append(
                        AuditIssue(
                            "G03_2COL_LAYOUT",
                            "FAIL",
                            f"tex:L{start_line}",
                            "Single-column `\\begin{table}` contains `\\textwidth` in 2-column layout — guaranteed column collision/clipping! Use `\\begin{table*}` or `\\columnwidth`.",
                        )
                    )
                if n_cols >= 5 or max_row_len >= 75:
                    issues.append(
                        AuditIssue(
                            "G03_2COL_LAYOUT",
                            "FAIL",
                            f"tex:L{start_line}",
                            f"Multi-column wide table ({n_cols} cols, ~{max_row_len} chars) placed inside 1-column `\\begin{{table}}` in 2-col layout — must use `\\begin{{table*}}`.",
                        )
                    )
            else:  # table* in 2col
                if (n_cols >= 6 or max_row_len >= 115) and not has_width_guard:
                    issues.append(
                        AuditIssue(
                            "G03_2COL_LAYOUT",
                            "FAIL",
                            f"tex:L{start_line}",
                            f"Wide 2-col `\\begin{{table*}}` ({n_cols} cols) lacks width guard (`\\resizebox{{\\textwidth}}{{!}}`).",
                        )
                    )

    # 2. Inspect all figure / figure* environments
    fig_pat = re.compile(r"\\begin\{(figure\*?)\}(.*?)\\end\{\1\}", re.DOTALL)
    for m in fig_pat.finditer(tex_text):
        env_name = m.group(1)
        body = m.group(2)
        start_line = tex_text[: m.start()].count("\n") + 1
        if profile == "1col" and env_name == "figure*":
            issues.append(
                AuditIssue(
                    "G03_1COL_LAYOUT",
                    "FAIL",
                    f"tex:L{start_line}",
                    "Starred `\\begin{figure*}` used in 1-column layout — use standard `\\begin{figure}` for natural placement.",
                )
            )
        elif profile == "2col" and env_name == "figure":
            if "\\textwidth" in body:
                issues.append(
                    AuditIssue(
                        "G03_2COL_LAYOUT",
                        "FAIL",
                        f"tex:L{start_line}",
                        "Single-column `\\begin{figure}` uses `\\textwidth` in 2-column layout — overflows into adjacent column! Use `width=\\columnwidth` or `\\begin{figure*}`.",
                    )
                )
            m_col = re.search(r"width\s*=\s*([0-9.]+)\s*\\columnwidth", body)
            if m_col and float(m_col.group(1)) > 1.0:
                issues.append(
                    AuditIssue(
                        "G03_2COL_LAYOUT",
                        "FAIL",
                        f"tex:L{start_line}",
                        f"Single-column `\\begin{{figure}}` exceeds column width (`{m_col.group(1)}\\columnwidth`).",
                    )
                )

    # 4. Ensure floats are flushed (\clearpage or \FloatBarrier) before References so figures never drift into bibliography
    if not re.search(r"(?:\\clearpage|\\FloatBarrier)[\s\S]{0,60}(?:\\bibliography\{|\\begin\{thebibliography\})", tex_text):
        issues.append(
            AuditIssue(
                "G03_FLOAT_BARRIER",
                "FAIL",
                "tex (before bibliography)",
                "Missing `\\clearpage` (or `\\FloatBarrier`) before References — late figures (e.g. Fig. 10) can drift inside the bibliography!",
            )
        )
    # 3. Display equation width check for narrow 2-column layout
    if profile == "2col":
        eq_pat = re.compile(r"\\begin\{(equation\*?|align\*?)\}(.*?)\\end\{\1\}", re.DOTALL)
        for m in eq_pat.finditer(tex_text):
            body = m.group(2)
            start_line = tex_text[: m.start()].count("\n") + 1
            body_clean = re.sub(r"\\(?:begin|end)\{(?:aligned|split)\}", "", body)
            sublines = [sl.strip() for sl in re.split(r"\\\\", body_clean) if sl.strip()]
            for sl in sublines:
                est_w = _estimate_math_visual_width(sl)
                if est_w > 54:
                    issues.append(
                        AuditIssue(
                            "G03_2COL_EQUATION_WIDTH",
                            "FAIL",
                            f"tex:L{start_line}",
                            f"Display equation line too wide for 2-column `3.3 in` column (estimated width {est_w} > 54) — wrap with `\\begin{{aligned}} ... \\\\ ... \\end{{aligned}}`.",
                        )
                    )


def _parse_bib_entries(bib_text: str) -> List[Dict[str, str]]:
    entries: List[Dict[str, str]] = []
    starts = list(re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", bib_text))
    for i, m in enumerate(starts):
        e_type = m.group(1).lower()
        if e_type in ("comment", "preamble", "string"):
            continue
        e_key = m.group(2).strip()
        end_pos = starts[i + 1].start() if (i + 1) < len(starts) else len(bib_text)
        chunk = bib_text[m.end() : end_pos]
        line_no = bib_text[: m.start()].count("\n") + 1
        fields: Dict[str, str] = {"_type": e_type, "_key": e_key, "_line": str(line_no)}
        pos = 0
        while pos < len(chunk):
            fm = re.search(r"(\w+)\s*=\s*", chunk[pos:])
            if not fm:
                break
            fk = fm.group(1).lower()
            v_start = pos + fm.end()
            if v_start >= len(chunk):
                break
            ch0 = chunk[v_start]
            if ch0 == "{":
                depth = 1
                p2 = v_start + 1
                while p2 < len(chunk) and depth > 0:
                    if chunk[p2] == "{":
                        depth += 1
                    elif chunk[p2] == "}":
                        depth -= 1
                    p2 += 1
                fv = chunk[v_start + 1 : p2 - 1].strip()
                pos = p2
            elif ch0 == '"':
                p2 = chunk.find('"', v_start + 1)
                if p2 == -1:
                    break
                fv = chunk[v_start + 1 : p2].strip()
                pos = p2 + 1
            else:
                m_num = re.match(r"[^,\n\}]+", chunk[v_start:])
                fv = m_num.group(0).strip() if m_num else ""
                pos = v_start + (m_num.end() if m_num else 1)
            fields[fk] = re.sub(r"\s+", " ", fv)
        entries.append(fields)
    return entries


def _verify_doi_online(doi: str) -> Tuple[bool, str]:
    clean_doi = doi.strip().removeprefix("https://doi.org/").removeprefix("http://doi.org/")
    primary_url = (
        f"https://api.datacite.org/dois/{clean_doi}"
        if clean_doi.lower().startswith("10.48550/arxiv.")
        else f"https://api.crossref.org/works/{clean_doi}"
    )
    req = urllib.request.Request(primary_url, headers={"User-Agent": "MonoClothoid-ADAS-PaperAuditor/2.0"})
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            if resp.status == 200:
                return True, "HTTP 200"
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return False, "HTTP 404"
    except Exception:
        pass

    # Fallback to global DOI Handle Resolver if DataCite/Crossref rate-limits (503/timeout)
    handle_url = f"https://doi.org/api/handles/{clean_doi}"
    req_h = urllib.request.Request(handle_url, headers={"User-Agent": "MonoClothoid-ADAS-PaperAuditor/2.0"})
    try:
        with urllib.request.urlopen(req_h, timeout=8) as resp_h:
            payload = json.loads(resp_h.read().decode("utf-8", errors="ignore"))
            if resp_h.status == 200 and payload.get("responseCode") == 1:
                return True, "DOI Handle Verified (responseCode=1)"
            return False, f"Handle responseCode={payload.get('responseCode')}"
    except urllib.error.HTTPError as e:
        return False, f"HTTP {e.code}"
    except Exception as e:
        return False, str(e)


def _count_bib_authors(author_field: str) -> int:
    a = author_field.strip()
    if not a:
        return 0
    if a.startswith("{") and a.endswith("}"):
        return 1
    return len([p.strip() for p in re.split(r"\s+and\s+", a) if p.strip()])


def _normalize_ascii_letters(s: str) -> str:
    s = re.sub(r"\\['\"^`~=.uvHckbd]\{?([A-Za-z])\}?", r"\1", s)
    s = re.sub(r"[^A-Za-z]", "", s)
    return s.lower()


def check_g04_bibtex_and_bibitem_integrity(tex_text: str, bib_path: Path, verify_doi: bool, issues: List[AuditIssue]) -> None:
    if not bib_path.is_file():
        issues.append(AuditIssue("G04_BIBTEX_INTEGRITY", "FAIL", str(bib_path), "BibTeX file not found."))
        return
    bib_text = bib_path.read_text(encoding="utf-8", errors="ignore")
    entries = _parse_bib_entries(bib_text)
    bib_by_key = {e["_key"]: e for e in entries}
    bib_keys = set(bib_by_key.keys())

    for e in entries:
        key = e["_key"]
        e_type = e["_type"]
        loc = f"bib:L{e['_line']} ({key})"
        author = e.get("author", "").strip()
        if not author:
            issues.append(AuditIssue("G04_BIBTEX_INTEGRITY", "FAIL", loc, "Missing or empty `author` field (will render leading comma)."))
        elif re.search(r"\band\s+others\b|\bet\s+al\.?", author, re.IGNORECASE):
            issues.append(AuditIssue("G04_BIBTEX_INTEGRITY", "FAIL", loc, f"Truncated author list (`and others` / `et al.`) in `{author[:60]}`; list all co-authors."))
        elif not (author.startswith("{") and author.endswith("}")):
            # Enforce canonical `Last, First` format for personal authors so `.bst` styles never misparse surnames
            for part in [p.strip() for p in re.split(r"\s+and\s+", author) if p.strip()]:
                if "," not in part:
                    issues.append(
                        AuditIssue(
                            "G04_BIBTEX_INTEGRITY",
                            "FAIL",
                            loc,
                            f"Author `{part}` is not in canonical `Last, First` BibTeX format (or double-braced corporate `{{...}}`).",
                        )
                    )
                    break

        if not e.get("title", "").strip():
            issues.append(AuditIssue("G04_BIBTEX_INTEGRITY", "FAIL", loc, "Missing `title` field."))
        if not e.get("year", "").strip():
            issues.append(AuditIssue("G04_BIBTEX_INTEGRITY", "FAIL", loc, "Missing `year` field."))
        if not any(e.get(k, "").strip() for k in ("journal", "booktitle", "publisher", "institution", "howpublished", "eprint", "archiveprefix")):
            issues.append(AuditIssue("G04_BIBTEX_INTEGRITY", "FAIL", loc, "Missing venue (`journal`/`booktitle`/`institution`/`howpublished`)."))
        if e_type == "inproceedings" and e.get("publisher", "").strip() and not e.get("address", "").strip():
            issues.append(
                AuditIssue(
                    "G04_BIBTEX_INTEGRITY",
                    "FAIL",
                    loc,
                    "`@inproceedings` sets `publisher` without `address` — `sn-mathphys-num.bst` will print literal `???` after publisher name.",
                )
            )

        doi = e.get("doi", "").strip()
        if e_type in ("article", "inproceedings") and not doi:
            issues.append(AuditIssue("G04_BIBTEX_INTEGRITY", "WARN", loc, "Journal/conference entry has no `doi` field."))
        if verify_doi and doi:
            ok_d, msg_d = _verify_doi_online(doi)
            if not ok_d:
                issues.append(AuditIssue("G04_BIBTEX_INTEGRITY", "FAIL", loc, f"DOI verification failed for `{doi}` ({msg_d})."))

    # Cross-check \cite{...} keys in manuscript
    cited_keys = set()
    for m in re.finditer(r"\\cite[a-zA-Z]*\*?(?:\[[^\]]*\])*\{([^}]+)\}", tex_text):
        for ck in m.group(1).split(","):
            ck_clean = ck.strip()
            if ck_clean:
                cited_keys.add(ck_clean)
    for missing in sorted(cited_keys - bib_keys):
        issues.append(AuditIssue("G04_BIBTEX_INTEGRITY", "FAIL", "tex", f"Orphan citation `\\cite{{{missing}}}` not found in `{bib_path.name}`."))
    for uncited in sorted(bib_keys - cited_keys):
        issues.append(AuditIssue("G04_BIBTEX_INTEGRITY", "WARN", f"bib ({uncited})", "BibTeX entry is never cited in the manuscript."))

    # If manuscript embeds \begin{thebibliography}, audit every \bibitem strictly against BibTeX!
    m_bibenv = re.search(r"\\begin\{thebibliography\}\{[^}]*\}(.*?)\\end\{thebibliography\}", tex_text, re.DOTALL)
    if m_bibenv:
        bibenv_body = m_bibenv.group(1)
        bibenv_start_ln = tex_text[: m_bibenv.start()].count("\n") + 1
        item_starts = list(re.finditer(r"\\bibitem(?:\[[^\]]*\])?\{([^}]+)\}", bibenv_body))
        bibitem_keys = set()
        for idx, im in enumerate(item_starts):
            bkey = im.group(1).strip()
            bibitem_keys.add(bkey)
            end_p = item_starts[idx + 1].start() if (idx + 1) < len(item_starts) else len(bibenv_body)
            raw_entry = bibenv_body[im.end() : end_p].strip()
            ln_no = bibenv_start_ln + bibenv_body[: im.start()].count("\n")
            loc = f"tex:L{ln_no} (\\bibitem{{{bkey}}})"

            if not raw_entry or raw_entry.startswith((",", "``", '"')):
                issues.append(AuditIssue("G04_BIBITEM_INTEGRITY", "FAIL", loc, "Missing author name at start of `\\bibitem`!"))
                continue
            if "``" not in raw_entry or "''" not in raw_entry:
                issues.append(AuditIssue("G04_BIBITEM_INTEGRITY", "FAIL", loc, "Missing standard LaTeX quoted title ``` ``...'' ``` in `\\bibitem`."))
                continue

            author_seg = raw_entry.split("``", 1)[0].strip().rstrip(",")
            if not author_seg:
                issues.append(AuditIssue("G04_BIBITEM_INTEGRITY", "FAIL", loc, "Empty author segment before title in `\\bibitem`!"))
            if re.search(r"\band\s+others\b|\bet\s+al\.?", author_seg, re.IGNORECASE):
                issues.append(AuditIssue("G04_BIBITEM_INTEGRITY", "FAIL", loc, f"Truncated author list in `\\bibitem`: `{author_seg[:65]}`."))
            if len(re.findall(r"\band\b", author_seg)) >= 2:
                issues.append(
                    AuditIssue(
                        "G04_BIBITEM_INTEGRITY",
                        "FAIL",
                        loc,
                        f"Raw BibTeX `Author1 and Author2 and Author3` leaked into formatted `\\bibitem`: `{author_seg[:70]}`.",
                    )
                )
            if not re.search(r"\b(?:19|20)\d{2}\b", raw_entry):
                issues.append(AuditIssue("G04_BIBITEM_INTEGRITY", "FAIL", loc, "Missing 4-digit publication year in `\\bibitem`."))

            # Check unescaped underscore outside \url{...}
            without_urls = re.sub(r"\\url\{[^}]*\}", "", raw_entry)
            if re.search(r"(?<!\\)_", without_urls):
                issues.append(
                    AuditIssue(
                        "G04_BIBITEM_INTEGRITY",
                        "FAIL",
                        loc,
                        "Unescaped `_` outside `\\url{...}` in `\\bibitem` (will trigger LaTeX math-mode error on DOIs like `_1`). Escape as `\\_1`.",
                    )
                )

            # Parity check of author count & first author surname against sn-bibliography.bib
            if bkey in bib_by_key:
                bib_auth = bib_by_key[bkey].get("author", "")
                exp_n = _count_bib_authors(bib_auth)
                if exp_n >= 2:
                    # Formatted IEEE/Springer list has commas/and separating authors
                    if exp_n == 2:
                        obs_n = 2 if " and " in author_seg else 1
                    else:
                        obs_n = author_seg.count(",") + 1 if ", and " in author_seg else author_seg.count(",") + (1 if " and " in author_seg else 0)
                    if obs_n != exp_n:
                        issues.append(
                            AuditIssue(
                                "G04_BIBITEM_PARITY",
                                "FAIL",
                                loc,
                                f"Author count mismatch vs `{bib_path.name}`: `\\bibitem` has {obs_n} author(s), `.bib` has {exp_n}.",
                            )
                        )
                first_bib_surname = _normalize_ascii_letters(bib_auth.split(" and ")[0].split(",")[0])
                if first_bib_surname and first_bib_surname not in _normalize_ascii_letters(author_seg):
                    issues.append(
                        AuditIssue(
                            "G04_BIBITEM_PARITY",
                            "FAIL",
                            loc,
                            f"First author mismatch vs `{bib_path.name}` (`{bib_auth.split(' and ')[0]}` vs `{author_seg[:45]}`).",
                        )
                    )

        for missing_bi in sorted(cited_keys - bibitem_keys):
            issues.append(AuditIssue("G04_BIBITEM_INTEGRITY", "FAIL", "tex (thebibliography)", f"Cited key `{missing_bi}` missing from `\\begin{{thebibliography}}`."))


def check_g05_software_jargon(tex_lines: List[Tuple[int, str]], base_dir: Path, issues: List[AuditIssue]) -> None:
    jargon_patterns = [
        (r"\bv5\.[0-9]+\b", "Internal pipeline version tag (`v5.x`)"),
        (r"\bv1\.0\.0\b", "Internal software version tag (`v1.0.0`)"),
        (r"synergistic\\_?v3", "Internal fusion mode identifier (`synergistic_v3`)"),
        (r"run\\_?id|master\\_?case\\_?4", "Internal experiment `run_id` / log identifier"),
        (r"\bCASE\\_?[1-4]\b", "Internal script scenario ID (`CASE_1..4`)"),
        (r"G4\\_?c2\\_?exit\\_?lag|H5\\_?unwind\\_?err", "Internal gate code identifier"),
        (r"\bpytest\b", "Unit-test framework name (`pytest`) in academic text"),
        (r"adas\\_?app", "Internal repository package name (`adas_app`)"),
        (r"\bFrameRecord\b", "Internal dataclass name (`FrameRecord`)"),
        (r"\bLatestFrameSlot\b", "Internal class name (`LatestFrameSlot`)"),
        (r"\bClothoidDepthV[O0]Engine\b", "Internal Python class name (`ClothoidDepthVOEngine`)"),
        (r"Transparent\s+Tier-3", "Undefined internal benchmark tier label (`Transparent Tier-3`)"),
        (r"12-combination\s+matrix", "Undefined internal script label (`12-combination matrix`)"),
        (r"^\s*(?:H1\s*/\s*H3|H4\s*/\s*H5|G[1-6](?:\s*/\s*G[1-6])?)\s*&", "Unexplained internal gate code (`H1/H3`, `G1..G6`) in table"),
    ]
    for ln_no, ln in tex_lines:
        for pat, desc in jargon_patterns:
            if re.search(pat, ln):
                issues.append(AuditIssue("G05_SOFTWARE_JARGON", "FAIL", f"tex:L{ln_no}", f"{desc} found in prose: {ln.strip()[:90]}"))

    fig_script = base_dir / "generate_report_figures.py"
    if fig_script.is_file():
        for idx, raw_ln in enumerate(fig_script.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            if raw_ln.lstrip().startswith("#") or '"""' in raw_ln:
                continue
            for tok in ("LatestFrameSlot", "FrameRecord", "ClothoidDepthVOEngine", "synergistic_v3", "adas_app"):
                if tok in raw_ln:
                    issues.append(
                        AuditIssue(
                            "G05_FIGURE_JARGON",
                            "FAIL",
                            f"generate_report_figures.py:L{idx}",
                            f"Internal code identifier `{tok}` leaked into figure label script: {raw_ln.strip()[:85]}",
                        )
                    )


def check_g06_portable_paths(tex_lines: List[Tuple[int, str]], issues: List[AuditIssue]) -> None:
    drive_pat = re.compile(r"\b[cdefghCDEFGH]:[\\/]")
    for ln_no, ln in tex_lines:
        if drive_pat.search(ln):
            issues.append(AuditIssue("G06_PORTABLE_PATHS", "FAIL", f"tex:L{ln_no}", f"Hardcoded local drive path detected: {ln.strip()[:90]}"))


def check_g07_overclaims_and_scope(tex_lines: List[Tuple[int, str]], issues: List[AuditIssue]) -> None:
    overclaim_patterns = [
        (r"compliant\s+with\s+ISO\s*15623|ISO\s*15623(?:/17361)?\s+compliant|full\s+ISO\s*15623\s+compliance", "Overclaim: ISO 15623/17361 compliance requires closed-track testing; use `ISO-inspired thresholds`."),
        (r"100\\?%\s+of\s+the\s+834[- ]frame|100\\?%\s+KITTI\s+Tracking\s+benchmark", "Misleading scope claim: 834 frames is 3 of 21 KITTI Tracking sequences, not 100% of the benchmark."),
        (r"42\s*\(35f\)", "Tiny 35-frame CULane Cross-road validation sample (`42 (35f)`) cannot be compared against full CULane test FP."),
    ]
    for ln_no, ln in tex_lines:
        for pat, desc in overclaim_patterns:
            if re.search(pat, ln, re.IGNORECASE):
                issues.append(AuditIssue("G07_OVERCLAIMS_AND_SCOPE", "FAIL", f"tex:L{ln_no}", desc))


def check_g08_math_looming_formula(tex_lines: List[Tuple[int, str]], issues: List[AuditIssue]) -> None:
    bad_looming = re.compile(
        r"\\frac\{\s*A(?:_\{?[^}]+\}?)?\s*\}\{\s*(?:\\dot\{A\}|dA\s*/\s*dt|\\Delta\s*A)"
        r"|\bA(?:_\{?[^}]+\}?)?\s*/\s*\(?\s*(?:\\dot\{A\}|dA\s*/\s*dt|\\Delta\s*A)"
    )
    for ln_no, ln in tex_lines:
        if bad_looming.search(ln) and not re.search(r"2\s*\\?,?\s*A|2\s*\\frac\{\s*A", ln):
            issues.append(
                AuditIssue(
                    "G08_MATH_LOOMING_FORMULA",
                    "FAIL",
                    f"tex:L{ln_no}",
                    "Optical Looming area formula missing factor `2` (since A ~ 1/Z^2, TTC = 2A / (dA/dt)).",
                )
            )


def check_g09_mot_sanity(tex_lines: List[Tuple[int, str]], issues: List[AuditIssue]) -> None:
    for ln_no, ln in tex_lines:
        ln_no_std = re.sub(r"(?:\$?\\pm\$?|±)\s*[0-9.]+\\?%?", "", ln)
        if re.search(r"(?:&|\s|\\textbf\{)(1\.41|2\.86|3\.41)(?:\\?%|\}|\s|&)", ln_no_std) or re.search(
            r"(?:&|\s|\\textbf\{)(0\.54|0\.8[0-9]|1\.02)(?:\\?%|\}|\s|&)", ln_no_std
        ):
            if any(k in ln.lower() for k in ("mota", "hota", "yolov10", "track", "bytetrack", "ablation")):
                issues.append(
                    AuditIssue(
                        "G09_MOT_SANITY",
                        "FAIL",
                        f"tex:L{ln_no}",
                        f"Class-mismatched MOTA/HOTA value (< 5%) still present; filter to Car/Pedestrian before TrackEval: {ln.strip()[:85]}",
                    )
                )


def check_g10_title_abstract_budget(tex_text: str, issues: List[AuditIssue]) -> None:
    title = _extract_brace_content(tex_text, "title")
    if title:
        t_words = _clean_latex_words(title)
        if len(t_words) > 16:
            issues.append(AuditIssue("G10_TITLE_ABSTRACT_BUDGET", "WARN", "tex (\\title)", f"Title is long ({len(t_words)} words; target <= 16 words)."))
        if re.search(r"\bsynergistic\b", title, re.IGNORECASE):
            issues.append(AuditIssue("G10_TITLE_ABSTRACT_BUDGET", "WARN", "tex (\\title)", "Title contains buzzword `Synergistic`; prefer concise `Modular` or `Decoupled`."))

    abstract = _extract_brace_content(tex_text, "abstract")
    if abstract is None:
        m_abs = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", tex_text, re.DOTALL)
        abstract = m_abs.group(1) if m_abs else None
    if abstract:
        a_words = _clean_latex_words(abstract)
        if len(a_words) > 250:
            issues.append(AuditIssue("G10_TITLE_ABSTRACT_BUDGET", "WARN", "tex (abstract)", f"Abstract is verbose ({len(a_words)} words; target 160–220 words for Springer/IEEE)."))


def check_g11_ai_cliche_and_list_density(tex_lines: List[Tuple[int, str]], issues: List[AuditIssue]) -> None:
    cliche_patterns = [
        (r"In accordance with transparent reporting practices", "LLM meta-commentary phrase (`In accordance with transparent reporting practices`)"),
        (r"To address these challenges jointly,\s+this study develops", "LLM boilerplate transition (`To address these challenges jointly...`)"),
        (r"exposes a fundamental architectural tension", "LLM dramatic cliché (`exposes a fundamental architectural tension`)"),
        (r"\bslashes\s+error\b", "Sensationalist verb (`slashes error`); use neutral `reduces error`"),
        (r"For complete transparency,", "LLM meta-transition (`For complete transparency,`)"),
        (r"warrant explicit discussion", "LLM boilerplate (`warrant explicit discussion`)"),
        (r"static manuscript auditing|SHA-256-sealed benchmark manifests", "Agentic workflow phrasing in Declarations"),
        (r"—[^—\n]{5,160}—", "Parenthetical em-dash pair (`— ... —`) typical of LLM prose; rewrite with commas or clauses"),
    ]
    bold_item_count = 0
    for ln_no, ln in tex_lines:
        for pat, desc in cliche_patterns:
            if re.search(pat, ln, re.IGNORECASE):
                issues.append(AuditIssue("G11_AI_CLICHE_AND_LIST_DENSITY", "WARN", f"tex:L{ln_no}", desc))
        if re.search(r"\\item\s+\\textbf\{[^}]+\}:", ln):
            bold_item_count += 1
    if bold_item_count >= 12:
        issues.append(
            AuditIssue(
                "G11_AI_CLICHE_AND_LIST_DENSITY",
                "WARN",
                "tex",
                f"High density of bold-lead bullet items (`\\item \\textbf{{...}}:` count = {bold_item_count}); convert narrative sections to connected prose.",
            )
        )


def check_g12_publishing_metadata(tex_text: str, issues: List[AuditIssue]) -> None:
    if re.search(r"Consortium", tex_text):
        issues.append(AuditIssue("G12_PUBLISHING_METADATA", "WARN", "tex (author)", "Author block still uses generic `Consortium` placeholder; replace with real authors & affiliations before submission."))
    for label, pat in (
        ("Data/Code Availability", r"data\s+availability|code\s+availability"),
        ("Funding statement", r"\bfunding\b"),
        ("Conflict of Interest / Competing Interests", r"conflict\s+of\s+interest|competing\s+interest"),
    ):
        if not re.search(pat, tex_text, re.IGNORECASE):
            issues.append(AuditIssue("G12_PUBLISHING_METADATA", "WARN", "tex (declarations)", f"Missing standard journal declaration: `{label}`."))


def check_g13_gate_count_consistency(tex_text: str, issues: List[AuditIssue]) -> None:
    gate_nums = set(re.findall(r"\b(\d+)[-\s]+(?:acceptance\s+|hard\s+|kinodynamic\s+)?gates?\b", tex_text, re.IGNORECASE))
    if len(gate_nums) > 1:
        issues.append(
            AuditIssue(
                "G13_GATE_COUNT_CONSISTENCY",
                "FAIL",
                "tex",
                f"Inconsistent acceptance gate counts mentioned across manuscript: {sorted(gate_nums)}. Unify to one exact count.",
            )
        )


def check_g15_empirical_data_consistency(tex_text: str, base_dir: Path, issues: List[AuditIssue]) -> None:
    """Cross-verify manuscript tables, equations, and prose against `./data/` empirical artifacts."""
    # 1. Section 4 Methodology equations must stay symbolic (no hardcoded OLS fit numbers inside Section 4)
    m_s4 = re.search(r"\\section\{Proposed Methodology\}(.*?)\\section\{Experimental Results", tex_text, re.DOTALL)
    if m_s4 and re.search(r"0\.997823|0\.059170|0\.6434", m_s4.group(1)):
        issues.append(
            AuditIssue(
                "G15_EMPIRICAL_CONSISTENCY",
                "FAIL",
                "tex (Section 4)",
                "Hardcoded calibration constants found inside Methodology Section 4; keep Eq. (1) symbolic `(alpha, beta)` and report fitted values in Section 5.3.",
            )
        )

    # 2. Detection latency alignment with `data/kitti_tracking_benchmark_report.csv` (no stale 9.31 / 10.57 / 10.83 ms)
    if re.search(r"\b(?:9\.31|10\.57|10\.83|9\.14)\b", tex_text):
        issues.append(
            AuditIssue(
                "G15_EMPIRICAL_CONSISTENCY",
                "FAIL",
                "tex (Section 5.1 / Table 1)",
                "Stale standalone detection latency (`9.31/10.57/10.83/9.14 ms`) conflicts with `kitti_tracking_benchmark_report.csv` (`8.82/9.65/10.42/8.71 ms`) and Figure 2(a).",
            )
        )

    # 3. Section 5.3 must explain BOTH Figure 6 near-field closing error (`0.33` / `0.21`) and 21-seq unfiltered (`3.71` / `3.66`)
    m_s53 = re.search(r"\\subsection\{Subsystem 3:.*?\}(.*?)\\subsection\{Runtime Optimization", tex_text, re.DOTALL)
    if m_s53:
        s53 = m_s53.group(1)
        for req_tok in ("0.33", "0.21", "3.71", "3.66"):
            if req_tok not in s53:
                issues.append(
                    AuditIssue(
                        "G15_EMPIRICAL_CONSISTENCY",
                        "FAIL",
                        "tex (Section 5.3)",
                        f"Section 5.3 missing `{req_tok} m/s` velocity metric needed to reconcile Figure 6(a) near-field benchmark with 21-sequence trajectory audit.",
                    )
                )

    # 4. Table 8 (`tab:ablation_gpu`) `Proposed Full` row must report same-session `27.34 ms`
    m_ab = re.search(r"Proposed Full \(Integrated Pipeline\)[^\n]*", tex_text)
    if m_ab and "27.34" not in m_ab.group(0):
        issues.append(
            AuditIssue(
                "G15_EMPIRICAL_CONSISTENCY",
                "FAIL",
                "tex (Table 8)",
                "`Proposed Full` row in Table 8 must report exact same-session latency (`27.34 ms`) rather than cross-session `25.98 ms`.",
            )
        )

    # 5. Table 9 (`tab:oracle`) must trace 1-to-1 to `data/unified_11gate_verification_report.json`
    oracle_p = base_dir / "data" / "unified_11gate_verification_report.json"
    if not oracle_p.is_file():
        issues.append(AuditIssue("G15_EMPIRICAL_CONSISTENCY", "FAIL", "data/unified_11gate_verification_report.json", "Missing Table 9 JSON report."))
    else:
        orc = json.loads(oracle_p.read_text(encoding="utf-8"))
        m_t9 = re.search(r"\\label\{tab:oracle\}(.*?)\\end\{table\*?\}", tex_text, re.DOTALL)
        t9_body = m_t9.group(1) if m_t9 else ""
        for tok in [
            f"{orc['differential_guardrails_h1_h5']['H1_max_hood_drift_px']:.2f}",
            f"{orc['differential_guardrails_h1_h5']['H5_seq0001_f242_curve_unwind_err_px']:.1f}",
            f"{orc['clothoid_kinodynamic_gates_g1_g6']['G1_max_dx18_m']:.3f}",
            f"{orc['clothoid_kinodynamic_gates_g1_g6']['G2_seq0001_curve_bev_ade_m']:.3f}",
            f"{orc['clothoid_kinodynamic_gates_g1_g6']['G2_seq0000_bev_ade_m']:.3f}",
            f"{orc['clothoid_kinodynamic_gates_g1_g6']['G3_straight_false_bending_pct']:.2f}",
            f"{orc['clothoid_kinodynamic_gates_g1_g6']['G5_free_space_coverage_pct']:.1f}",
            f"{orc['clothoid_kinodynamic_gates_g1_g6']['G6_t4_host_clothoid_vo_mean_ms']:.3f}",
        ]:
            if tok not in t9_body:
                issues.append(AuditIssue("G15_EMPIRICAL_CONSISTENCY", "FAIL", "tex (Table 9)", f"Table 9 missing `{tok}`."))

    # 6. Table 10 (`tab:system`) must trace 1-to-1 to `data/baseline_comparison_t4_report.json`
    base_p = base_dir / "data" / "baseline_comparison_t4_report.json"
    if not base_p.is_file():
        issues.append(AuditIssue("G15_EMPIRICAL_CONSISTENCY", "FAIL", "data/baseline_comparison_t4_report.json", "Missing Table 10 JSON report."))
    else:
        brep = json.loads(base_p.read_text(encoding="utf-8"))
        sa, sb = brep["scenario_a_native_2d"], brep["scenario_b_augmented_adas"]
        m_t10 = re.search(r"\\label\{tab:system\}(.*?)\\end\{table\*?\}", tex_text, re.DOTALL)
        t10_body = m_t10.group(1) if m_t10 else ""
        if re.search(r"YOLOPv2.*?\[Ref\]|HybridNets.*?\[Ref\]", t10_body):
            issues.append(AuditIssue("G15_EMPIRICAL_CONSISTENCY", "FAIL", "tex (Table 10)", "Stale [Ref] on YOLOPv2/HybridNets in Table 10."))
        for tok in [
            f"{sa['yolopv2_fp16']['mean_ms']:.2f}",
            f"{sa['hybridnets_fp16']['mean_ms']:.2f}",
            f"{sa['yolopx_fp16']['mean_ms']:.2f}",
            f"{sb['yolopv2_plus_dav2']['mean_ai_ms']:.2f}",
            f"{sb['hybridnets_plus_dav2']['mean_ai_ms']:.2f}",
            f"{sb['yolopx_plus_dav2']['mean_ai_ms']:.2f}",
            f"{sb['yolopv2_plus_dav2']['fcw_3d_gt']['vkitti_calibrated_balanced']['caution']['F1_pct']:.2f}",
            f"{sb['hybridnets_plus_dav2']['fcw_3d_gt']['vkitti_calibrated_balanced']['caution']['F1_pct']:.2f}",
            f"{sb['yolopx_plus_dav2']['fcw_3d_gt']['vkitti_calibrated_balanced']['caution']['F1_pct']:.2f}",
            f"{brep['proposed_v6_reference']['fcw_balanced']['F1_pct']:.2f}",
        ]:
            if tok not in t10_body:
                issues.append(AuditIssue("G15_EMPIRICAL_CONSISTENCY", "FAIL", "tex (Table 10)", f"Table 10 missing `{tok}`."))

    # 7. Double-blind & language hygiene check across `data/`
    data_dir = base_dir / "data"
    if data_dir.is_dir():
        leak_pat = re.compile(r"sonnyiscoding|\bkltn\b|kltn[-_]adas|[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]", re.IGNORECASE)
        for df in sorted(data_dir.iterdir()):
            if df.is_file() and df.suffix.lower() in (".json", ".csv", ".md", ".txt"):
                m_lk = leak_pat.search(df.read_text(encoding="utf-8", errors="ignore"))
                if m_lk:
                    issues.append(AuditIssue("G15_DATA_HYGIENE", "FAIL", f"data/{df.name}", f"Leaked token `{m_lk.group(0)}`."))


# ---------------------------------------------------------------------------
# G14: Cross-Variant Pure Scientific Parity (`1col` vs `2col` Data Lock)
# ---------------------------------------------------------------------------

def _extract_scientific_core(uncommented_text: str) -> str:
    """Slice strictly from `\\section{Introduction}` up to bibliography, stripping layout-only tokens."""
    m_start = re.search(r"\\section\{Introduction\}", uncommented_text)
    start_idx = m_start.start() if m_start else 0
    m_end = re.search(r"\\bibliography\{|\\begin\{thebibliography\}", uncommented_text[start_idx:])
    end_idx = start_idx + m_end.start() if m_end else len(uncommented_text)
    core = uncommented_text[start_idx:end_idx]
    # Strip layout-only differences (`width=...`, `\resizebox{...}{!}`, `aligned`, `[htbp]`/`[tbp]`, `\allowbreak`, spacing)
    core = re.sub(r"\\includegraphics\[[^\]]*\]", r"\\includegraphics", core)
    core = re.sub(r"\\begin\{tabular\*?\}(?:\{[^}]*\})?\{[^\n]*\}", "", core)
    core = re.sub(r"\\end\{tabular\*?\}", "", core)
    core = re.sub(r"\\resizebox\{[^}]*\}\{[^}]*\}", "", core)
    core = re.sub(r"\\setlength\{[^}]*\}\{[^}]*\}", "", core)
    core = re.sub(r"\\vspace\*?\{[^}]*\}", "", core)
    core = re.sub(r"\\multicolumn\{\d+\}\{[^}]*\}", "", core)
    core = re.sub(r"\\(?:begin|end)\{(?:table|figure)\*?\}(?:\[[^\]]*\])?", "", core)
    core = re.sub(r"\\(?:begin|end)\{aligned\}", "", core)
    core = re.sub(r"\\allowbreak", "", core)
    core = re.sub(r"\\clearpage", "", core)
    return core


def check_g14_cross_variant_scientific_parity(tex_a_path: Path, tex_b_path: Path) -> List[AuditIssue]:
    """Verify `1col` and `2col` manuscripts have 100% identical citations, labels, and numbers without coupling layout."""
    issues: List[AuditIssue] = []
    raw_a = "\n".join(ln for _, ln in _strip_tex_comments(tex_a_path.read_text(encoding="utf-8", errors="ignore").splitlines()))
    raw_b = "\n".join(ln for _, ln in _strip_tex_comments(tex_b_path.read_text(encoding="utf-8", errors="ignore").splitlines()))

    core_a = _extract_scientific_core(raw_a)
    core_b = _extract_scientific_core(raw_b)

    # 1. Citation set parity
    cites_a = {c.strip() for m in re.finditer(r"\\cite\{([^}]+)\}", core_a) for c in m.group(1).split(",") if c.strip()}
    cites_b = {c.strip() for m in re.finditer(r"\\cite\{([^}]+)\}", core_b) for c in m.group(1).split(",") if c.strip()}
    if cites_a != cites_b:
        issues.append(
            AuditIssue(
                "G14_CROSS_VARIANT_PARITY",
                "FAIL",
                f"{tex_a_path.name} vs {tex_b_path.name}",
                f"Citation mismatch between 1col and 2col: only-in-1col={sorted(cites_a - cites_b)}, only-in-2col={sorted(cites_b - cites_a)}",
            )
        )

    # 2. Label set parity
    labels_a = set(re.findall(r"\\label\{([^}]+)\}", core_a))
    labels_b = set(re.findall(r"\\label\{([^}]+)\}", core_b))
    if labels_a != labels_b:
        issues.append(
            AuditIssue(
                "G14_CROSS_VARIANT_PARITY",
                "FAIL",
                f"{tex_a_path.name} vs {tex_b_path.name}",
                f"Label mismatch between 1col and 2col: only-in-1col={sorted(labels_a - labels_b)}, only-in-2col={sorted(labels_b - labels_a)}",
            )
        )

    # 3. Quantitative empirical number multiset parity
    nums_a = Counter(re.findall(r"\b\d+(?:,\d{3})*(?:\.\d+)?\b", core_a))
    nums_b = Counter(re.findall(r"\b\d+(?:,\d{3})*(?:\.\d+)?\b", core_b))
    if nums_a != nums_b:
        diff_a = list((nums_a - nums_b).items())[:8]
        diff_b = list((nums_b - nums_a).items())[:8]
        issues.append(
            AuditIssue(
                "G14_CROSS_VARIANT_PARITY",
                "FAIL",
                f"{tex_a_path.name} vs {tex_b_path.name}",
                f"Empirical numeric drift detected between 1col and 2col! Extra in `{tex_a_path.name}`={diff_a}, extra in `{tex_b_path.name}`={diff_b}",
            )
        )
    return issues


def run_audit(tex_path: Path, bib_path: Path, profile: str = "auto", verify_doi: bool = False) -> AuditReport:
    if not tex_path.is_file():
        rep = AuditReport(tex_path=str(tex_path), bib_path=str(bib_path), profile=profile)
        rep.issues.append(AuditIssue("G00_FILE_EXISTS", "FAIL", str(tex_path), "LaTeX manuscript file not found."))
        return rep

    raw_text = tex_path.read_text(encoding="utf-8", errors="ignore")
    tex_lines = _strip_tex_comments(raw_text.splitlines())
    uncommented_text = "\n".join(ln for _, ln in tex_lines)
    active_profile = _detect_layout_profile(uncommented_text, profile)
    report = AuditReport(tex_path=str(tex_path), bib_path=str(bib_path), profile=active_profile)

    check_g00_latex_syntax_and_braces(tex_lines, report.issues)
    check_g01_markdown_leak(tex_lines, report.issues)
    check_g02_image_integrity(uncommented_text, tex_lines, tex_path.parent, report.issues)
    check_g03_layout_profile_floats_and_equations(uncommented_text, active_profile, report.issues)
    check_g04_bibtex_and_bibitem_integrity(uncommented_text, bib_path, verify_doi, report.issues)
    check_g05_software_jargon(tex_lines, tex_path.parent, report.issues)
    check_g06_portable_paths(tex_lines, report.issues)
    check_g07_overclaims_and_scope(tex_lines, report.issues)
    check_g08_math_looming_formula(tex_lines, report.issues)
    check_g09_mot_sanity(tex_lines, report.issues)
    check_g10_title_abstract_budget(uncommented_text, report.issues)
    check_g11_ai_cliche_and_list_density(tex_lines, report.issues)
    check_g12_publishing_metadata(uncommented_text, report.issues)
    check_g13_gate_count_consistency(uncommented_text, report.issues)
    check_g15_empirical_data_consistency(uncommented_text, tex_path.parent, report.issues)
    return report


def _print_report(rep: AuditReport) -> None:
    prof_desc = "1-Column Springer Nature (`1col`)" if rep.profile == "1col" else "2-Column IEEE/Academic (`2col`)"
    print("=" * 86)
    print("MONOCLOTHOID-ADAS RESEARCH PAPER PRE-SUBMISSION AUDITOR (DECOUPLED 1COL / 2COL PROFILES)")
    print(f"  Manuscript     : {Path(rep.tex_path).name}")
    print(f"  Layout Profile : {prof_desc}")
    print(f"  BibTeX Source  : {Path(rep.bib_path).name}")
    print("=" * 86)

    fails = [i for i in rep.issues if i.severity == "FAIL"]
    warns = [i for i in rep.issues if i.severity == "WARN"]

    if fails:
        print(f"\n[HARD FAIL — {len(fails)} issue(s) MUST BE FIXED before submission]:")
        for idx, it in enumerate(fails, 1):
            print(f"  {idx:02d}. [{it.gate_id}] ({it.location}) {it.message}")
    else:
        print("\n[HARD FAIL — 0 issues] All deterministic layout, syntax, citation & data gates PASSED.")

    if warns:
        print(f"\n[WARNINGS — {len(warns)} editorial/style item(s) to review]:")
        for idx, it in enumerate(warns, 1):
            print(f"  {idx:02d}. [{it.gate_id}] ({it.location}) {it.message}")


def main(argv: Optional[List[str]] = None) -> int:
    repo_paper_dir = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser(description="MonoClothoid-ADAS Research Paper Layout-Aware Pre-Submission Auditor")
    ap.add_argument("--tex", type=str, default=str(repo_paper_dir / "sn-article.tex"), help="Target LaTeX file")
    ap.add_argument("--bib", type=str, default=str(repo_paper_dir / "sn-bibliography.bib"), help="Target BibTeX file")
    ap.add_argument("--profile", choices=["auto", "1col", "2col"], default="auto", help="Layout profile (`auto` detects from \\documentclass)")
    ap.add_argument("--compare-tex", type=str, default="", help="Optional second LaTeX variant to verify pure scientific parity (`G14`)")
    ap.add_argument("--audit-all", action="store_true", help="Audit both `sn-article.tex` (1col) and `standalone_article.tex` (2col) + cross-variant parity")
    ap.add_argument("--verify-doi", action="store_true", help="Verify BibTeX DOIs online via Crossref / DataCite API")
    ap.add_argument("--strict", action="store_true", help="Treat WARN items as exit code 1 as well")
    ap.add_argument("--json-out", type=str, default="", help="Optional JSON report output path")
    args = ap.parse_args(argv)

    bib_p = Path(args.bib)
    reports: List[AuditReport] = []
    parity_issues: List[AuditIssue] = []

    if args.audit_all:
        tex_1col = repo_paper_dir / "sn-article.tex"
        tex_1col_sa = repo_paper_dir / "standalone_1col.tex"
        tex_2col = repo_paper_dir / "standalone_article.tex"
        reports.append(run_audit(tex_1col, bib_p, profile="1col", verify_doi=bool(args.verify_doi)))
        if tex_1col_sa.is_file():
            reports.append(run_audit(tex_1col_sa, bib_p, profile="1col", verify_doi=False))
        reports.append(run_audit(tex_2col, bib_p, profile="2col", verify_doi=False))
        parity_issues = check_g14_cross_variant_scientific_parity(tex_1col, tex_2col)
        if tex_1col_sa.is_file():
            parity_issues.extend(check_g14_cross_variant_scientific_parity(tex_1col, tex_1col_sa))
    else:
        tex_p = Path(args.tex)
        reports.append(run_audit(tex_p, bib_p, profile=args.profile, verify_doi=bool(args.verify_doi)))
        if args.compare_tex:
            parity_issues = check_g14_cross_variant_scientific_parity(tex_p, Path(args.compare_tex))

    for rep in reports:
        _print_report(rep)
        print()

    if args.audit_all or args.compare_tex:
        print("=" * 86)
        if parity_issues:
            print(f"[G14_CROSS_VARIANT_PARITY — FAIL ({len(parity_issues)} drift issue(s))]:")
            for idx, it in enumerate(parity_issues, 1):
                print(f"  {idx:02d}. [{it.gate_id}] ({it.location}) {it.message}")
        else:
            print("[G14_CROSS_VARIANT_PARITY — PASS] 100% citation, label, and numeric parity across 1col & 2col!")
        print("=" * 86)

    total_fail = sum(r.fail_count for r in reports) + sum(1 for i in parity_issues if i.severity == "FAIL")
    total_warn = sum(r.warn_count for r in reports) + sum(1 for i in parity_issues if i.severity == "WARN")
    ok = (total_fail == 0) and (not args.strict or total_warn == 0)
    status_str = "PASS" if ok else "FAIL"
    print(f"=> OVERALL AUDIT VERDICT: {status_str} (FAIL={total_fail}, WARN={total_warn})")

    if args.json_out:
        out_p = Path(args.json_out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(
            json.dumps(
                {
                    "verdict": status_str,
                    "fail_count": total_fail,
                    "warn_count": total_warn,
                    "reports": [
                        {
                            "tex": r.tex_path,
                            "profile": r.profile,
                            "fail_count": r.fail_count,
                            "warn_count": r.warn_count,
                            "issues": [i.__dict__ for i in r.issues],
                        }
                        for r in reports
                    ],
                    "parity_issues": [i.__dict__ for i in parity_issues],
                },
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        print(f"=> Saved JSON report: {out_p}")

    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
