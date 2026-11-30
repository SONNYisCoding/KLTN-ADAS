#!/usr/bin/env python3
"""
Export KLTN-ADAS Markdown Thesis to FPT University Capstone DOCX.

Preserves 100% of the official Template_AIP491_CP_StudentsGuide.docx front-matter
XML layout (FPT logo, blue title divider rule, bordered group metadata table,
native Word dynamic Table of Contents with dot leaders), injects the Pandoc-compiled
body with native Word OMML equations and hard page breaks, enforces academic
typography (Times New Roman 12pt justified, FPT #C00000 Heading 1, #FFE8E1 shaded
bordered tables, centered figures/captions, page numbers with suppressed cover page),
and updates TOC page numbers via Microsoft Word COM when available.
"""

from __future__ import annotations

import argparse
import copy
import os
import re
import shutil
import subprocess
import tempfile
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Optional, Tuple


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

for prefix, uri in NS.items():
    if prefix not in ("ct", "pr"):
        ET.register_namespace(prefix, uri)


def _w_el(tag: str, attrib: Optional[Dict[str, str]] = None) -> ET.Element:
    return ET.Element(f"{W}{tag}", attrib or {})


def _set_cell_lines(tc: ET.Element, lines: List[str], align: str = "left", bold: bool = False, size_half_pt: int = 22) -> None:
    """Replace paragraphs inside a table cell while preserving tcPr."""
    tc_pr = tc.find(f"{W}tcPr")
    for child in list(tc):
        if child is not tc_pr:
            tc.remove(child)
    for line in lines:
        p = _w_el("p")
        p_pr = _w_el("pPr")
        p_pr.append(_w_el("jc", {f"{W}val": align}))
        p_pr.append(_w_el("spacing", {f"{W}before": "40", f"{W}after": "40", f"{W}line": "240", f"{W}lineRule": "auto"}))
        p.append(p_pr)
        r = _w_el("r")
        r_pr = _w_el("rPr")
        r_pr.append(_w_el("rFonts", {f"{W}ascii": "Times New Roman", f"{W}hAnsi": "Times New Roman", f"{W}cs": "Times New Roman"}))
        if bold:
            r_pr.append(_w_el("b"))
        r_pr.append(_w_el("sz", {f"{W}val": str(size_half_pt)}))
        r_pr.append(_w_el("szCs", {f"{W}val": str(size_half_pt)}))
        r.append(r_pr)
        t = _w_el("t")
        if line.startswith(" ") or line.endswith(" "):
            t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        t.text = line
        r.append(t)
        p.append(r)
        tc.append(p)


def _replace_para_text_keep_style(p: ET.Element, new_text: str) -> None:
    """Replace all text runs in a paragraph while keeping the first run's formatting."""
    runs = p.findall(f"{W}r")
    first_rpr = copy.deepcopy(runs[0].find(f"{W}rPr")) if runs and runs[0].find(f"{W}rPr") is not None else None
    for child in list(p):
        if child.tag in (f"{W}r", f"{W}proofErr", f"{W}bookmarkStart", f"{W}bookmarkEnd"):
            p.remove(child)
    r = _w_el("r")
    if first_rpr is not None:
        r.append(first_rpr)
    t = _w_el("t")
    t.text = new_text
    r.append(t)
    p.append(r)


