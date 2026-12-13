#!/usr/bin/env python3
"""
Lossless OpenXML + Microsoft Word COM Merger for FA26AI50_GFA26AI09 + Appendix F.

Workflow:
1. Preserves 100% of FA26AI50_GFA26AI09.docx Cover Page, 58 original tables, 23 original
   figures, 23 OMML display equations, bookmarks, and footers without round-trip Markdown loss.
2. Compiles Appendix_F_KLTN_FA26AI50_ADAS_Concise.md via Pandoc using FA26AI50_GFA26AI09.docx
   as --reference-doc, synchronizes all 8 Appendix F tables to match the exact native table
   style of FA26AI50_GFA26AI09.docx (clear/white header background, black sz=4 borders,
   Calibri 9pt bold header with tblHeader + cantSplit), and safely offsets numbering IDs.
3. Applies clean academic body formatting across Chapters I-IX and Appendix F:
   - Justified body prose (jc="both") while protecting Cover Page, TOC/LOT/LOF SDTs,
     OMML math / custom tab-stop equations, tables, code blocks, and centered figures.
   - Enforces keepNext on Heading 1-4, Table titles, and Figure drawings.
4. Appends clickable hyperlinked entries for Appendix F (and F.1-F.7) into Table of Contents,
   all 8 Appendix F tables into List of tables, and all 10 Appendix F figures into List of figures.
5. Uses Microsoft Word COM (2-pass Repaginate + exact bookmark page-number resolution) to
   synchronize 100% of page numbers across Table of Contents, List of tables, and List of figures,
   then exports the final PDF directly from Word with clickable bookmarks and hyperlinks.
"""

from __future__ import annotations

import argparse
import copy
import json
import os
import re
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
M = f"{{{NS['m']}}}"
CT = f"{{{NS['ct']}}}"

for _p, _u in NS.items():
    if _p not in ("ct", "pr"):
        ET.register_namespace(_p, _u)


HERE = Path(__file__).resolve().parent
DEFAULT_BASE_DOCX = HERE / "FA26AI50_GFA26AI09.docx"
DEFAULT_APPF_MD = HERE / "Appendix_F_KLTN_FA26AI50_ADAS_Concise.md"
DEFAULT_OUT_DOCX = HERE / "FA26AI50_GFA26AI09_with_Appendix_F.docx"
DEFAULT_OUT_PDF = HERE / "FA26AI50_GFA26AI09_with_Appendix_F.pdf"


def _w_el(tag: str, attrib: Optional[Dict[str, str]] = None) -> ET.Element:
    return ET.Element(f"{W}{tag}", attrib or {})


def _para_text(p: ET.Element) -> str:
    return "".join(t.text or "" for t in p.findall(f".//{W}t")).strip()


def _register_all_namespaces_from_xml(xml_bytes: bytes) -> None:
    text = xml_bytes.decode("utf-8", errors="ignore")
    m = re.search(r"<(?!\?)[^>]+>", text)
    if not m:
        return
    for prefix, uri in re.findall(r'xmlns:([A-Za-z0-9_.-]+)="([^"]+)"', m.group(0)):
        ET.register_namespace(prefix, uri)


def _serialize_preserving_root_xmlns(root: ET.Element, orig_xml_bytes: bytes) -> bytes:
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
    text = xml_bytes.decode("utf-8")
    idx = text.rfind(closing_tag)
    if idx == -1:
        raise ValueError(f"Closing tag {closing_tag} not found")
    return (text[:idx] + "".join(snippets) + text[idx:]).encode("utf-8")


def _enable_keep_next(ppr: ET.Element) -> None:
    kn = ppr.find(f"{W}keepNext")
    if kn is None:
        kn = _w_el("keepNext")
        ppr.append(kn)
    if f"{W}val" in kn.attrib:
        del kn.attrib[f"{W}val"]


def _set_jc(ppr: ET.Element, val: str) -> None:
    jc = ppr.find(f"{W}jc")
    if jc is None:
        jc = _w_el("jc")
        ppr.append(jc)
    jc.set(f"{W}val", val)


