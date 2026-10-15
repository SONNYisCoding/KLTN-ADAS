import os
import sys
import json
import tarfile
import zipfile
import hashlib
import shutil
from pathlib import Path

def compute_sha256(filepath):
    hasher = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            hasher.update(chunk)
    return hasher.hexdigest()

def main():
    if sys.platform == "win32":
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")
    print("=== BAT DAU TAO DATASET KLTN-ADAS-CULANE-SPLIT & CACHE ===")
    
    # 1. Định nghĩa đường dẫn
    source_tar = Path(r"H:\.shortcut-targets-by-id\1mSLgwVTiaUMAb4AVOWwlCD5JcWdrwpvu\CULane\list.tar.gz")
    local_dir = Path(r"e:\KLTN-ADAS\Data\kltn-adas-culane-split")
    local_zip = Path(r"e:\KLTN-ADAS\Data\kltn-adas-culane-split.zip")
    
    gdrive_dir = Path(r"H:\My Drive\KLTN-ADAS\Data\kltn-adas-culane-split")
    gdrive_zip = Path(r"H:\My Drive\KLTN-ADAS\Data\kltn-adas-culane-split.zip")
    
    if not source_tar.exists():
        print(f"LỖI: Không tìm thấy file nguồn tại {source_tar}")
        sys.exit(1)
        
    local_dir.mkdir(parents=True, exist_ok=True)
    
    # 2. Trích xuất các tệp từ list.tar.gz
    print(f"1. Đang trích xuất từ {source_tar}...")
    scenarios_data = {}
    extracted_files = []
    
    scenario_mapping = {
        "test0_normal.txt": ("normal", "Bình thường"),
        "test1_crowd.txt": ("crowd", "Đông đúc / Kẹt xe"),
        "test2_hlight.txt": ("dazzle_light", "Chói đèn / High light"),
        "test3_shadow.txt": ("shadow", "Bóng râm"),
        "test4_noline.txt": ("no_line", "Mất vạch kẻ đường"),
        "test5_arrow.txt": ("arrow", "Mũi tên chỉ hướng"),
        "test6_curve.txt": ("curve", "Đường cong gắt"),
        "test7_cross.txt": ("crossroad", "Ngã tư / Giao lộ"),
        "test8_night.txt": ("night", "Ban đêm")
    }
    
    with tarfile.open(source_tar, "r:gz") as tar:
        for member in tar.getmembers():
            fname = Path(member.name).name
            if member.isfile():
                # Trích xuất 9 test splits và 3 main splits (train, val, test)
                if "test_split" in member.name or fname in ["train.txt", "val.txt", "test.txt"]:
                    dest_file = local_dir / fname
                    with tar.extractfile(member) as f_in, open(dest_file, "wb") as f_out:
                        content = f_in.read()
                        f_out.write(content)
                    
                    lines = [line.strip() for line in content.decode("utf-8", errors="ignore").splitlines() if line.strip()]
                    extracted_files.append((fname, len(lines), len(content)))
                    
                    if fname in scenario_mapping:
                        sc_key, sc_desc = scenario_mapping[fname]
                        scenarios_data[sc_key] = {
                            "filename": fname,
                            "description": sc_desc,
                            "count": len(lines),
                            "samples": lines
                        }
                        print(f"   + Đã trích xuất {fname:<18}: {len(lines):>5} mẫu ({sc_desc})")
                    else:
                        print(f"   + Đã trích xuất {fname:<18}: {len(lines):>5} mẫu (Split chung)")

    # 3. Tạo Tệp Cache JSON Nạp Nhanh (culane_split_cache.json)
    print("\n2. Đang tạo tệp cache nạp nhanh culane_split_cache.json...")
    cache_path = local_dir / "culane_split_cache.json"
    cache_payload = {
        "dataset_name": "kltn-adas-culane-split",
        "description": "Cache nạp nhanh 9 kịch bản kiểm thử CULane Benchmark phục vụ nghiên cứu ADAS",
        "version": "1.0.0",
        "total_test_samples": sum(v["count"] for v in scenarios_data.values()),
        "scenarios": {k: {"filename": v["filename"], "description": v["description"], "count": v["count"], "samples": v["samples"]} for k, v in scenarios_data.items()}
    }
    with open(cache_path, "w", encoding="utf-8") as f:
        json.dump(cache_payload, f, ensure_ascii=False, indent=2)
    print(f"   -> Đã tạo cache: {cache_path} ({cache_path.stat().st_size:,} bytes)")

    # 4. Tạo metadata tóm tắt dataset_manifest.json
    manifest_path = local_dir / "dataset_manifest.json"
    manifest_payload = {
        "dataset_name": "kltn-adas-culane-split",
        "author": "KLTN-ADAS Team",
        "total_scenarios": len(scenarios_data),
        "total_test_samples": sum(v["count"] for v in scenarios_data.values()),
        "scenario_summary": {k: {"filename": v["filename"], "description": v["description"], "count": v["count"]} for k, v in scenarios_data.items()}
    }
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest_payload, f, ensure_ascii=False, indent=2)

    # 5. Tạo README.md hướng dẫn sử dụng
    readme_path = local_dir / "README.md"
    readme_content = f"""# KLTN-ADAS CULane 9 Scenario Splits & Cache

Bộ dữ liệu phân chia chuẩn hóa 9 kịch bản kiểm thử cho bài toán Lane Detection trên bộ dữ liệu **CULane Benchmark**.

## 1. Thống Kê 9 Kịch Bản Thực Nghiệm
| STT | Mã Tệp | Tên Kịch Bản | Mô Tả | Số Lượng Khung Hình |
|:---:|:---|:---|:---|:---:|
| 1 | `test0_normal.txt` | `normal` | Điều kiện đường bình thường | 9,621 |
| 2 | `test1_crowd.txt` | `crowd` | Giao thông đông đúc, tắc đường | 8,113 |
| 3 | `test2_hlight.txt` | `dazzle_light` | Chói đèn xe ngược chiều / ánh sáng gắt | 486 |
| 4 | `test3_shadow.txt` | `shadow` | Bóng cây, bóng cầu che khuất | 930 |
| 5 | `test4_noline.txt` | `no_line` | Mất vạch kẻ đường hoặc vạch mờ | 4,067 |
| 6 | `test5_arrow.txt` | `arrow` | Mũi tên chỉ hướng trên mặt đường | 890 |
| 7 | `test6_curve.txt` | `curve` | Khúc cua bán kính hẹp / đường đèo | 422 |
| 8 | `test7_cross.txt` | `crossroad` | Ngã tư, giao lộ không có vạch dẫn hướng | 3,122 |
| 9 | `test8_night.txt` | `night` | Điều kiện ban đêm, thiếu sáng | 7,029 |
| **Tổng** | | | **Toàn bộ tập Test CULane** | **34,680** |

## 2. Cơ Chế Cache Nạp Nhanh Trong Python
Thay vì mở đọc từng file văn bản, sử dụng tệp `culane_split_cache.json` nạp tức thì trong 1 dòng lệnh:
```python
import json
with open("culane_split_cache.json", "r", encoding="utf-8") as f:
    cache = json.load(f)

# Lấy danh sách ảnh ban đêm:
night_images = cache["scenarios"]["night"]["samples"]
print(f"Tổng số ảnh kịch bản đêm: {{len(night_images)}}")
```
"""
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(readme_content)

    # 6. Tính toán mã băm SHA256SUMS.txt
    print("\n3. Đang tính toán bảng băm SHA256SUMS.txt...")
    sha_path = local_dir / "SHA256SUMS.txt"
    sha_lines = []
    for fpath in sorted(local_dir.glob("*")):
        if fpath.name != "SHA256SUMS.txt" and fpath.is_file():
            h = compute_sha256(fpath)
            sha_lines.append(f"{h}  {fpath.name}")
    with open(sha_path, "w", encoding="utf-8") as f:
        f.write("\n".join(sha_lines) + "\n")
    print(f"   -> Đã ghi {len(sha_lines)} mã băm vào {sha_path}")

    # 7. Đóng gói tệp ZIP hoàn chỉnh
    print(f"\n4. Đang nén thành gói lưu trữ duy nhất: {local_zip}...")
    with zipfile.ZipFile(local_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        for fpath in sorted(local_dir.glob("*")):
            if fpath.is_file():
                zf.write(fpath, arcname=fpath.name)
    print(f"   -> Gói nén thành công: {local_zip} ({local_zip.stat().st_size:,} bytes)")

    # 8. Đồng bộ sang Google Drive
    print(f"\n5. Đang đồng bộ sang Google Drive ({gdrive_dir})...")
    gdrive_dir.mkdir(parents=True, exist_ok=True)
    for fpath in local_dir.glob("*"):
        if fpath.is_file():
            shutil.copy2(fpath, gdrive_dir / fpath.name)
    shutil.copy2(local_zip, gdrive_zip)
    print(f"   -> Đồng bộ thành công sang {gdrive_dir} và {gdrive_zip}")

    print("\n=== HOÀN TẤT 100% CÔNG TÁC TẠO DATASET VÀ CACHE ===")

if __name__ == "__main__":
    main()