def _populate_cover_and_toc(body_children: List[ET.Element], lang: str) -> List[ET.Element]:
    """Keep elements 0..11 of Template_AIP491_CP_StudentsGuide.docx and fill FA26AI50 metadata."""
    front = [copy.deepcopy(el) for el in body_children[:12]]

    is_vn = lang.lower() == "vi"
    title_doc = "Báo cáo Đồ án Tốt nghiệp (Bản đối chiếu Tiếng Việt)" if is_vn else "Capstone Project Document"
    project_name = (
        "Hệ thống hỗ trợ lái xe thời gian thực dựa trên thị giác máy tính: nhận diện làn đường, vật cản và cảnh báo va chạm"
        if is_vn
        else "Real-time Vision-Based Lane Detection, Object Detection, and Collision Warning System for Driver Assistance"
    )
    group_name = "FA26AI50 — Nhóm Only-Vision Real-Time ADAS" if is_vn else "FA26AI50 — Only-Vision Real-Time ADAS Team"
    members = (
        [
            "Nguyễn Trần Minh Quân — SE194342 (Nhóm trưởng)",
            "Nguyễn Minh Triết — SE194257 (Thành viên)",
            "Đỗ Khang — SE196305 (Thành viên)",
        ]
        if is_vn
        else [
            "Nguyễn Trần Minh Quân — SE194342 (Team Leader)",
            "Nguyễn Minh Triết — SE194257 (Member)",
            "Đỗ Khang — SE196305 (Member)",
        ]
    )
    sup1_label = "Giảng viên hướng dẫn 1" if is_vn else "Supervisor 1"
    sup2_label = "Giảng viên hướng dẫn 2" if is_vn else "Supervisor 2"
    mem_label = "Thành viên nhóm" if is_vn else "Group Members"
    code_label = "Mã đồ án tốt nghiệp" if is_vn else "Capstone Project Code"
    sup1_val = "Thầy Nguyễn Xuân Huy (Huynx23@fe.edu.vn)" if is_vn else "Mr. Nguyễn Xuân Huy (Huynx23@fe.edu.vn)"
    sup2_val = "Thầy Nguyễn Quốc Trung (trungnq46@fe.edu.vn)" if is_vn else "Mr. Nguyễn Quốc Trung (trungnq46@fe.edu.vn)"
    date_str = "- TP. Hồ Chí Minh, 12/2026 -" if is_vn else "- HoChiMinh, 12/2026 -"

    # Element 01: Top header table (Logo + MINISTRY OF EDUCATION AND TRAINING) — prevent awkward line wrap
    tbl_hdr = front[1]
    for tc in tbl_hdr.findall(f".//{W}tc"):
        txt_tc = "".join(t.text or "" for t in tc.findall(f".//{W}t")).strip()
        if "MINISTRY" in txt_tc.upper():
            hdr_text = "BỘ GIÁO DỤC VÀ ĐÀO TẠO" if is_vn else "MINISTRY OF EDUCATION AND TRAINING"
            _set_cell_lines(tc, [hdr_text], align="center", bold=True, size_half_pt=24)  # 12pt single line

    # Element 04: Title table (FPT UNIVERSITY / Capstone Project Document / blue rule / [Project name])
    tbl_title = front[4]
    rows_t = tbl_title.findall(f"{W}tr")
    if len(rows_t) >= 3:
        if is_vn:
            p0 = rows_t[0].find(f".//{W}p")
            if p0 is not None:
                _replace_para_text_keep_style(p0, "TRƯỜNG ĐẠI HỌC FPT")
        p1 = rows_t[1].find(f".//{W}p")
        if p1 is not None:
            _replace_para_text_keep_style(p1, title_doc)
            # Fit Capstone Project Document cleanly on 1 line (22pt EN / 18pt VN)
            target_sz = "36" if is_vn else "44"
            for r in p1.findall(f"{W}r"):
                rpr = r.find(f"{W}rPr")
                if rpr is None:
                    rpr = _w_el("rPr")
                    r.insert(0, rpr)
                for tag in ("sz", "szCs"):
                    el = rpr.find(f"{W}{tag}")
                    if el is None:
                        el = _w_el(tag)
                        rpr.append(el)
                    el.set(f"{W}val", target_sz)
        p2 = rows_t[2].find(f".//{W}p")
        if p2 is not None:
            _replace_para_text_keep_style(p2, project_name)

    # Element 06: Group metadata table with native black borders
    tbl_meta = front[6]
    rows_m = tbl_meta.findall(f"{W}tr")
    if len(rows_m) >= 5:
        _set_cell_lines(rows_m[0].findall(f"{W}tc")[0], [group_name], align="center", bold=True, size_half_pt=26)
        _set_cell_lines(rows_m[1].findall(f"{W}tc")[0], [mem_label], align="right", bold=True, size_half_pt=22)
        _set_cell_lines(rows_m[1].findall(f"{W}tc")[1], members, align="left", bold=False, size_half_pt=22)
        _set_cell_lines(rows_m[2].findall(f"{W}tc")[0], [sup1_label], align="right", bold=True, size_half_pt=22)
        _set_cell_lines(rows_m[2].findall(f"{W}tc")[1], [sup1_val], align="left", bold=False, size_half_pt=22)
        _set_cell_lines(rows_m[3].findall(f"{W}tc")[0], [sup2_label], align="right", bold=True, size_half_pt=22)
        _set_cell_lines(rows_m[3].findall(f"{W}tc")[1], [sup2_val], align="left", bold=False, size_half_pt=22)
        _set_cell_lines(rows_m[4].findall(f"{W}tc")[0], [code_label], align="right", bold=True, size_half_pt=22)
        _set_cell_lines(rows_m[4].findall(f"{W}tc")[1], ["FA26AI50"], align="left", bold=False, size_half_pt=22)

    # Element 09: Location & date line
    _replace_para_text_keep_style(front[9], date_str)

    # Insert hard page break between Cover Page and Table of Contents
    pb_cover = _w_el("p")
    r_pb = _w_el("r")
    r_pb.append(_w_el("br", {f"{W}type": "page"}))
    pb_cover.append(r_pb)
    front.insert(10, pb_cover)

    # Element 12 (was 11): Native Word <w:sdt> Dynamic Table of Contents
    sdt_toc = front[-1]
    if is_vn:
        for p in sdt_toc.findall(f".//{W}p"):
            ps = p.find(f"{W}pPr/{W}pStyle")
            if ps is not None and ps.attrib.get(f"{W}val") == "TOCHeading":
                _replace_para_text_keep_style(p, "Mục lục")
                break

    # Mark TOC field dirty so Word refreshes it on open even without COM
    for fld in sdt_toc.findall(f".//{W}fldChar"):
        if fld.attrib.get(f"{W}fldCharType") == "begin":
            fld.set(f"{W}dirty", "true")

    # Add hard page break after TOC before Abstract/Acknowledgement
    pb_after_toc = _w_el("p")
    r_pb2 = _w_el("r")
    r_pb2.append(_w_el("br", {f"{W}type": "page"}))
    pb_after_toc.append(r_pb2)
    front.append(pb_after_toc)

    return front