def _style_appendix_f_table_like_original(tbl: ET.Element) -> None:
    """Match FA26AI50_GFA26AI09.docx native table look: clear/white header, black sz=4 borders, Calibri 9pt."""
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
    for side, val in (("top", "50"), ("bottom", "50"), ("left", "108"), ("right", "108")):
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
            # Ensure clear/white fill matching original 58 tables (remove any shading)
            old_shd = tc_pr.find(f"{W}shd")
            if old_shd is not None:
                tc_pr.remove(old_shd)

            va = tc_pr.find(f"{W}vAlign")
            if va is None:
                va = _w_el("vAlign")
                tc_pr.append(va)
            va.set(f"{W}val", "center")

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
                    _set_jc(ppr, "left")

                for r in p.findall(f"{W}r"):
                    rpr = r.find(f"{W}rPr")
                    if rpr is None:
                        rpr = _w_el("rPr")
                        r.insert(0, rpr)
                    # Remove VerbatimChar style inside table cells so Calibri 9pt matches original tables
                    rstyle = rpr.find(f"{W}rStyle")
                    if rstyle is not None and rstyle.attrib.get(f"{W}val") == "VerbatimChar":
                        rpr.remove(rstyle)
                    rf = rpr.find(f"{W}rFonts")
                    if rf is None:
                        rf = _w_el("rFonts")
                        rpr.insert(0, rf)
                    for attr in list(rf.attrib.keys()):
                        del rf.attrib[attr]
                    rf.set(f"{W}ascii", "Calibri")
                    rf.set(f"{W}hAnsi", "Calibri")
                    rf.set(f"{W}eastAsia", "Calibri")
                    rf.set(f"{W}cs", "Calibri")
                    for tag in ("sz", "szCs"):
                        el = rpr.find(f"{W}{tag}")
                        if el is None:
                            el = _w_el(tag)
                            rpr.append(el)
                        el.set(f"{W}val", "18")  # 9pt matching BODY TABLE [53]
                    if r_idx == 0 and rpr.find(f"{W}b") is None:
                        rpr.append(_w_el("b"))


def _harden_original_table_pagination(tbl: ET.Element) -> None:
    """Keep 100% of original table visuals while preventing mid-row splits across pages."""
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


