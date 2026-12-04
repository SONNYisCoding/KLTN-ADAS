#!/usr/bin/env python3
"""
Build FA26AI50 Final Defense Presentation (24 Main Slides + 3 Q&A Backup Slides).

Theme: Dark Automotive (inherited from Review 1 & Review 2 HTML presentations)
Outputs: Native editable 16:9 PPTX (python-pptx) + Vector PDF (via PowerPoint COM)
Typography Gate: Title 26-28pt | Card Header 18-20pt | Body >= 18pt | Table 16-17pt
"""

from __future__ import annotations

import argparse
import os
import subprocess
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


# Dark Automotive Palette (consistent with Review 1 & Review 2)
C_BG = RGBColor(0x07, 0x0B, 0x14)          # Deep space automotive navy
C_CARD = RGBColor(0x11, 0x18, 0x27)        # Card surface
C_CARD_DARK = RGBColor(0x0D, 0x13, 0x21)   # Secondary card
C_BORDER = RGBColor(0x23, 0x32, 0x4A)      # Subtle slate border
C_CYAN = RGBColor(0x00, 0xE5, 0xFF)        # Primary accent
C_BLUE = RGBColor(0x38, 0xBD, 0xF8)        # Secondary blue
C_EMERALD = RGBColor(0x10, 0xB9, 0x81)     # Safe / Pass accent
C_EMERALD_BG = RGBColor(0x06, 0x4E, 0x3B)  # Highlighted best table row
C_AMBER = RGBColor(0xF5, 0x9E, 0x0B)       # Caution / Trade-off accent
C_ROSE = RGBColor(0xF4, 0x3F, 0x5E)        # Critical / Problem accent
C_PURPLE = RGBColor(0xA8, 0x55, 0xF7)      # Depth / Fusion accent
C_TEXT = RGBColor(0xF1, 0xF5, 0xF9)        # High-contrast light text
C_MUTED = RGBColor(0x94, 0xA3, 0xB8)       # Muted caption / footer text
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_HDR_BG = RGBColor(0x1E, 0x29, 0x3B)      # Table header fill
C_ROW_ALT = RGBColor(0x16, 0x20, 0x33)     # Alternating table row

FONT_UI = "Segoe UI"
FONT_MONO = "Consolas"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


def new_presentation() -> Presentation:
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    return prs


def add_blank_slide(prs: Presentation):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = C_BG
    return slide


def set_notes(slide, notes_text: str) -> None:
    notes_slide = slide.notes_slide
    tf = notes_slide.notes_text_frame
    tf.clear()
    tf.text = notes_text.strip()


def add_rect(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    fill_color: RGBColor,
    border_color: Optional[RGBColor] = None,
    border_pt: float = 1.0,
    rounded: bool = True,
):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(shape_type, Inches(left), Inches(top), Inches(width), Inches(height))
    if rounded:
        try:
            sh.adjustments[0] = 0.04
        except Exception:
            pass
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill_color
    if border_color is not None:
        sh.line.color.rgb = border_color
        sh.line.width = Pt(border_pt)
    else:
        sh.line.fill.background()
    return sh


