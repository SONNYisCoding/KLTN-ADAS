#!/usr/bin/env python3
"""
Standalone DOCX Exporter for Appendix F (KLTN-FA26AI50-ADAS).

Derived from scripts/export_fpt_thesis_docx.py as a dedicated copy for Review_Appendices:
- Omits the FPT Cover Page, group metadata front-matter, and Table of Contents so the
  output DOCX begins directly with Appendix F (ready to append after Appendix E).
- Preserves official Template_AIP491_CP_StudentsGuide.docx margins, OpenXML namespaces,
  OMML equations, Times New Roman 12pt justified typography, Heading 2/3/4 hierarchy
  matching Appendices A-E of FA26AI50_GFA26AI09.docx, #FFE8E1 shaded bordered tables,
  centered figures/captions, Source notes, Consolas 9pt code blocks, and page footer.
"""

from __future__ import annotations

import argparse
import copy
import os
import re
import subprocess
import tempfile
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Optional


NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "pic": "http://schemas.openxmlformats.org/drawingml/2006/picture",
    "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
    "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
    "w14": "http://schemas.microsoft.com/office/word/2010/wordml",
    "ct": "http://schemas.openxmlformats.org/package/2006/content-types",
    "pr": "http://schemas.openxmlformats.org/package/2006/relationships",
}

W = f"{{{NS['w']}}}"
R = f"{{{NS['r']}}}"
WP = f"{{{NS['wp']}}}"
A = f"{{{NS['a']}}}"
PR = f"{{{NS['pr']}}}"
CT = f"{{{NS['ct']}}}"

for _prefix, _uri in NS.items():
    if _prefix not in ("ct", "pr"):
        ET.register_namespace(_prefix, _uri)


HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent
DEFAULT_MD = HERE / "Appendix_F_KLTN_FA26AI50_ADAS.md"
DEFAULT_TEMPLATE = REPO_ROOT / "Review_3" / "Template_AIP491_CP_StudentsGuide.docx"
DEFAULT_OUT = HERE / "Appendix_F_KLTN_FA26AI50_ADAS.docx"


def _w_el(tag: str, attrib: Optional[Dict[str, str]] = None) -> ET.Element:
    return ET.Element(f"{W}{tag}", attrib or {})


def _prepare_body_markdown(md_text: str) -> str:
    """Convert <!-- pagebreak --> markers into OpenXML page breaks without stripping Appendix headers."""
    pb_block = '\n```{=openxml}\n<w:p><w:r><w:br w:type="page"/></w:r></w:p>\n```\n'
    return re.sub(r"<!--\s*pagebreak\s*-->", pb_block, md_text)