def _prepare_body_markdown(md_text: str) -> str:
    """Strip manual cover/TOC from markdown and convert <!-- pagebreak --> to OpenXML page breaks."""
    # Find start of Abstract / Tóm tắt
    m = re.search(r"^#\s+(Abstract|Tóm tắt\b)", md_text, flags=re.MULTILINE)
    if m:
        body_md = md_text[m.start():]
    else:
        body_md = md_text

    pb_block = "\n```{=openxml}\n<w:p><w:r><w:br w:type=\"page\"/></w:r></w:p>\n```\n"
    body_md = re.sub(r"<!--\s*pagebreak\s*-->", pb_block, body_md)
    return body_md


def _ensure_academic_styles(styles_xml_bytes: bytes) -> bytes:
    """Standardize Times New Roman academic fonts, sizes, spacing, and FPT #C00000 Heading 1."""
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

    # Update docDefaults to Times New Roman 12pt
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

    style_specs = {
        "Normal": ("Times New Roman", 24, None, False, "both", 0, 120, 276),
        "BodyText": ("Times New Roman", 24, None, False, "both", 0, 120, 276),
        "FirstParagraph": ("Times New Roman", 24, None, False, "both", 0, 120, 276),
        "Compact": ("Times New Roman", 24, None, False, "both", 0, 60, 276),
        "Heading1": ("Times New Roman", 32, "C00000", True, "left", 240, 120, 276),
        "Heading2": ("Times New Roman", 26, "000000", True, "left", 200, 80, 276),
        "Heading3": ("Times New Roman", 24, "000000", True, "left", 160, 60, 276),
        "TOCHeading": ("Times New Roman", 32, "C00000", True, "left", 120, 160, 276),
        "ImageCaption": ("Times New Roman", 21, "222222", False, "center", 40, 160, 240),
        "Caption": ("Times New Roman", 21, "222222", False, "center", 40, 160, 240),
        "SourceCode": ("Consolas", 18, "1E293B", False, "left", 40, 40, 240),
        "VerbatimChar": ("Consolas", 20, "1E293B", False, None, None, None, None),
    }

    for st in root.findall(f"{W}style"):
        sid = st.attrib.get(f"{W}styleId", "")
        if sid not in style_specs:
            continue
        font, sz, color, bold, jc, before, after, line = style_specs[sid]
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
    """Apply official FPT template table styling: black borders, #FFE8E1 header shading, 9.5pt font, repeat header."""
    tbl_pr = tbl.find(f"{W}tblPr")
    if tbl_pr is None:
        tbl_pr = _w_el("tblPr")
        tbl.insert(0, tbl_pr)

    # Full page width (100% = 5000 pct)
    tbl_w = tbl_pr.find(f"{W}tblW")
    if tbl_w is None:
        tbl_w = _w_el("tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(f"{W}w", "5000")
    tbl_w.set(f"{W}type", "pct")

    # Center table
    jc = tbl_pr.find(f"{W}jc")
    if jc is None:
        jc = _w_el("jc")
        tbl_pr.append(jc)
    jc.set(f"{W}val", "center")

    # Black single borders on all edges & gridlines
    old_b = tbl_pr.find(f"{W}tblBorders")
    if old_b is not None:
        tbl_pr.remove(old_b)
    borders = _w_el("tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        borders.append(_w_el(side, {f"{W}val": "single", f"{W}sz": "4", f"{W}space": "0", f"{W}color": "000000"}))
    tbl_pr.append(borders)

    # Comfortable cell padding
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
    """Format tables, center figures/captions, clamp image width, and shade code blocks."""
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

        # Center figure paragraphs, keep with next caption, clamp oversized width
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

        # Detect list items (e.g., List of Figures / List of Tables bullets) so they stay strictly left-aligned
        is_list_item = ppr is not None and ppr.find(f"{W}numPr") is not None

        # Center Figure / Hình captions ONLY when NOT a bullet/list item
        if (not is_list_item) and re.match(r"^(Figure|Hình)\s+\d+\.\d+\s*:", txt):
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
            sp.set(f"{W}after", "180")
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

        # Keep list items (List of Figures / List of Tables) left-aligned cleanly
        elif is_list_item and re.match(r"^(Figure|Hình|Table|Bảng)\s+[A-Z0-9]+\.\d+\s*:", txt):
            jc = ppr.find(f"{W}jc")
            if jc is None:
                jc = _w_el("jc")
                ppr.append(jc)
            jc.set(f"{W}val", "left")

        # Keep Table / Bảng title with the following table
        elif (not is_list_item) and re.match(r"^(Table|Bảng)\s+[A-Z0-9]+\.\d+\s*:", txt):
            if ppr is None:
                ppr = _w_el("pPr")
                el.insert(0, ppr)
            if ppr.find(f"{W}keepNext") is None:
                ppr.append(_w_el("keepNext"))
            sp = ppr.find(f"{W}spacing")
            if sp is None:
                sp = _w_el("spacing")
                ppr.append(sp)
            sp.set(f"{W}before", "160")
            sp.set(f"{W}after", "60")

        # Format SourceCode blocks: strictly left-aligned, Consolas 9pt, soft shading, spellcheck off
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
    """Remap all r:embed / r:id attributes inside injected body XML elements."""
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
    """Parse and register every xmlns:prefix declaration on the root element (skipping <?xml ...?>)."""
    text = xml_bytes.decode("utf-8", errors="ignore")
    m = re.search(r"<(?!\?)[^>]+>", text)
    if not m:
        return
    for prefix, uri in re.findall(r'xmlns:([A-Za-z0-9_.-]+)="([^"]+)"', m.group(0)):
        ET.register_namespace(prefix, uri)


def _serialize_preserving_root_xmlns(root: ET.Element, orig_xml_bytes: bytes) -> bytes:
    """Serialize an ElementTree root while restoring all original xmlns:* declarations required by mc:Ignorable."""
    out_str = ET.tostring(root, encoding="unicode")
    orig_text = orig_xml_bytes.decode("utf-8", errors="ignore")
    orig_m = re.search(r"<(?!\?)[^>]+>", orig_text)
    out_m = re.search(r"<(?!\?)[^>]+>", out_str)
    if orig_m and out_m:
        orig_tag = orig_m.group(0)
        out_tag = out_m.group(0)
        present_prefixes = set(re.findall(r'xmlns:([A-Za-z0-9_.-]+)=', out_tag))
        missing = []
        for prefix, uri in re.findall(r'xmlns:([A-Za-z0-9_.-]+)="([^"]+)"', orig_tag):
            if prefix not in present_prefixes:
                missing.append(f' xmlns:{prefix}="{uri}"')
        if missing:
            # Insert missing xmlns declarations right after the root tag name
            space_idx = out_tag.find(" ")
            if space_idx != -1:
                patched_tag = out_tag[:space_idx] + "".join(missing) + out_tag[space_idx:]
            else:
                patched_tag = out_tag[:-1] + "".join(missing) + ">"
            out_str = out_str[:out_m.start()] + patched_tag + out_str[out_m.end():]
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n' + out_str).encode("utf-8")


def _append_before_closing_tag(xml_bytes: bytes, closing_tag: str, snippets: List[str]) -> bytes:
    """Safely insert XML elements before a root closing tag without touching default xmlns."""
    text = xml_bytes.decode("utf-8")
    idx = text.rfind(closing_tag)
    if idx == -1:
        raise ValueError(f"Closing tag {closing_tag} not found")
    return (text[:idx] + "".join(snippets) + text[idx:]).encode("utf-8")


def _update_toc_via_word_com(docx_path: Path) -> bool:
    """Use installed Microsoft Word COM via PowerShell to update TOC page numbers & fields."""
    ps_script = f"""
$ErrorActionPreference = 'Stop'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {{
    $doc = $word.Documents.Open('{str(docx_path.resolve())}')
    foreach ($toc in $doc.TablesOfContents) {{
        $toc.Update()
    }}
    $doc.Fields.Update() | Out-Null
    $doc.Repaginate()
    foreach ($toc in $doc.TablesOfContents) {{
        $toc.Update()
    }}
    $doc.Save()
    $doc.Close()
}} finally {{
    $word.Quit()
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($word) | Out-Null
}}
"""
    res = subprocess.run(["powershell", "-NoProfile", "-Command", ps_script], capture_output=True, text=True, timeout=120)
    if res.returncode != 0:
        print("[WARN] Word COM TOC update skipped/failed:", res.stderr.strip())
        return False
    return True


def export_thesis_docx(md_path: Path, template_path: Path, out_path: Path, lang: str = "en", update_toc: bool = True) -> None:
    md_dir = md_path.parent
    md_text = md_path.read_text(encoding="utf-8")
    body_md = _prepare_body_markdown(md_text)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        body_md_file = tmp / "body.md"
        body_docx_file = tmp / "body.docx"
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
            # Register EVERY original namespace prefix from template & body XML so Word mc:Ignorable stays 100% valid
            for part_name in ("word/document.xml", "word/styles.xml", "word/settings.xml"):
                if part_name in z_tpl.namelist():
                    _register_all_namespaces_from_xml(z_tpl.read(part_name))
                if part_name in z_body.namelist():
                    _register_all_namespaces_from_xml(z_body.read(part_name))

            tpl_doc = ET.fromstring(z_tpl.read("word/document.xml"))
            tpl_body = tpl_doc.find(f"{W}body")
            tpl_children = list(tpl_body)
            tpl_sect_pr = copy.deepcopy(tpl_body.find(f"{W}sectPr"))

            body_doc = ET.fromstring(z_body.read("word/document.xml"))
            body_el = body_doc.find(f"{W}body")
            body_children = [copy.deepcopy(c) for c in list(body_el) if c.tag != f"{W}sectPr"]

            # Merge relationships and media files from body.docx while preserving raw default xmlns
            tpl_rels_bytes = z_tpl.read("word/_rels/document.xml.rels")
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
                    new_id = f"rIdBody{next_idx}"
                    next_idx += 1
                    while new_id in existing_rids:
                        new_id = f"rIdBody{next_idx}"
                        next_idx += 1
                    existing_rids.add(new_id)
                    rid_map[old_id] = new_id

                    final_target = target
                    if "/image" in rtype:
                        media_src = f"word/{target}" if not target.startswith("word/") else target
                        base = os.path.basename(target)
                        new_media_name = f"body_{next_idx}_{base}"
                        final_target = f"media/{new_media_name}"
                        extra_media[f"word/media/{new_media_name}"] = z_body.read(media_src)

                    safe_target = final_target.replace("&", "&amp;").replace('"', "&quot;")
                    mode_attr = f' TargetMode="{tmode}"' if tmode else ""
                    new_rel_snippets.append(
                        f'<Relationship Id="{new_id}" Type="{rtype}" Target="{safe_target}"{mode_attr}/>'
                    )

            # Add footer relationship for page numbers
            ftr_rid = "rIdFooterFPT"
            new_rel_snippets.append(
                f'<Relationship Id="{ftr_rid}" '
                'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" '
                'Target="footer1.xml"/>'
            )

            # Attach footer & titlePg (suppress page number on cover page) to sectPr in valid OOXML order
            if tpl_sect_pr is not None:
                for old_fr in list(tpl_sect_pr.findall(f"{W}footerReference")):
                    tpl_sect_pr.remove(old_fr)
                tpl_sect_pr.insert(0, _w_el("footerReference", {f"{W}type": "default", f"{R}id": ftr_rid}))
                if tpl_sect_pr.find(f"{W}titlePg") is None:
                    # Insert titlePg before docGrid if docGrid exists
                    doc_grid = tpl_sect_pr.find(f"{W}docGrid")
                    if doc_grid is not None:
                        idx_dg = list(tpl_sect_pr).index(doc_grid)
                        tpl_sect_pr.insert(idx_dg, _w_el("titlePg"))
                    else:
                        tpl_sect_pr.append(_w_el("titlePg"))

            _remap_body_rids(body_children, rid_map)
            _style_body_elements(body_children)

            # Ensure unique docPr IDs across cover + body drawings
            docpr_id = 100
            front_elements = _populate_cover_and_toc(tpl_children, lang=lang)
            for el in front_elements + body_children:
                for dpr in el.findall(f".//{WP}docPr"):
                    dpr.set("id", str(docpr_id))
                    docpr_id += 1

            # Assemble final document body: Cover + Native TOC + Injected Body + sectPr
            for child in list(tpl_body):
                tpl_body.remove(child)
            for el in front_elements:
                tpl_body.append(el)
            for el in body_children:
                tpl_body.append(el)
            if tpl_sect_pr is not None:
                tpl_body.append(tpl_sect_pr)

            # Update [Content_Types].xml preserving original default xmlns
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

            # Enable updateFields on open in word/settings.xml
            settings_root = ET.fromstring(z_tpl.read("word/settings.xml"))
            if settings_root.find(f"{W}updateFields") is None:
                settings_root.append(_w_el("updateFields", {f"{W}val": "true"}))

            # Academic styles standardization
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

            # Write final DOCX archive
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
                    else:
                        z_out.writestr(name, z_tpl.read(name))
                z_out.writestr("word/footer1.xml", _build_footer_xml())
                for m_name, m_bytes in extra_media.items():
                    z_out.writestr(m_name, m_bytes)

    if update_toc:
        ok = _update_toc_via_word_com(out_path)
        print(f"[INFO] Word COM TOC Update: {'SUCCESS' if ok else 'FALLBACK (updateFields on open)'}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Export FPT Capstone Thesis Markdown to official template DOCX.")
    parser.add_argument("--md", required=True, help="Input Markdown thesis file")
    parser.add_argument("--template", required=True, help="Official Template_AIP491_CP_StudentsGuide.docx")
    parser.add_argument("--out", required=True, help="Output DOCX file path")
    parser.add_argument("--lang", choices=["en", "vi"], default="en", help="Cover/TOC language")
    parser.add_argument("--no-word-update", action="store_true", help="Skip Microsoft Word COM TOC refresh")
    args = parser.parse_args()

    export_thesis_docx(
        md_path=Path(args.md),
        template_path=Path(args.template),
        out_path=Path(args.out),
        lang=args.lang,
        update_toc=not args.no_word_update,
    )
    print(f"[DONE] Exported: {args.out}")


if __name__ == "__main__":
    main()
