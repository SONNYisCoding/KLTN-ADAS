import os
import sys
import hashlib

def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    root = r"j:\Capstone\KLTN-ADAS\Phân chia\Khang"
    out_file = r"j:\Capstone\KLTN-ADAS\reference_khang\FULL_SOURCE_BUNDLE_KHANG.md"

    files_to_pack = []
    for dp, _, fns in os.walk(root):
        if any(x in dp for x in ['.pytest_cache', '__pycache__', '.git', 'artifacts']):
            continue
        for fn in fns:
            if fn.endswith(('.py', '.yaml', '.yml', '.ps1', '.sh', '.toml', '.md', '.ipynb')) and not fn.endswith('.jsonl') and not fn.endswith('.json'):
                fp = os.path.join(dp, fn)
                rel = os.path.relpath(fp, root).replace('\\', '/')
                files_to_pack.append((rel, fp))

    files_to_pack.sort()

    with open(out_file, 'w', encoding='utf-8') as out:
        out.write("# BỘ MÃ NGUỒN ĐẦY ĐỦ VÀ HƯỚNG DẪN TỰ ĐỘNG PHỤC DỰNG 100% - NHÁNH KHANG (FULL SOURCE BUNDLE KHANG)\n\n")
        out.write("> **CAM KẾT CHÍNH XÁC 100%**: Tài liệu này chứa NGUYÊN VĂN toàn bộ mã nguồn, file cấu hình, script kiểm thử và test suite của nhánh Khang trong `Phân chia/Khang`.\n")
        out.write("> Bất kỳ AI Agent hoặc kỹ sư nào ở một project/workspace mới KHÔNG CẦN PHỎNG ĐOÁN. Chỉ cần chạy script tự động ở Mục 1 để tái tạo chính xác từng file và từng dòng code cho nhánh Depth & TTC.\n\n")

        out.write("## 1. SCRIPT TỰ ĐỘNG BUNG MÃ NGUỒN (SELF-EXTRACTOR SCRIPT)\n\n")
        out.write("Lưu đoạn mã Python dưới đây thành file `restore_bundle_khang.py` tại thư mục gốc của project và thực thi:\n\n")
        out.write("```python\n")
        out.write("# restore_bundle_khang.py\n")
        out.write("import os\n\n")
        out.write("def extract_all(bundle_file='FULL_SOURCE_BUNDLE_KHANG.md'):\n")
        out.write("    with open(bundle_file, 'r', encoding='utf-8') as f:\n")
        out.write("        content = f.read()\n\n")
        out.write("    repo_marker = '==== REPOSITORY_PAYLOAD_START ===='\n")
        out.write("    content = content.split(repo_marker)[-1]\n\n")
        out.write("    blocks = content.split('=== START FILE: ')[1:]\n")
        out.write("    print(f'Tìm thấy {len(blocks)} files trong bundle Khang...')\n\n")
        out.write("    for b in blocks:\n")
        out.write("        rel_path = b.split(' ===')[0].strip()\n")
        out.write("        raw_content = b.split('--- RAW CONTENT BEGIN ---\\n')[1].split('\\n--- RAW CONTENT END ---')[0]\n")
        out.write("        os.makedirs(os.path.dirname(rel_path), exist_ok=True)\n")
        out.write("        with open(rel_path, 'w', encoding='utf-8', newline='\\n') as out_f:\n")
        out.write("            out_f.write(raw_content)\n")
        out.write("        print(f'  [RESTORED] {rel_path}')\n\n")
        out.write("    print('Phục dựng thành công 100% cho nhánh Khang!')\n\n")
        out.write("if __name__ == '__main__':\n")
        out.write("    extract_all()\n")
        out.write("```\n\n")
        out.write("---\n\n")

        out.write("## 2. DANH MỤC VÀ NGUYÊN VĂN NỘI DUNG TỪNG FILE\n\n")
        out.write("==== REPOSITORY_PAYLOAD_START ====\n\n")

        for rel, fp in files_to_pack:
            with open(fp, 'r', encoding='utf-8', errors='replace') as sf:
                raw = sf.read()
            h = hashlib.sha256(raw.encode('utf-8')).hexdigest()

            out.write(f"=== START FILE: {rel} ===\n")
            out.write(f"- **Đường dẫn**: `{rel}`\n")
            out.write(f"- **Dung lượng**: {len(raw)} ký tự ({len(raw.encode('utf-8'))} bytes)\n")
            out.write(f"- **SHA-256**: `{h}`\n\n")
            out.write("--- RAW CONTENT BEGIN ---\n")
            out.write(raw)
            out.write("\n--- RAW CONTENT END ---\n\n---\n\n")

    print(f"DONE. Total packed for Khang: {len(files_to_pack)} files.")

if __name__ == '__main__':
    main()