def _ensure_academic_styles(styles_xml_bytes: bytes) -> bytes:
    """Standardize Times New Roman academic fonts, Heading 1-4 hierarchy, captions, and code blocks."""
    root = ET.fromstring(styles_xml_bytes)

    def _set_fonts(rpr: ET.Element, font_name: str) -> None:
        rf = rpr.find(f"{W}rFonts")
        if rf is None:
            rf = _w_el("rFonts")
            rpr.insert(0, rf)
        for attr in list(rf.attrib.keys()):
            del rf.attrib[attr]
        rf.set(f"{W}ascii", font_name)
        rf.set(f"{W}hAnsi", font_name)
        rf.set(f"{W}eastAsia", font_name)
        rf.set(f"{W}cs", font_name)

    def _set_sz(rpr: ET.Element, half_pt: int) -> None:
        for tag in ("sz", "szCs"):
            el = rpr.find(f"{W}{tag}")
            if el is None:
                el = _w_el(tag)
                rpr.append(el)
            el.set(f"{W}val", str(half_pt))

    doc_def = root.find(f"{W}docDefaults")
    if doc_def is not None:
        rpr_def = doc_def.find(f"{W}rPrDefault/{W}rPr")
        if rpr_def is not None:
            _set_fonts(rpr_def, "Times New Roman")
            _set_sz(rpr_def, 24)
        ppr_def = doc_def.find(f"{W}pPrDefault/{W}pPr")
        if ppr_def is not None:
            sp = ppr_def.find(f"{W}spacing")
            if sp is None:
                sp = _w_el("spacing")
                ppr_def.append(sp)
            sp.set(f"{W}after", "120")
            sp.set(f"{W}line", "276")
            sp.set(f"{W}lineRule", "auto")

    # (font, sz_half_pt, color, bold, italic, jc, before, after, line)
    style_specs = {
        "Normal": ("Times New Roman", 24, None, False, False, "both", 0, 120, 276),
        "BodyText": ("Times New Roman", 24, None, False, False, "both", 0, 120, 276),
        "FirstParagraph": ("Times New Roman", 24, None, False, False, "both", 0, 120, 276),
        "Compact": ("Times New Roman", 24, None, False, False, "both", 0, 60, 276),
        "Heading1": ("Times New Roman", 32, "C00000", True, False, "left", 240, 120, 276),
        "Heading2": ("Times New Roman", 26, "000000", True, False, "left", 220, 100, 276),
        "Heading3": ("Times New Roman", 24, "000000", True, False, "left", 180, 80, 276),
        "Heading4": ("Times New Roman", 24, "000000", True, True, "left", 140, 60, 276),
        "ImageCaption": ("Times New Roman", 21, "222222", False, False, "center", 40, 120, 240),
        "Caption": ("Times New Roman", 21, "222222", False, False, "center", 40, 120, 240),
        "SourceCode": ("Consolas", 18, "1E293B", False, False, "left", 40, 40, 240),
        "VerbatimChar": ("Consolas", 20, "1E293B", False, False, None, None, None, None),
    }

    for st in root.findall(f"{W}style"):
        sid = st.attrib.get(f"{W}styleId", "")
        if sid not in style_specs:
            continue
        font, sz, color, bold, italic, jc, before, after, line = style_specs[sid]
        rpr = st.find(f"{W}rPr")
        if rpr is None:
            rpr = _w_el("rPr")
            st.append(rpr)
        _set_fonts(rpr, font)
        _set_sz(rpr, sz)
        if color is not None:
            c = rpr.find(f"{W}color")
            if c is None:
                c = _w_el("color")
                rpr.append(c)
            for attr in list(c.attrib.keys()):
                del c.attrib[attr]
            c.set(f"{W}val", color)
        if bold and rpr.find(f"{W}b") is None:
            rpr.append(_w_el("b"))
        if italic and rpr.find(f"{W}i") is None:
            rpr.append(_w_el("i"))

        if st.attrib.get(f"{W}type") == "paragraph" and jc is not None:
            ppr = st.find(f"{W}pPr")
            if ppr is None:
                ppr = _w_el("pPr")
                st.append(ppr)
            jc_el = ppr.find(f"{W}jc")
            if jc_el is None:
                jc_el = _w_el("jc")
                ppr.append(jc_el)
            jc_el.set(f"{W}val", jc)
            sp = ppr.find(f"{W}spacing")
            if sp is None:
                sp = _w_el("spacing")
                ppr.append(sp)
            sp.set(f"{W}before", str(before))
            sp.set(f"{W}after", str(after))
            sp.set(f"{W}line", str(line))
            sp.set(f"{W}lineRule", "auto")
            if sid.startswith("Heading") and ppr.find(f"{W}keepNext") is None:
                ppr.append(_w_el("keepNext"))

    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def _style_body_table(tbl: ET.Element) -> None:
    """Apply FPT template table styling: black borders, #FFE8E1 header shading, 9.5pt font, repeat header."""
    tbl_pr = tbl.find(f"{W}tblPr")
    if tbl_pr is None:
        tbl_pr = _w_el("tblPr")
        tbl.insert(0, tbl_pr)

    tbl_w = tbl_pr.find(f"{W}tblW")
    if tbl_w is None:
        tbl_w = _w_el("tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(f"{W}w", "5000")
    tbl_w.set(f"{W}type", "pct")

    jc = tbl_pr.find(f"{W}jc")
    if jc is None:
        jc = _w_el("jc")
        tbl_pr.append(jc)
    jc.set(f"{W}val", "center")

    old_b = tbl_pr.find(f"{W}tblBorders")
    if old_b is not None:
        tbl_pr.remove(old_b)
    borders = _w_el("tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        borders.append(_w_el(side, {f"{W}val": "single", f"{W}sz": "4", f"{W}space": "0", f"{W}color": "000000"}))
    tbl_pr.append(borders)

    old_cm = tbl_pr.find(f"{W}tblCellMar")
    if old_cm is not None:
        tbl_pr.remove(old_cm)
    cm = _w_el("tblCellMar")
    for side, val in (("top", "60"), ("bottom", "60"), ("left", "90"), ("right", "90")):
        cm.append(_w_el(side, {f"{W}w": val, f"{W}type": "dxa"}))
    tbl_pr.append(cm)

    rows = tbl.findall(f"{W}tr")
    for r_idx, tr in enumerate(rows):
        tr_pr = tr.find(f"{W}trPr")
        if tr_pr is None:
            tr_pr = _w_el("trPr")
            tr.insert(0, tr_pr)
        if tr_pr.find(f"{W}cantSplit") is None:
            tr_pr.append(_w_el("cantSplit"))
        if r_idx == 0 and tr_pr.find(f"{W}tblHeader") is None:
            tr_pr.append(_w_el("tblHeader"))

        for tc in tr.findall(f"{W}tc"):
            tc_pr = tc.find(f"{W}tcPr")
            if tc_pr is None:
                tc_pr = _w_el("tcPr")
                tc.insert(0, tc_pr)
            va = tc_pr.find(f"{W}vAlign")
            if va is None:
                va = _w_el("vAlign")
                tc_pr.append(va)
            va.set(f"{W}val", "center")

            if r_idx == 0:
                old_shd = tc_pr.find(f"{W}shd")
                if old_shd is not None:
                    tc_pr.remove(old_shd)
                tc_pr.append(_w_el("shd", {f"{W}val": "clear", f"{W}color": "auto", f"{W}fill": "FFE8E1"}))

            for p in tc.findall(f"{W}p"):
                ppr = p.find(f"{W}pPr")
                if ppr is None:
                    ppr = _w_el("pPr")
                    p.insert(0, ppr)
                sp = ppr.find(f"{W}spacing")
                if sp is None:
                    sp = _w_el("spacing")
                    ppr.append(sp)
                sp.set(f"{W}before", "20")
                sp.set(f"{W}after", "20")
                sp.set(f"{W}line", "240")
                sp.set(f"{W}lineRule", "auto")
                if r_idx == 0:
                    jc_p = ppr.find(f"{W}jc")
                    if jc_p is None:
                        jc_p = _w_el("jc")
                        ppr.append(jc_p)
                    jc_p.set(f"{W}val", "center")

                for r in p.findall(f"{W}r"):
                    rpr = r.find(f"{W}rPr")
                    if rpr is None:
                        rpr = _w_el("rPr")
                        r.insert(0, rpr)
                    rf = rpr.find(f"{W}rFonts")
                    if rf is None:
                        rf = _w_el("rFonts")
                        rpr.insert(0, rf)
                    if rf.attrib.get(f"{W}ascii") != "Consolas":
                        rf.set(f"{W}ascii", "Times New Roman")
                        rf.set(f"{W}hAnsi", "Times New Roman")
                        rf.set(f"{W}cs", "Times New Roman")
                    for tag in ("sz", "szCs"):
                        el = rpr.find(f"{W}{tag}")
                        if el is None:
                            el = _w_el(tag)
                            rpr.append(el)
                        el.set(f"{W}val", "19")  # 9.5pt
                    if r_idx == 0 and rpr.find(f"{W}b") is None:
                        rpr.append(_w_el("b"))


def _style_body_elements(elements: List[ET.Element]) -> None:
    """Format tables, center figures/captions (Figure F.x.y.), keep Table F.x.y. with table, and style Source notes."""
    max_cx = int(6.1 * 914400)  # 6.1 inches within A4 margins

    for el in elements:
        if el.tag == f"{W}tbl":
            _style_body_table(el)
            continue
        if el.tag != f"{W}p":
            continue

        txt = "".join(t.text or "" for t in el.findall(f".//{W}t")).strip()
        has_drawing = el.find(f".//{W}drawing") is not None
        ppr = el.find(f"{W}pPr")
        pstyle = ppr.find(f"{W}pStyle") if ppr is not None else None
        sid = pstyle.attrib.get(f"{W}val", "") if pstyle is not None else ""

        if has_drawing:
            if ppr is None:
                ppr = _w_el("pPr")
                el.insert(0, ppr)
            jc = ppr.find(f"{W}jc")
            if jc is None:
                jc = _w_el("jc")
                ppr.append(jc)
            jc.set(f"{W}val", "center")
            if ppr.find(f"{W}keepNext") is None:
                ppr.append(_w_el("keepNext"))
            sp = ppr.find(f"{W}spacing")
            if sp is None:
                sp = _w_el("spacing")
                ppr.append(sp)
            sp.set(f"{W}before", "120")
            sp.set(f"{W}after", "60")

            for ext in el.findall(f".//{WP}extent"):
                cx = int(ext.attrib.get("cx", "0"))
                cy = int(ext.attrib.get("cy", "0"))
                if cx > max_cx and cx > 0:
                    scale = max_cx / cx
                    new_cx = max_cx
                    new_cy = int(cy * scale)
                    ext.set("cx", str(new_cx))
                    ext.set("cy", str(new_cy))
                    for a_ext in el.findall(f".//{A}ext"):
                        if a_ext.attrib.get("cx") == str(cx):
                            a_ext.set("cx", str(new_cx))
                            a_ext.set("cy", str(new_cy))
            continue

        is_list_item = ppr is not None and ppr.find(f"{W}numPr") is not None

        # Center Figure F.x.y. / Figure x.y: captions
        if (not is_list_item) and re.match(r"^(Figure|Hình)\s+[A-Z0-9]+(\.[A-Z0-9]+)*\s*[.:]", txt):
            if ppr is None:
                ppr = _w_el("pPr")
                el.insert(0, ppr)
            jc = ppr.find(f"{W}jc")
            if jc is None:
                jc = _w_el("jc")
                ppr.append(jc)
            jc.set(f"{W}val", "center")
            sp = ppr.find(f"{W}spacing")
            if sp is None:
                sp = _w_el("spacing")
                ppr.append(sp)
            sp.set(f"{W}before", "40")
            sp.set(f"{W}after", "80")
            for r in el.findall(f"{W}r"):
                rpr = r.find(f"{W}rPr")
                if rpr is None:
                    rpr = _w_el("rPr")
                    r.insert(0, rpr)
                for tag in ("sz", "szCs"):
                    s = rpr.find(f"{W}{tag}")
                    if s is None:
                        s = _w_el(tag)
                        rpr.append(s)
                    s.set(f"{W}val", "21")  # 10.5pt

        # Keep Table F.x.y. title attached to the following table
        elif (not is_list_item) and re.match(r"^(Table|Bảng)\s+[A-Z0-9]+(\.[A-Z0-9]+)*\s*[.:]", txt):
            if ppr is None:
                ppr = _w_el("pPr")
                el.insert(0, ppr)
            if ppr.find(f"{W}keepNext") is None:
                ppr.append(_w_el("keepNext"))
            jc = ppr.find(f"{W}jc")
            if jc is None:
                jc = _w_el("jc")
                ppr.append(jc)
            jc.set(f"{W}val", "left")
            sp = ppr.find(f"{W}spacing")
            if sp is None:
                sp = _w_el("spacing")
                ppr.append(sp)
            sp.set(f"{W}before", "160")
            sp.set(f"{W}after", "60")

        # Format Source: notes below tables and figures cleanly in 10.5pt
        elif (not is_list_item) and re.match(r"^Source:\s+", txt):
            if ppr is None:
                ppr = _w_el("pPr")
                el.insert(0, ppr)
            sp = ppr.find(f"{W}spacing")
            if sp is None:
                sp = _w_el("spacing")
                ppr.append(sp)
            sp.set(f"{W}before", "40")
            sp.set(f"{W}after", "160")
            for r in el.findall(f"{W}r"):
                rpr = r.find(f"{W}rPr")
                if rpr is None:
                    rpr = _w_el("rPr")
                    r.insert(0, rpr)
                for tag in ("sz", "szCs"):
                    s = rpr.find(f"{W}{tag}")
                    if s is None:
                        s = _w_el(tag)
                        rpr.append(s)
                    s.set(f"{W}val", "21")  # 10.5pt

        # Format SourceCode blocks: Consolas 9pt, soft #F5F7FA background, spellcheck off
        elif sid == "SourceCode":
            if ppr is None:
                ppr = _w_el("pPr")
                el.insert(0, ppr)
            jc = ppr.find(f"{W}jc")
            if jc is None:
                jc = _w_el("jc")
                ppr.append(jc)
            jc.set(f"{W}val", "left")
            sp = ppr.find(f"{W}spacing")
            if sp is None:
                sp = _w_el("spacing")
                ppr.append(sp)
            sp.set(f"{W}before", "20")
            sp.set(f"{W}after", "20")
            sp.set(f"{W}line", "240")
            sp.set(f"{W}lineRule", "auto")
            if ppr.find(f"{W}shd") is None:
                ppr.append(_w_el("shd", {f"{W}val": "clear", f"{W}color": "auto", f"{W}fill": "F5F7FA"}))
            for r in el.findall(f"{W}r"):
                rpr = r.find(f"{W}rPr")
                if rpr is None:
                    rpr = _w_el("rPr")
                    r.insert(0, rpr)
                rf = rpr.find(f"{W}rFonts")
                if rf is None:
                    rf = _w_el("rFonts")
                    rpr.insert(0, rf)
                for attr in list(rf.attrib.keys()):
                    del rf.attrib[attr]
                rf.set(f"{W}ascii", "Consolas")
                rf.set(f"{W}hAnsi", "Consolas")
                rf.set(f"{W}cs", "Consolas")
                for tag in ("sz", "szCs"):
                    s = rpr.find(f"{W}{tag}")
                    if s is None:
                        s = _w_el(tag)
                        rpr.append(s)
                    s.set(f"{W}val", "18")  # 9pt
                if rpr.find(f"{W}noProof") is None:
                    rpr.append(_w_el("noProof"))


def _remap_body_rids(elements: List[ET.Element], rid_map: Dict[str, str]) -> None:
    """Remap all r:embed / r:id / r:link attributes inside injected body XML elements."""
    for el in elements:
        for node in el.iter():
            for attr in (f"{R}embed", f"{R}id", f"{R}link"):
                val = node.attrib.get(attr)
                if val and val in rid_map:
                    node.set(attr, rid_map[val])


def _build_footer_xml() -> bytes:
    """Build centered Times New Roman 10pt page number footer."""
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        '<w:p><w:pPr><w:jc w:val="center"/></w:pPr>'
        '<w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
        '<w:sz w:val="20"/><w:szCs w:val="20"/></w:rPr><w:fldChar w:fldCharType="begin"/></w:r>'
        '<w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
        '<w:sz w:val="20"/><w:szCs w:val="20"/></w:rPr><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>'
        '<w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
        '<w:sz w:val="20"/><w:szCs w:val="20"/></w:rPr><w:fldChar w:fldCharType="separate"/></w:r>'
        '<w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
        '<w:sz w:val="20"/><w:szCs w:val="20"/></w:rPr><w:t>1</w:t></w:r>'
        '<w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
        '<w:sz w:val="20"/><w:szCs w:val="20"/></w:rPr><w:fldChar w:fldCharType="end"/></w:r>'
        '</w:p></w:ftr>'
    ).encode("utf-8")


def _register_all_namespaces_from_xml(xml_bytes: bytes) -> None:
    """Parse and register every xmlns:prefix declaration on the root element."""
    text = xml_bytes.decode("utf-8", errors="ignore")
    m = re.search(r"<(?!\?)[^>]+>", text)
    if not m:
        return
    for prefix, uri in re.findall(r'xmlns:([A-Za-z0-9_.-]+)="([^"]+)"', m.group(0)):
        ET.register_namespace(prefix, uri)


def _serialize_preserving_root_xmlns(root: ET.Element, orig_xml_bytes: bytes) -> bytes:
    """Serialize ElementTree root while restoring all original xmlns:* declarations required by mc:Ignorable."""
    out_str = ET.tostring(root, encoding="unicode")
    orig_text = orig_xml_bytes.decode("utf-8", errors="ignore")
    orig_m = re.search(r"<(?!\?)[^>]+>", orig_text)
    out_m = re.search(r"<(?!\?)[^>]+>", out_str)
    if orig_m and out_m:
        orig_tag = orig_m.group(0)
        out_tag = out_m.group(0)
        present_prefixes = set(re.findall(r"xmlns:([A-Za-z0-9_.-]+)=", out_tag))
        missing = []
        for prefix, uri in re.findall(r'xmlns:([A-Za-z0-9_.-]+)="([^"]+)"', orig_tag):
            if prefix not in present_prefixes:
                missing.append(f' xmlns:{prefix}="{uri}"')
        if missing:
            space_idx = out_tag.find(" ")
            if space_idx != -1:
                patched_tag = out_tag[:space_idx] + "".join(missing) + out_tag[space_idx:]
            else:
                patched_tag = out_tag[:-1] + "".join(missing) + ">"
            out_str = out_str[: out_m.start()] + patched_tag + out_str[out_m.end() :]
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n' + out_str).encode("utf-8")


def _append_before_closing_tag(xml_bytes: bytes, closing_tag: str, snippets: List[str]) -> bytes:
    """Safely insert XML elements before a root closing tag without touching default xmlns."""
    text = xml_bytes.decode("utf-8")
    idx = text.rfind(closing_tag)
    if idx == -1:
        raise ValueError(f"Closing tag {closing_tag} not found")
    return (text[:idx] + "".join(snippets) + text[idx:]).encode("utf-8")


def export_appendix_f_docx(md_path: Path, template_path: Path, out_path: Path) -> None:
    if not md_path.is_file():
        raise FileNotFoundError(f"Markdown file not found: {md_path}")
    if not template_path.is_file():
        raise FileNotFoundError(f"Reference DOCX template not found: {template_path}")

    md_dir = md_path.parent
    md_text = md_path.read_text(encoding="utf-8")
    body_md = _prepare_body_markdown(md_text)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        body_md_file = tmp / "appendix_f_body.md"
        body_docx_file = tmp / "appendix_f_body.docx"
        body_md_file.write_text(body_md, encoding="utf-8")

        pandoc_cmd = [
            "pandoc",
            str(body_md_file),
            "-f",
            "markdown+pipe_tables+tex_math_dollars+raw_attribute+fenced_code_blocks+backtick_code_blocks+strikeout+task_lists",
            "-t",
            "docx",
            f"--reference-doc={template_path.resolve()}",
            "-o",
            str(body_docx_file),
        ]
        res = subprocess.run(pandoc_cmd, cwd=str(md_dir), capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Pandoc failed ({res.returncode}): {res.stderr}")

        with zipfile.ZipFile(template_path, "r") as z_tpl, zipfile.ZipFile(body_docx_file, "r") as z_body:
            for part_name in ("word/document.xml", "word/styles.xml", "word/settings.xml"):
                if part_name in z_tpl.namelist():
                    _register_all_namespaces_from_xml(z_tpl.read(part_name))
                if part_name in z_body.namelist():
                    _register_all_namespaces_from_xml(z_body.read(part_name))

            tpl_doc = ET.fromstring(z_tpl.read("word/document.xml"))
            tpl_body = tpl_doc.find(f"{W}body")
            tpl_sect_pr = copy.deepcopy(tpl_body.find(f"{W}sectPr"))

            body_doc = ET.fromstring(z_body.read("word/document.xml"))
            body_el = body_doc.find(f"{W}body")
            body_children = [copy.deepcopy(c) for c in list(body_el) if c.tag != f"{W}sectPr"]

            tpl_rels_bytes = re.sub(
                rb'<Relationship\b[^>]*Type="[^"]*/relationships/image"[^>]*/>',
                b"",
                z_tpl.read("word/_rels/document.xml.rels"),
            )
            tpl_rels = ET.fromstring(tpl_rels_bytes)
            body_rels = ET.fromstring(z_body.read("word/_rels/document.xml.rels"))

            existing_rids = {rel.attrib["Id"] for rel in tpl_rels}
            rid_map: Dict[str, str] = {}
            extra_media: Dict[str, bytes] = {}
            new_rel_snippets: List[str] = []
            next_idx = 500

            for rel in body_rels:
                rtype = rel.attrib.get("Type", "")
                old_id = rel.attrib.get("Id", "")
                target = rel.attrib.get("Target", "")
                tmode = rel.attrib.get("TargetMode", "")
                if "/image" in rtype or "/hyperlink" in rtype:
                    new_id = f"rIdAppF{next_idx}"
                    next_idx += 1
                    while new_id in existing_rids:
                        new_id = f"rIdAppF{next_idx}"
                        next_idx += 1
                    existing_rids.add(new_id)
                    rid_map[old_id] = new_id

                    final_target = target
                    if "/image" in rtype:
                        media_src = f"word/{target}" if not target.startswith("word/") else target
                        base = os.path.basename(target)
                        new_media_name = f"appf_{next_idx}_{base}"
                        final_target = f"media/{new_media_name}"
                        extra_media[f"word/media/{new_media_name}"] = z_body.read(media_src)

                    safe_target = final_target.replace("&", "&amp;").replace('"', "&quot;")
                    mode_attr = f' TargetMode="{tmode}"' if tmode else ""
                    new_rel_snippets.append(
                        f'<Relationship Id="{new_id}" Type="{rtype}" Target="{safe_target}"{mode_attr}/>'
                    )

            ftr_rid = "rIdFooterAppF"
            new_rel_snippets.append(
                f'<Relationship Id="{ftr_rid}" '
                'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" '
                'Target="footer1.xml"/>'
            )

            # Attach centered page-number footer on all pages (no cover page -> remove titlePg if present)
            if tpl_sect_pr is not None:
                for old_fr in list(tpl_sect_pr.findall(f"{W}footerReference")):
                    tpl_sect_pr.remove(old_fr)
                for old_tp in list(tpl_sect_pr.findall(f"{W}titlePg")):
                    tpl_sect_pr.remove(old_tp)
                tpl_sect_pr.insert(0, _w_el("footerReference", {f"{W}type": "default", f"{R}id": ftr_rid}))

            _remap_body_rids(body_children, rid_map)
            _style_body_elements(body_children)

            docpr_id = 100
            for el in body_children:
                for dpr in el.findall(f".//{WP}docPr"):
                    dpr.set("id", str(docpr_id))
                    docpr_id += 1

            # Assemble clean Appendix-F-only document body (no Cover Page, no front TOC)
            for child in list(tpl_body):
                tpl_body.remove(child)
            for el in body_children:
                tpl_body.append(el)
            if tpl_sect_pr is not None:
                tpl_body.append(tpl_sect_pr)

            ct_bytes = z_tpl.read("[Content_Types].xml")
            ct_root = ET.fromstring(ct_bytes)
            existing_exts = {el.attrib.get("Extension", "").lower() for el in ct_root.findall(f"{CT}Default")}
            ct_snippets: List[str] = []
            for ext, ctype in (("jpg", "image/jpeg"), ("jpeg", "image/jpeg"), ("png", "image/png")):
                if ext not in existing_exts:
                    ct_snippets.append(f'<Default Extension="{ext}" ContentType="{ctype}"/>')
            existing_ov = {el.attrib.get("PartName", "") for el in ct_root.findall(f"{CT}Override")}
            if "/word/footer1.xml" not in existing_ov:
                ct_snippets.append(
                    '<Override PartName="/word/footer1.xml" '
                    'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
                )

            settings_root = ET.fromstring(z_tpl.read("word/settings.xml"))
            if settings_root.find(f"{W}updateFields") is None:
                settings_root.append(_w_el("updateFields", {f"{W}val": "true"}))

            orig_doc_bytes = z_tpl.read("word/document.xml")
            orig_styles_bytes = z_tpl.read("word/styles.xml")
            orig_settings_bytes = z_tpl.read("word/settings.xml")

            new_styles = _serialize_preserving_root_xmlns(
                ET.fromstring(_ensure_academic_styles(orig_styles_bytes)), orig_styles_bytes
            )
            new_doc_xml = _serialize_preserving_root_xmlns(tpl_doc, orig_doc_bytes)
            new_rels_xml = _append_before_closing_tag(tpl_rels_bytes, "</Relationships>", new_rel_snippets)
            new_ct_xml = _append_before_closing_tag(ct_bytes, "</Types>", ct_snippets)
            new_settings_xml = _serialize_preserving_root_xmlns(settings_root, orig_settings_bytes)
            body_numbering = z_body.read("word/numbering.xml") if "word/numbering.xml" in z_body.namelist() else None

            out_path.parent.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as z_out:
                for item in z_tpl.infolist():
                    name = item.filename
                    if name == "word/document.xml":
                        z_out.writestr(name, new_doc_xml)
                    elif name == "word/_rels/document.xml.rels":
                        z_out.writestr(name, new_rels_xml)
                    elif name == "word/styles.xml":
                        z_out.writestr(name, new_styles)
                    elif name == "[Content_Types].xml":
                        z_out.writestr(name, new_ct_xml)
                    elif name == "word/settings.xml":
                        z_out.writestr(name, new_settings_xml)
                    elif name == "word/numbering.xml" and body_numbering is not None:
                        z_out.writestr(name, body_numbering)
                    elif name.startswith("word/media/"):
                        # Omit unused cover-page template logos from standalone Appendix F archive
                        continue
                    else:
                        z_out.writestr(name, z_tpl.read(name))
                z_out.writestr("word/footer1.xml", _build_footer_xml())
                for m_name, m_bytes in extra_media.items():
                    z_out.writestr(m_name, m_bytes)


def main() -> None:
    parser = argparse.ArgumentParser(description="Export standalone Appendix F Markdown to FPT-styled DOCX.")
    parser.add_argument("--md", default=str(DEFAULT_MD), help="Input Appendix F Markdown path")
    parser.add_argument("--template", default=str(DEFAULT_TEMPLATE), help="Official FPT reference template DOCX")
    parser.add_argument("--out", default=str(DEFAULT_OUT), help="Output Appendix F DOCX path")
    args = parser.parse_args()

    export_appendix_f_docx(
        md_path=Path(args.md),
        template_path=Path(args.template),
        out_path=Path(args.out),
    )
    print(f"[DONE] Exported standalone Appendix F DOCX: {args.out}")


if __name__ == "__main__":
    main()