def _apply_selective_academic_paragraph_formatting(
    p: ET.Element,
    is_appendix_f: bool = False,
    prev_has_drawing: bool = False,
    next_is_table: bool = False,
) -> None:
    """
    Apply script academic rules selectively:
    - Justify regular body prose (jc='both')
    - Protect OMML math & custom tab-stop equations (Equations 1-18)
    - Left-align + keepNext on Headings 1-4 and Table X.Y. titles
    - Center + keepNext on Figure drawings; center Figure X.Y. captions
    """
    txt = _para_text(p)
    has_drawing = p.find(f".//{W}drawing") is not None
    has_math = (p.find(f".//{M}oMath") is not None) or (p.find(f".//{M}oMathPara") is not None)
    ppr = p.find(f"{W}pPr")
    has_tabs = (ppr is not None) and (ppr.find(f"{W}tabs") is not None)
    pstyle = ppr.find(f"{W}pStyle") if ppr is not None else None
    sid = pstyle.attrib.get(f"{W}val", "") if pstyle is not None else ""

    if has_drawing:
        if ppr is None:
            ppr = _w_el("pPr")
            p.insert(0, ppr)
        _set_jc(ppr, "center")
        _enable_keep_next(ppr)
        if is_appendix_f:
            max_cx = int(6.1 * 914400)
            sp = ppr.find(f"{W}spacing")
            if sp is None:
                sp = _w_el("spacing")
                ppr.append(sp)
            sp.set(f"{W}before", "120")
            sp.set(f"{W}after", "60")
            for ext in p.findall(f".//{WP}extent"):
                cx = int(ext.attrib.get("cx", "0"))
                cy = int(ext.attrib.get("cy", "0"))
                if cx > max_cx and cx > 0:
                    scale = max_cx / cx
                    new_cx = max_cx
                    new_cy = int(cy * scale)
                    ext.set("cx", str(new_cx))
                    ext.set("cy", str(new_cy))
                    for a_ext in p.findall(f".//{A}ext"):
                        if a_ext.attrib.get("cx") == str(cx):
                            a_ext.set("cx", str(new_cx))
                            a_ext.set("cy", str(new_cy))
        return

    # Never touch display math or tab-aligned equation lines
    if has_math or has_tabs:
        return

    if sid.startswith("Heading"):
        if ppr is None:
            ppr = _w_el("pPr")
            p.insert(0, ppr)
        _set_jc(ppr, "left")
        _enable_keep_next(ppr)
        if is_appendix_f:
            # Normalize inline backtick VerbatimChar inside headings to clean heading font
            for r in p.findall(f"{W}r"):
                rpr = r.find(f"{W}rPr")
                if rpr is not None:
                    rs = rpr.find(f"{W}rStyle")
                    if rs is not None and rs.attrib.get(f"{W}val") == "VerbatimChar":
                        rpr.remove(rs)
        return

    if sid == "SourceCode":
        if ppr is None:
            ppr = _w_el("pPr")
            p.insert(0, ppr)
        _set_jc(ppr, "left")
        return

    if not txt:
        return

    is_list_item = ppr is not None and ppr.find(f"{W}numPr") is not None

    # Table X.Y. / Table F.X.Y. caption paragraph (immediately precedes a <w:tbl>)
    if (not is_list_item) and next_is_table and re.match(r"^Table\s+[A-Z0-9]+(\.[A-Z0-9]+)*\.\s+", txt):
        if ppr is None:
            ppr = _w_el("pPr")
            p.insert(0, ppr)
        _set_jc(ppr, "left")
        _enable_keep_next(ppr)
        if is_appendix_f:
            for r in p.findall(f"{W}r"):
                rpr = r.find(f"{W}rPr")
                if rpr is not None:
                    rs = rpr.find(f"{W}rStyle")
                    if rs is not None and rs.attrib.get(f"{W}val") == "VerbatimChar":
                        rpr.remove(rs)
        return

    # Figure X.Y. / Figure F.X.Y. caption paragraph (immediately follows a <w:drawing> paragraph)
    if (not is_list_item) and prev_has_drawing and re.match(r"^Figure\s+[A-Z0-9]+(\.[A-Z0-9]+)*\.\s+", txt):
        if ppr is None:
            ppr = _w_el("pPr")
            p.insert(0, ppr)
        _set_jc(ppr, "center")
        if is_appendix_f:
            for r in p.findall(f"{W}r"):
                rpr = r.find(f"{W}rPr")
                if rpr is not None:
                    rs = rpr.find(f"{W}rStyle")
                    if rs is not None and rs.attrib.get(f"{W}val") == "VerbatimChar":
                        rpr.remove(rs)
                    for itag in ("i", "iCs"):
                        iel = rpr.find(f"{W}{itag}")
                        if iel is not None:
                            rpr.remove(iel)
        return

    # Regular prose paragraphs & list items -> justify both sides (canh lề đều 2 bên)
    if ppr is None:
        ppr = _w_el("pPr")
        p.insert(0, ppr)
    _set_jc(ppr, "both")


def _attach_bookmark(p: ET.Element, bm_id: int, bm_name: str) -> None:
    bm_start = _w_el("bookmarkStart", {f"{W}id": str(bm_id), f"{W}name": bm_name})
    bm_end = _w_el("bookmarkEnd", {f"{W}id": str(bm_id)})
    ppr = p.find(f"{W}pPr")
    insert_idx = 1 if ppr is not None else 0
    p.insert(insert_idx, bm_start)
    p.append(bm_end)


def _clone_sdt_entry(template_p: ET.Element, label_text: str, anchor_name: str, page_str: str = "100") -> ET.Element:
    new_p = copy.deepcopy(template_p)
    # Strip any paraId attributes to avoid duplicate w14:paraId collisions
    w14_para = f"{{{NS['w14']}}}paraId"
    if w14_para in new_p.attrib:
        del new_p.attrib[w14_para]

    hls = new_p.findall(f"{W}hyperlink")
    if not hls:
        raise RuntimeError("Template SDT paragraph lacks <w:hyperlink>")
    # Keep only the first hyperlink and rebuild its clean single-run [title + tab + page] content
    hl = hls[0]
    for extra_hl in hls[1:]:
        new_p.remove(extra_hl)
    hl.set(f"{W}anchor", anchor_name)

    first_r = hl.find(f"{W}r")
    rpr_copy = copy.deepcopy(first_r.find(f"{W}rPr")) if (first_r is not None and first_r.find(f"{W}rPr") is not None) else None
    for child in list(hl):
        hl.remove(child)

    r = _w_el("r")
    if rpr_copy is not None:
        r.append(rpr_copy)
    t_title = _w_el("t")
    t_title.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    t_title.text = label_text
    r.append(t_title)
    r.append(_w_el("tab"))
    t_page = _w_el("t")
    t_page.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    t_page.text = page_str
    r.append(t_page)
    hl.append(r)
    return new_p