def add_textbox(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    font_pt: float = 18,
    color: RGBColor = C_TEXT,
    bold: bool = False,
    italic: bool = False,
    align=PP_ALIGN.LEFT,
    font_name: str = FONT_UI,
    valign=MSO_ANCHOR.TOP,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = font_name
    r.font.size = Pt(font_pt)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    return tb


def add_header(
    slide,
    section_tag: str,
    title: str,
    page_label: str,
    accent: RGBColor = C_CYAN,
    footer_left: str = "FA26AI50 • Only-Vision Real-Time ADAS (Final Defense)",
) -> None:
    # Top slim accent line
    add_rect(slide, 0, 0, 13.333, 0.06, accent, rounded=False)

    # Section tag pill
    pill = add_rect(slide, 0.5, 0.22, 3.6, 0.34, C_CARD, border_color=accent, border_pt=1.0, rounded=True)
    tf = pill.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = section_tag.upper()
    r.font.name = FONT_MONO
    r.font.size = Pt(12)
    r.font.bold = True
    r.font.color.rgb = accent

    # Slide title (26pt bold)
    add_textbox(slide, 0.5, 0.62, 12.3, 0.58, title, font_pt=26, color=C_WHITE, bold=True)

    # Divider under title
    add_rect(slide, 0.5, 1.24, 12.33, 0.025, C_BORDER, rounded=False)

    # Footer bar
    add_rect(slide, 0.5, 7.08, 12.33, 0.015, C_BORDER, rounded=False)
    add_textbox(slide, 0.5, 7.12, 9.5, 0.30, footer_left, font_pt=12, color=C_MUTED)
    add_textbox(slide, 10.5, 7.12, 2.33, 0.30, page_label, font_pt=12, color=accent, bold=True, align=PP_ALIGN.RIGHT, font_name=FONT_MONO)


def add_kpi_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    value: str,
    label: str,
    sublabel: str,
    accent: RGBColor = C_CYAN,
) -> None:
    add_rect(slide, left, top, width, height, C_CARD, border_color=C_BORDER, border_pt=1.2, rounded=True)
    add_rect(slide, left, top, width, 0.08, accent, rounded=False)
    add_textbox(slide, left + 0.16, top + 0.18, width - 0.32, 0.65, value, font_pt=30, color=accent, bold=True, align=PP_ALIGN.CENTER, font_name=FONT_MONO)
    add_textbox(slide, left + 0.14, top + 0.85, width - 0.28, 0.45, label, font_pt=18, color=C_WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_textbox(slide, left + 0.14, top + 1.32, width - 0.28, height - 1.42, sublabel, font_pt=15, color=C_MUTED, align=PP_ALIGN.CENTER)


def add_bullet_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str,
    bullets: Sequence[str],
    accent: RGBColor = C_CYAN,
    body_pt: float = 18,
    title_pt: float = 19,
) -> None:
    add_rect(slide, left, top, width, height, C_CARD, border_color=C_BORDER, border_pt=1.1, rounded=True)
    add_rect(slide, left, top, 0.09, height, accent, rounded=False)
    add_textbox(slide, left + 0.22, top + 0.12, width - 0.32, 0.44, title, font_pt=title_pt, color=accent, bold=True)

    tb = slide.shapes.add_textbox(Inches(left + 0.22), Inches(top + 0.56), Inches(width - 0.34), Inches(height - 0.66))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)

    for i, item in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(4)
        p.line_spacing = 1.08
        # Support "Bold lead: rest" formatting cleanly
        if ":" in item and not item.startswith("http"):
            lead, rest = item.split(":", 1)
            r0 = p.add_run()
            r0.text = "• " + lead + ":"
            r0.font.name = FONT_UI
            r0.font.size = Pt(body_pt)
            r0.font.bold = True
            r0.font.color.rgb = C_WHITE
            r1 = p.add_run()
            r1.text = rest
            r1.font.name = FONT_UI
            r1.font.size = Pt(body_pt)
            r1.font.color.rgb = C_TEXT
        else:
            r = p.add_run()
            r.text = "• " + item
            r.font.name = FONT_UI
            r.font.size = Pt(body_pt)
            r.font.color.rgb = C_TEXT


def add_image_frame(
    slide,
    img_path: Path,
    left: float,
    top: float,
    max_w: float,
    max_h: float,
    caption: str = "",
    white_bg: bool = True,
    border_color: RGBColor = C_BORDER,
) -> None:
    cap_h = 0.34 if caption else 0.0
    box_h = max_h - cap_h
    bg_col = C_WHITE if white_bg else C_CARD_DARK
    add_rect(slide, left, top, max_w, box_h, bg_col, border_color=border_color, border_pt=1.2, rounded=True)

    pad = 0.08
    avail_w = max_w - 2 * pad
    avail_h = box_h - 2 * pad

    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = min(avail_w / iw, avail_h / ih)
    disp_w = iw * ratio
    disp_h = ih * ratio
    x = left + (max_w - disp_w) / 2
    y = top + (box_h - disp_h) / 2
    slide.shapes.add_picture(str(img_path), Inches(x), Inches(y), width=Inches(disp_w), height=Inches(disp_h))

    if caption:
        add_textbox(slide, left, top + box_h + 0.03, max_w, cap_h, caption, font_pt=13, color=C_MUTED, italic=True, align=PP_ALIGN.CENTER)


