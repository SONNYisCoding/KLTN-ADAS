import os

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <!-- KaTeX CSS & JS -->
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.10/dist/katex.min.css">
    <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.10/dist/katex.min.js"></script>
    <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.10/dist/contrib/auto-render.min.js"
            onload="renderMathInElement(document.body, {{
                delimiters: [
                    {{left: '$$', right: '$$', display: true}},
                    {{left: '$', right: '$', display: false}}
                ],
                throwOnError : false
            }});"></script>
    <!-- Marked.js for Markdown parsing -->
    <script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            line-height: 1.65;
            background-color: #0d1117;
            color: #c9d1d9;
            max-width: 1000px;
            margin: 0 auto;
            padding: 32px 24px;
        }}
        #content {{
            background: #161b22;
            padding: 40px;
            border-radius: 8px;
            border: 1px solid #30363d;
            box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        }}
        h1, h2, h3, h4 {{
            color: #58a6ff;
            border-bottom: 1px solid #30363d;
            padding-bottom: 0.3em;
        }}
        h1 {{ font-size: 2em; }}
        h2 {{ font-size: 1.5em; margin-top: 24px; }}
        h3 {{ font-size: 1.25em; border-bottom: none; }}
        a {{ color: #58a6ff; text-decoration: none; }}
        a:hover {{ text-decoration: underline; }}
        blockquote {{
            margin: 0;
            padding: 0 1em;
            color: #8b949e;
            border-left: 0.25em solid #30363d;
            background: #0d1117;
            border-radius: 4px;
        }}
        table {{
            border-collapse: collapse;
            width: 100%;
            margin: 16px 0;
            display: block;
            overflow-x: auto;
        }}
        th, td {{
            border: 1px solid #30363d;
            padding: 8px 14px;
            text-align: left;
        }}
        th {{
            background-color: #21262d;
            color: #f0f6fc;
        }}
        tr:nth-child(even) {{
            background-color: #161b22;
        }}
        tr:nth-child(odd) {{
            background-color: #0d1117;
        }}
        code {{
            background-color: rgba(110,118,129,0.4);
            padding: 0.2em 0.4em;
            border-radius: 6px;
            font-size: 85%;
            font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, monospace;
        }}
        pre code {{
            display: block;
            padding: 16px;
            overflow-x: auto;
            background-color: #0d1117;
            border: 1px solid #30363d;
        }}
        .katex {{ font-size: 1.1em; }}
        .katex-display {{ margin: 1em 0; overflow-x: auto; overflow-y: hidden; }}
    </style>
</head>
<body>
    <div id="content"></div>
    <script id="raw-markdown" type="text/markdown">
{markdown_content}
</script>
    <script>
        const raw = document.getElementById('raw-markdown').textContent;
        document.getElementById('content').innerHTML = marked.parse(raw);
    </script>
</body>
</html>
"""

DOCS = [
    {
        "md": r"e:\KLTN-ADAS\reference\TAI_LIEU_DOI_CHUNG_CHI_TIET_PHAN_HE_1_OBJECT_DETECTION_TRACKING.md",
        "html": r"e:\KLTN-ADAS\reference\TAI_LIEU_DOI_CHUNG_CHI_TIET_PHAN_HE_1_OBJECT_DETECTION_TRACKING.html",
        "title": "Tài liệu Đối chứng Học thuật Chi tiết — Phân hệ 1: Object Detection & Tracking"
    },
    {
        "md": r"e:\KLTN-ADAS\reference\TAI_LIEU_DOI_CHUNG_CHI_TIET_PHAN_HE_2_LANE_DETECTION.md",
        "html": r"e:\KLTN-ADAS\reference\TAI_LIEU_DOI_CHUNG_CHI_TIET_PHAN_HE_2_LANE_DETECTION.html",
        "title": "Tài liệu Đối chứng Học thuật Chi tiết — Phân hệ 2: Lane Detection & LDW"
    },
    {
        "md": r"e:\KLTN-ADAS\reference\TAI_LIEU_DOI_CHUNG_CHI_TIET_PHAN_HE_3_MONOCULAR_DEPTH_TTC.md",
        "html": r"e:\KLTN-ADAS\reference\TAI_LIEU_DOI_CHUNG_CHI_TIET_PHAN_HE_3_MONOCULAR_DEPTH_TTC.html",
        "title": "Tài liệu Đối chứng Học thuật Chi tiết — Phân hệ 3: Monocular Depth & TTC"
    },
    {
        "md": r"e:\KLTN-ADAS\reference\TAI_LIEU_DOI_CHUNG_CHI_TIET_HE_THONG_TICH_HOP_MASTER_PIPELINE.md",
        "html": r"e:\KLTN-ADAS\reference\TAI_LIEU_DOI_CHUNG_CHI_TIET_HE_THONG_TICH_HOP_MASTER_PIPELINE.html",
        "title": "Tài liệu Đối chứng Học thuật Chi tiết — Hệ thống Tích hợp Toàn diện (Master Pipeline)"
    },
    {
        "md": r"e:\KLTN-ADAS\reference_quan\PHAN_TICH_CHUYEN_SAU_KIEN_TRUC_UFLDV2_VA_TRONG_SO_CULANE_RES18.md",
        "html": r"e:\KLTN-ADAS\reference_quan\PHAN_TICH_CHUYEN_SAU_KIEN_TRUC_UFLDV2_VA_TRONG_SO_CULANE_RES18.html",
        "title": "Phân Tích Chuyên Sâu Kiến Trúc Mạng UFLDv2 và Giải Phẫu Trọng Số culane_res18.pth"
    },
    {
        "md": r"e:\KLTN-ADAS\reference_quan\THIET_KE_THUAT_TOAN_BAM_LAN_ROBUST_VA_DAP_UNG_ISO17361.md",
        "html": r"e:\KLTN-ADAS\reference_quan\THIET_KE_THUAT_TOAN_BAM_LAN_ROBUST_VA_DAP_UNG_ISO17361.html",
        "title": "Thiết Kế Thuật Toán Bám Làn Robust & Chuẩn Hóa Cảnh Báo An Toàn ISO 17361"
    },
    {
        "md": r"e:\KLTN-ADAS\reference_quan\THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md",
        "html": r"e:\KLTN-ADAS\reference_quan\THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.html",
        "title": "Thiết Kế Master Notebook Thực Nghiệm Độc Lập & Replay Toàn Diện: Phân Hệ 2"
    },
    {
        "md": r"e:\KLTN-ADAS\reference_quan\TRICH_XUAT_MA_TRAN_NEO_THUC_NGHIEM_KITTI_UFLDV2.md",
        "html": r"e:\KLTN-ADAS\reference_quan\TRICH_XUAT_MA_TRAN_NEO_THUC_NGHIEM_KITTI_UFLDV2.html",
        "title": "Thiết Kế Mã Nguồn: Trích Xuất Ma Trận Dải Neo Thực Nghiệm UFLDv2 Trên KITTI"
    },
    {
        "md": r"e:\KLTN-ADAS\reference_quan\PHAN_TICH_HINH_HOC_PHOI_CANH_VA_DO_DO_LECH_LAN_ISO17361.md",
        "html": r"e:\KLTN-ADAS\reference_quan\PHAN_TICH_HINH_HOC_PHOI_CANH_VA_DO_DO_LECH_LAN_ISO17361.html",
        "title": "Phân Tích Hình Học Phối Cảnh, Tiền Xử Lý Ảnh và Đối Chuẩn Đo Đạc Chệch Làn ISO 17361"
    },
    {
        "md": r"e:\KLTN-ADAS\ANSWER_QUESTIONS_REVIEW_2.md",
        "html": r"e:\KLTN-ADAS\ANSWER_QUESTIONS_REVIEW_2.html",
        "title": "Tài Liệu Trả Lời Các Câu Hỏi Hội Đồng Review 2 (Kèm Kế Hoạch Dự Án Mới)"
    },
    {
        "md": r"e:\KLTN-ADAS\BAO_CAO_KIEM_TRA_KHOI_LUONG_TASK2_TRUOC_REVIEW_2.md",
        "html": r"e:\KLTN-ADAS\BAO_CAO_KIEM_TRA_KHOI_LUONG_TASK2_TRUOC_REVIEW_2.html",
        "title": "Báo Cáo Kiểm Tra Khối Lượng Task 2 Trước Review Lần 2"
    }
]

def sync_all():
    for item in DOCS:
        md_path = item["md"]
        html_path = item["html"]
        title = item["title"]
        if os.path.exists(md_path):
            with open(md_path, "r", encoding="utf-8") as f:
                md_content = f.read()
            html_content = HTML_TEMPLATE.format(title=title, markdown_content=md_content)
            with open(html_path, "w", encoding="utf-8") as f:
                f.write(html_content)
            print(f"Synced: {os.path.basename(md_path)} -> {os.path.basename(html_path)}")
        else:
            print(f"Skipped (not found): {md_path}")

if __name__ == "__main__":
    sync_all()