def _remap_rids(elements: List[ET.Element], rid_map: Dict[str, str]) -> None:
    for el in elements:
        for node in el.iter():
            for attr in (f"{R}embed", f"{R}id", f"{R}link"):
                val = node.attrib.get(attr)
                if val and val in rid_map:
                    node.set(attr, rid_map[val])


def _merge_numbering_xml(base_num_bytes: bytes, appf_num_bytes: Optional[bytes], appf_elements: List[ET.Element]) -> bytes:
    if not appf_num_bytes:
        return base_num_bytes
    offset = 100
    app_root = ET.fromstring(appf_num_bytes)
    new_abs_snippets: List[str] = []
    new_num_snippets: List[str] = []

    for ab in app_root.findall(f"{W}abstractNum"):
        ab_copy = copy.deepcopy(ab)
        old_aid = int(ab_copy.attrib[f"{W}abstractNumId"])
        ab_copy.set(f"{W}abstractNumId", str(old_aid + offset))
        # Remove nsid/tmpl conflicts if any
        for tag in ("nsid", "tmpl"):
            el = ab_copy.find(f"{W}{tag}")
            if el is not None:
                ab_copy.remove(el)
        new_abs_snippets.append(ET.tostring(ab_copy, encoding="unicode"))

    for nm in app_root.findall(f"{W}num"):
        nm_copy = copy.deepcopy(nm)
        old_nid = int(nm_copy.attrib[f"{W}numId"])
        nm_copy.set(f"{W}numId", str(old_nid + offset))
        ab_ref = nm_copy.find(f"{W}abstractNumId")
        if ab_ref is not None:
            ab_ref.set(f"{W}val", str(int(ab_ref.attrib[f"{W}val"]) + offset))
        new_num_snippets.append(ET.tostring(nm_copy, encoding="unicode"))

    for el in appf_elements:
        for num_id_el in el.findall(f".//{W}numPr/{W}numId"):
            val = num_id_el.attrib.get(f"{W}val", "")
            if val.isdigit():
                num_id_el.set(f"{W}val", str(int(val) + offset))

    text = base_num_bytes.decode("utf-8")
    first_num_idx = text.find("<w:num ")
    if first_num_idx != -1:
        text = text[:first_num_idx] + "".join(new_abs_snippets) + text[first_num_idx:]
    else:
        end_idx = text.rfind("</w:numbering>")
        text = text[:end_idx] + "".join(new_abs_snippets) + text[end_idx:]
    end_idx = text.rfind("</w:numbering>")
    text = text[:end_idx] + "".join(new_num_snippets) + text[end_idx:]
    return text.encode("utf-8")


def _query_all_bookmark_pages_via_word_com(docx_path: Path, export_pdf_path: Optional[Path] = None) -> Tuple[int, Dict[str, int]]:
    """Open docx in Word COM, Repaginate, return total pages & {bookmark_name: adjusted_page_number}, optionally exporting PDF."""
    pdf_cmd = ""
    if export_pdf_path is not None:
        pdf_escaped = str(export_pdf_path.resolve()).replace("'", "''")
        # wdExportFormatPDF=17, OptimizeForPrint=0, RangeAll=0, ItemContent=0, IncludeDocProps=$true, KeepIRM=$true, CreateBookmarks=1 (Headings)
        pdf_cmd = f"$doc.ExportAsFixedFormat('{pdf_escaped}', 17, $false, 0, 0, 1, 1, 0, $true, $true, 1, $true, $true, $false);"

    docx_escaped = str(docx_path.resolve()).replace("'", "''")
    ps_script = f"""
$ErrorActionPreference = 'Stop'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {{
    $doc = $word.Documents.Open('{docx_escaped}', $false, $true)
    $doc.Bookmarks.ShowHidden = $true
    $doc.Repaginate()
    $total = $doc.ComputeStatistics(2)
    $map = @{{}}
    foreach ($bm in $doc.Bookmarks) {{
        $pg = $bm.Range.Information(3)
        $map[$bm.Name] = $pg
    }}
    {pdf_cmd}
    $out = @{{ total_pages = $total; bookmarks = $map }} | ConvertTo-Json -Compress -Depth 4
    Write-Output "JSON_RESULT_START"
    Write-Output $out
    Write-Output "JSON_RESULT_END"
    $doc.Close($false)
}} finally {{
    $word.Quit()
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($word) | Out-Null
}}
"""
    res = subprocess.run(["powershell", "-NoProfile", "-Command", ps_script], capture_output=True, text=True, timeout=240)
    if res.returncode != 0:
        raise RuntimeError(f"Word COM failed ({res.returncode}): {res.stderr}")
    m = re.search(r"JSON_RESULT_START\s*(\{.*?\})\s*JSON_RESULT_END", res.stdout, flags=re.DOTALL)
    if not m:
        raise RuntimeError(f"Could not parse Word COM JSON output:\n{res.stdout}")
    payload = json.loads(m.group(1))
    return int(payload["total_pages"]), {k: int(v) for k, v in payload["bookmarks"].items()}


