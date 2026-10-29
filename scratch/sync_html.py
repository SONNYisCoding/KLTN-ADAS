from markdown_it import MarkdownIt
from pathlib import Path

def sync_doc(md_name, html_name, title):
    base_dir = Path(r"e:\KLTN-ADAS\reference_quan")
    md_path = base_dir / md_name
    html_path = base_dir / html_name
    
    if not md_path.exists():
        print(f"File not found: {md_path}")
        return
        
    with open(md_path, "r", encoding="utf-8") as f:
        md_content = f.read()

    md = MarkdownIt().enable('table')
    html_body = md.render(md_content)

    html_doc = """<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <title>""" + title + """</title>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; line-height: 1.6; padding: 30px; max-width: 1200px; margin: 0 auto; color: #24292e; }
        pre { background-color: #f6f8fa; padding: 16px; border-radius: 6px; overflow-x: auto; font-family: Consolas, 'Liberation Mono', Menlo, Courier, monospace; font-size: 13px; }
        code { font-family: Consolas, 'Liberation Mono', Menlo, Courier, monospace; font-size: 13px; background-color: rgba(27,31,35,0.05); padding: 0.2em 0.4em; border-radius: 3px; }
        table { border-collapse: collapse; width: 100%; margin: 20px 0; }
        th, td { border: 1px solid #dfe2e5; padding: 8px 12px; text-align: left; }
        th { background-color: #f6f8fa; }
        blockquote { border-left: 4px solid #dfe2e5; color: #6a737d; padding: 0 1em; margin: 0; }
        h1, h2, h3, h4 { border-bottom: 1px solid #eaecef; padding-bottom: 0.3em; }
    </style>
</head>
<body>
""" + html_body + """
</body>
</html>"""

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_doc)
    print(f"Synchronized: {html_name} ({html_path.stat().st_size} bytes)")

sync_doc("THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md", "THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.html", "Thiết Kế Master Notebook Replay Phân Hệ 2 v2.0")
sync_doc("PHAN_TICH_HINH_HOC_PHOI_CANH_VA_DO_DO_LECH_LAN_ISO17361.md", "PHAN_TICH_HINH_HOC_PHOI_CANH_VA_DO_DO_LECH_LAN_ISO17361.html", "Phân Tích Hình Học Phối Cảnh & Đo Độ Lệch Làn ISO 17361 v2.0")
sync_doc("PHAN_TICH_HINH_HOC_PHOI_CANH_VA_DO_DO_LECH_LAN_ISO17361_V1_LEGACY.md", "PHAN_TICH_HINH_HOC_PHOI_CANH_VA_DO_DO_LECH_LAN_ISO17361_V1_LEGACY.html", "Phân Tích Hình Học Phối Cảnh & Đo Độ Lệch Làn ISO 17361 v1.0 Legacy")