def add_styled_table(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    headers: Sequence[str],
    rows: Sequence[Sequence[str]],
    col_widths: Optional[Sequence[float]] = None,
    highlight_rows: Optional[Sequence[int]] = None,
    font_pt: float = 16,
) -> None:
    n_rows = len(rows) + 1
    n_cols = len(headers)
    tbl_shape = slide.shapes.add_table(n_rows, n_cols, Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = tbl_shape.table

    if col_widths:
        for i, cw in enumerate(col_widths):
            tbl.columns[i].width = Inches(cw)

    hl_set = set(highlight_rows or [])

    # Header row
    for c_idx, h in enumerate(headers):
        cell = tbl.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_HDR_BG
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Inches(0.08)
        cell.margin_right = Inches(0.08)
        cell.margin_top = Inches(0.04)
        cell.margin_bottom = Inches(0.04)
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER if c_idx > 0 else PP_ALIGN.LEFT
        r = p.add_run()
        r.text = h
        r.font.name = FONT_UI
        r.font.size = Pt(font_pt)
        r.font.bold = True
        r.font.color.rgb = C_CYAN

    # Data rows
    for r_idx, row in enumerate(rows):
        is_hl = r_idx in hl_set
        bg = C_EMERALD_BG if is_hl else (C_CARD if r_idx % 2 == 0 else C_ROW_ALT)
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx + 1, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.03)
            cell.margin_bottom = Inches(0.03)
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if c_idx > 0 else PP_ALIGN.LEFT
            r = p.add_run()
            r.text = str(val)
            r.font.name = FONT_UI
            r.font.size = Pt(font_pt)
            r.font.bold = is_hl or (c_idx == 0)
            r.font.color.rgb = C_WHITE if is_hl else C_TEXT


def export_pdf_and_previews(pptx_path: Path, pdf_path: Path, preview_dir: Optional[Path] = None, preview_slides: Sequence[int] = ()) -> None:
    """Export 16:9 vector PDF (and optional slide PNG previews) via Microsoft PowerPoint COM."""
    pptx_abs = str(pptx_path.resolve())
    pdf_abs = str(pdf_path.resolve())
    preview_cmds = ""
    if preview_dir and preview_slides:
        preview_dir.mkdir(parents=True, exist_ok=True)
        for s_idx in preview_slides:
            png_abs = str((preview_dir / f"slide_{s_idx:02d}.png").resolve())
            preview_cmds += f"\n    $pres.Slides.Item({s_idx}).Export('{png_abs}', 'PNG', 1600, 900)"

    ps = f"""
$ErrorActionPreference = 'Stop'
$ppt = New-Object -ComObject PowerPoint.Application
try {{
    $pres = $ppt.Presentations.Open('{pptx_abs}', $true, $false, $false)
    $pres.SaveAs('{pdf_abs}', 32){preview_cmds}
    $pres.Close()
}} finally {{
    $ppt.Quit()
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($ppt) | Out-Null
}}
"""
    res = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, timeout=120)
    if res.returncode != 0:
        raise RuntimeError(f"PowerPoint COM PDF export failed: {res.stderr.strip()}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build FA26AI50 Final Defense PPTX + PDF.")
    parser.add_argument("--lang", choices=["en", "vi"], default="en")
    parser.add_argument("--media-dir", default="Review_3/media")
    parser.add_argument("--out-pptx", required=True)
    parser.add_argument("--out-pdf", required=True)
    parser.add_argument("--preview-dir", default="")
    parser.add_argument("--demo-video", default="", help="Optional MP4 video to embed on Slide 20")
    args = parser.parse_args()

    from defense_slides_content import build_all_slides

    prs = new_presentation()
    demo_video = Path(args.demo_video) if args.demo_video else None
    build_all_slides(prs, media_dir=Path(args.media_dir), lang=args.lang, demo_video=demo_video)

    out_pptx = Path(args.out_pptx)
    out_pdf = Path(args.out_pdf)
    out_pptx.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_pptx))
    print(f"[DONE] Saved PPTX ({len(prs.slides)} slides): {out_pptx}")

    preview_dir = Path(args.preview_dir) if args.preview_dir else None
    preview_slides = (1, 3, 6, 10, 13, 17, 20, 25) if preview_dir else ()
    export_pdf_and_previews(out_pptx, out_pdf, preview_dir=preview_dir, preview_slides=preview_slides)
    print(f"[DONE] Exported PDF: {out_pdf}")


if __name__ == "__main__":
    main()