def _update_sdt_page_numbers_in_docx(docx_path: Path, bm_pages: Dict[str, int]) -> int:
    """Update every <w:hyperlink w:anchor='...'> trailing digit run inside SDT [9], [38], [42]. Returns count of changed page numbers."""
    with zipfile.ZipFile(docx_path, "r") as z_in:
        orig_doc_bytes = z_in.read("word/document.xml")
        for part in ("word/document.xml", "word/styles.xml", "word/settings.xml"):
            if part in z_in.namelist():
                _register_all_namespaces_from_xml(z_in.read(part))
        doc_root = ET.fromstring(orig_doc_bytes)
        all_items = [(item.filename, z_in.read(item.filename)) for item in z_in.infolist()]

    changed = 0
    for sdt in doc_root.findall(f".//{W}body/{W}sdt"):
        for p in sdt.findall(f".//{W}sdtContent/{W}p"):
            hls = p.findall(f"{W}hyperlink")
            if not hls:
                continue
            anchor = hls[0].attrib.get(f"{W}anchor", "")
            if anchor not in bm_pages:
                continue
            new_pg = str(bm_pages[anchor])
            last_hl = hls[-1]
            ts = last_hl.findall(f".//{W}t")
            if ts and ts[-1].text and ts[-1].text.strip().isdigit():
                if ts[-1].text.strip() != new_pg:
                    ts[-1].text = new_pg
                    changed += 1

    new_doc_bytes = _serialize_preserving_root_xmlns(doc_root, orig_doc_bytes)
    with zipfile.ZipFile(docx_path, "w", compression=zipfile.ZIP_DEFLATED) as z_out:
        for name, data in all_items:
            if name == "word/document.xml":
                z_out.writestr(name, new_doc_bytes)
            else:
                z_out.writestr(name, data)
    return changed


def build_merged_report(base_docx: Path, appf_md: Path, out_docx: Path, out_pdf: Path) -> None:
    md_text = appf_md.read_text(encoding="utf-8")
    # Strip horizontal rules `---` so Pandoc does not emit decorative empty divider paragraphs
    md_text = re.sub(r"^\s*---\s*$", "", md_text, flags=re.MULTILINE)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        appf_md_tmp = tmp / "appf.md"
        appf_docx_tmp = tmp / "appf.docx"
        appf_md_tmp.write_text(md_text, encoding="utf-8")

        pandoc_cmd = [
            "pandoc",
            str(appf_md_tmp),
            "-f",
            "markdown-implicit_figures+pipe_tables+tex_math_dollars+raw_attribute+fenced_code_blocks+backtick_code_blocks+strikeout+task_lists",
            "-t",
            "docx",
            f"--reference-doc={base_docx.resolve()}",
            "-o",
            str(appf_docx_tmp),
        ]
        res = subprocess.run(pandoc_cmd, cwd=str(appf_md.parent), capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Pandoc failed ({res.returncode}): {res.stderr}")

        with zipfile.ZipFile(base_docx, "r") as z_base, zipfile.ZipFile(appf_docx_tmp, "r") as z_app:
            for part in ("word/document.xml", "word/styles.xml", "word/settings.xml", "word/numbering.xml"):
                if part in z_base.namelist():
                    _register_all_namespaces_from_xml(z_base.read(part))
                if part in z_app.namelist():
                    _register_all_namespaces_from_xml(z_app.read(part))

            orig_doc_bytes = z_base.read("word/document.xml")
            base_doc = ET.fromstring(orig_doc_bytes)
            base_body = base_doc.find(f"{W}body")
            base_children = list(base_body)
            base_sect_pr = copy.deepcopy(base_body.find(f"{W}sectPr"))

            app_doc = ET.fromstring(z_app.read("word/document.xml"))
            app_body = app_doc.find(f"{W}body")
            app_children = [copy.deepcopy(c) for c in list(app_body) if c.tag != f"{W}sectPr"]

            # Offset Pandoc-generated bookmark IDs in app_children by +1000 to prevent w:id collisions
            for el in app_children:
                for bm_node in el.iter():
                    if bm_node.tag in (f"{W}bookmarkStart", f"{W}bookmarkEnd"):
                        bid = bm_node.attrib.get(f"{W}id", "")
                        if bid.isdigit():
                            bm_node.set(f"{W}id", str(int(bid) + 1000))

            # 1. Format existing body elements AFTER Cover Page & Front TOC (index >= 20), skipping SDTs [38], [42]
            ack_idx = 20
            for idx, el in enumerate(base_children):
                if el.tag == f"{W}p" and _para_text(el) == "Acknowledgement":
                    ack_idx = idx
                    break

            body_slice = base_children[ack_idx:]
            for s_idx, el in enumerate(body_slice):
                if el.tag == f"{W}sdt" or el.tag == f"{W}sectPr":
                    continue
                if el.tag == f"{W}tbl":
                    _harden_original_table_pagination(el)
                elif el.tag == f"{W}p":
                    prev_draw = (s_idx > 0) and (body_slice[s_idx - 1].find(f".//{W}drawing") is not None)
                    next_tbl = (s_idx + 1 < len(body_slice)) and (body_slice[s_idx + 1].tag == f"{W}tbl")
                    _apply_selective_academic_paragraph_formatting(
                        el, is_appendix_f=False, prev_has_drawing=prev_draw, next_is_table=next_tbl
                    )

            # 2. Format Appendix F elements, synchronize 8 tables to original style, & attach bookmarks
            bm_id = 600
            toc_new_items: List[Tuple[int, str, str]] = []  # (level 2 or 3, title, bm_name)
            lot_new_items: List[Tuple[str, str]] = []  # (caption, bm_name)
            lof_new_items: List[Tuple[str, str]] = []  # (caption, bm_name)

            for a_idx, el in enumerate(app_children):
                if el.tag == f"{W}tbl":
                    _style_appendix_f_table_like_original(el)
                elif el.tag == f"{W}p":
                    prev_draw = (a_idx > 0) and (app_children[a_idx - 1].find(f".//{W}drawing") is not None)
                    next_tbl = (a_idx + 1 < len(app_children)) and (app_children[a_idx + 1].tag == f"{W}tbl")
                    _apply_selective_academic_paragraph_formatting(
                        el, is_appendix_f=True, prev_has_drawing=prev_draw, next_is_table=next_tbl
                    )
                    txt = _para_text(el)
                    ppr = el.find(f"{W}pPr")
                    pstyle = ppr.find(f"{W}pStyle") if ppr is not None else None
                    sid = pstyle.attrib.get(f"{W}val", "") if pstyle is not None else ""

                    if sid in ("Heading2", "Heading3") and txt:
                        lvl = 2 if sid == "Heading2" else 3
                        bm_name = f"_AppF_H_{bm_id}"
                        _attach_bookmark(el, bm_id, bm_name)
                        toc_new_items.append((lvl, txt, bm_name))
                        bm_id += 1
                    elif next_tbl and re.match(r"^Table\s+F\.\d+\.\d+\.\s+", txt):
                        bm_name = f"_AppF_Tbl_{bm_id}"
                        _attach_bookmark(el, bm_id, bm_name)
                        lot_new_items.append((txt, bm_name))
                        bm_id += 1
                    elif prev_draw and re.match(r"^Figure\s+F\.\d+\.\d+\.\s+", txt):
                        bm_name = f"_AppF_Fig_{bm_id}"
                        _attach_bookmark(el, bm_id, bm_name)
                        lof_new_items.append((txt, bm_name))
                        bm_id += 1

            # 3. Merge relationships & image media from Appendix F
            base_rels_bytes = z_base.read("word/_rels/document.xml.rels")
            base_rels = ET.fromstring(base_rels_bytes)
            app_rels = ET.fromstring(z_app.read("word/_rels/document.xml.rels"))

            existing_rids = {rel.attrib["Id"] for rel in base_rels}
            rid_map: Dict[str, str] = {}
            extra_media: Dict[str, bytes] = {}
            new_rel_snippets: List[str] = []
            next_idx = 700

            for rel in app_rels:
                rtype = rel.attrib.get("Type", "")
                old_id = rel.attrib.get("Id", "")
                target = rel.attrib.get("Target", "")
                tmode = rel.attrib.get("TargetMode", "")
                if "/image" in rtype or "/hyperlink" in rtype:
                    new_id = f"rIdMerge{next_idx}"
                    next_idx += 1
                    while new_id in existing_rids:
                        new_id = f"rIdMerge{next_idx}"
                        next_idx += 1
                    existing_rids.add(new_id)
                    rid_map[old_id] = new_id

                    final_target = target
                    if "/image" in rtype:
                        media_src = f"word/{target}" if not target.startswith("word/") else target
                        base_name = os.path.basename(target)
                        new_media_name = f"appf_{next_idx}_{base_name}"
                        final_target = f"media/{new_media_name}"
                        extra_media[f"word/media/{new_media_name}"] = z_app.read(media_src)

                    safe_target = final_target.replace("&", "&amp;").replace('"', "&quot;")
                    mode_attr = f' TargetMode="{tmode}"' if tmode else ""
                    new_rel_snippets.append(
                        f'<Relationship Id="{new_id}" Type="{rtype}" Target="{safe_target}"{mode_attr}/>'
                    )

            _remap_rids(app_children, rid_map)

            # Ensure globally unique wp:docPr IDs across all drawings
            max_docpr = 100
            for el in base_children:
                for dpr in el.findall(f".//{WP}docPr"):
                    did = dpr.attrib.get("id", "0")
                    if did.isdigit():
                        max_docpr = max(max_docpr, int(did))
            next_docpr = max_docpr + 10
            for el in app_children:
                for dpr in el.findall(f".//{WP}docPr"):
                    dpr.set("id", str(next_docpr))
                    next_docpr += 1

            # 4. Append new entries into Table of Contents (SDT[9]), List of tables (SDT[38]), List of figures (SDT[42])
            sdts = base_body.findall(f"{W}sdt")
            if len(sdts) < 3:
                raise RuntimeError(f"Expected 3 SDT blocks (TOC, LOT, LOF), found {len(sdts)}")
            sdt_toc, sdt_lot, sdt_lof = sdts[0], sdts[1], sdts[2]

            # Templates for Heading2 (ind left=220) and Heading3 (ind left=440) inside TOC
            toc_content = sdt_toc.find(f"{W}sdtContent")
            toc_ps = toc_content.findall(f"{W}p")
            tpl_h2_p = None
            tpl_h3_p = None
            for p in toc_ps:
                t = _para_text(p)
                if t.startswith("Appendix E."):
                    tpl_h2_p = p
                elif t.startswith("C.1 "):
                    tpl_h3_p = p
            if tpl_h2_p is None or tpl_h3_p is None:
                raise RuntimeError("Could not locate Appendix E / C.1 template rows inside Table of Contents SDT")

            toc_insert_pos = len(toc_ps) - 1  # right before trailing field-end paragraph
            for lvl, title_txt, bm_name in toc_new_items:
                tpl = tpl_h2_p if lvl == 2 else tpl_h3_p
                toc_content.insert(toc_insert_pos, _clone_sdt_entry(tpl, title_txt, bm_name))
                toc_insert_pos += 1

            # List of tables (SDT 1)
            lot_content = sdt_lot.find(f"{W}sdtContent")
            lot_ps = lot_content.findall(f"{W}p")
            tpl_lot_p = lot_ps[-2]
            lot_insert_pos = len(lot_ps) - 1
            for cap_txt, bm_name in lot_new_items:
                lot_content.insert(lot_insert_pos, _clone_sdt_entry(tpl_lot_p, cap_txt, bm_name))
                lot_insert_pos += 1

            # List of figures (SDT 2)
            lof_content = sdt_lof.find(f"{W}sdtContent")
            lof_ps = lof_content.findall(f"{W}p")
            tpl_lof_p = lof_ps[-2]
            lof_insert_pos = len(lof_ps) - 1
            for cap_txt, bm_name in lof_new_items:
                lof_content.insert(lof_insert_pos, _clone_sdt_entry(tpl_lof_p, cap_txt, bm_name))
                lof_insert_pos += 1

            # 5. Insert Page Break + Appendix F right before <w:sectPr>
            sect_node = base_body.find(f"{W}sectPr")
            if sect_node is not None:
                base_body.remove(sect_node)

            pb_p = _w_el("p")
            pb_r = _w_el("r")
            pb_r.append(_w_el("br", {f"{W}type": "page"}))
            pb_p.append(pb_r)
            base_body.append(pb_p)

            for el in app_children:
                base_body.append(el)
            if base_sect_pr is not None:
                base_body.append(base_sect_pr)

            # 6. Merge numbering.xml and Content_Types
            base_num_bytes = z_base.read("word/numbering.xml")
            app_num_bytes = z_app.read("word/numbering.xml") if "word/numbering.xml" in z_app.namelist() else None
            merged_num_bytes = _merge_numbering_xml(base_num_bytes, app_num_bytes, app_children)

            ct_bytes = z_base.read("[Content_Types].xml")
            ct_root = ET.fromstring(ct_bytes)
            existing_exts = {el.attrib.get("Extension", "").lower() for el in ct_root.findall(f"{CT}Default")}
            ct_snippets: List[str] = []
            for ext, ctype in (("jpg", "image/jpeg"), ("jpeg", "image/jpeg"), ("png", "image/png")):
                if ext not in existing_exts:
                    ct_snippets.append(f'<Default Extension="{ext}" ContentType="{ctype}"/>')

            new_doc_xml = _serialize_preserving_root_xmlns(base_doc, orig_doc_bytes)
            new_rels_xml = _append_before_closing_tag(base_rels_bytes, "</Relationships>", new_rel_snippets)
            new_ct_xml = _append_before_closing_tag(ct_bytes, "</Types>", ct_snippets) if ct_snippets else ct_bytes

            out_docx.parent.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(out_docx, "w", compression=zipfile.ZIP_DEFLATED) as z_out:
                for item in z_base.infolist():
                    name = item.filename
                    if name == "word/document.xml":
                        z_out.writestr(name, new_doc_xml)
                    elif name == "word/_rels/document.xml.rels":
                        z_out.writestr(name, new_rels_xml)
                    elif name == "word/numbering.xml":
                        z_out.writestr(name, merged_num_bytes)
                    elif name == "[Content_Types].xml":
                        z_out.writestr(name, new_ct_xml)
                    else:
                        z_out.writestr(name, z_base.read(name))
                for m_name, m_bytes in extra_media.items():
                    z_out.writestr(m_name, m_bytes)

    print(
        f"[MERGE] Added {len(toc_new_items)} TOC entries, "
        f"{len(lot_new_items)} List-of-Tables entries, and "
        f"{len(lof_new_items)} List-of-Figures entries."
    )

    # 7. Two-pass exact Word COM repagination & bookmark page synchronization + PDF export
    total_p1, bm_p1 = _query_all_bookmark_pages_via_word_com(out_docx, export_pdf_path=None)
    changed_p1 = _update_sdt_page_numbers_in_docx(out_docx, bm_p1)
    print(f"[PASS 1] Total pages={total_p1}, synchronized {changed_p1} TOC/LOT/LOF page numbers.")

    total_p2, bm_p2 = _query_all_bookmark_pages_via_word_com(out_docx, export_pdf_path=None)
    changed_p2 = _update_sdt_page_numbers_in_docx(out_docx, bm_p2)
    print(f"[PASS 2] Total pages={total_p2}, residual page-number adjustments={changed_p2}.")

    total_final, _ = _query_all_bookmark_pages_via_word_com(out_docx, export_pdf_path=out_pdf)
    print(f"[DONE] Final DOCX ({total_final} pages): {out_docx}")
    print(f"[DONE] Final PDF  ({total_final} pages): {out_pdf}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Merge concise Appendix F into FA26AI50_GFA26AI09.docx and export PDF.")
    parser.add_argument("--base-docx", default=str(DEFAULT_BASE_DOCX), help="Original FA26AI50_GFA26AI09.docx")
    parser.add_argument("--appf-md", default=str(DEFAULT_APPF_MD), help="Concise Appendix F Markdown")
    parser.add_argument("--out-docx", default=str(DEFAULT_OUT_DOCX), help="Merged output DOCX")
    parser.add_argument("--out-pdf", default=str(DEFAULT_OUT_PDF), help="Exported output PDF")
    args = parser.parse_args()

    build_merged_report(
        base_docx=Path(args.base_docx),
        appf_md=Path(args.appf_md),
        out_docx=Path(args.out_docx),
        out_pdf=Path(args.out_pdf),
    )


if __name__ == "__main__":
    main()
