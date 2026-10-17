import os
import hashlib
import csv
from pathlib import Path
# Thư mục gốc chuẩn bị đóng gói (nơi chứa thư mục canonical/)
STAGING_DIR = Path(r"H:\My Drive\KLTN-ADAS\Data\00_SHARED_INTEGRATION")
def generate_integrity_package(staging_dir: Path):
    print("🚀 Bắt đầu quét và tạo tệp niêm phong toàn vẹn cho Dataset...")
    
    inventory_rows = []
    sha256_lines = []
    
    # 1. Quét toàn bộ các tệp (loại trừ các file hệ thống và chính file hash)
    all_files = sorted([
        f for f in staging_dir.rglob("*") 
        if f.is_file() and f.name not in ["SHA256SUMS.txt", "package_inventory.csv", "desktop.ini", ".DS_Store"]
    ])
    
    print(f"📦 Phát hiện tổng cộng: {len(all_files):,} tệp tin cần niêm phong.")
    
    for idx, fpath in enumerate(all_files, 1):
        rel_path = fpath.relative_to(staging_dir).as_posix()
        size_bytes = fpath.stat().st_size
        inventory_rows.append((rel_path, size_bytes))
        
        # Tính SHA-256
        hasher = hashlib.sha256()
        with open(fpath, "rb") as f:
            while chunk := f.read(1048576): # 1MB buffer
                hasher.update(chunk)
        sha256_lines.append(f"{hasher.hexdigest()}  {rel_path}\n")
        
        if idx % 1000 == 0 or idx == len(all_files):
            print(f"   -> Đã tính toán xong: {idx:,} / {len(all_files):,} tệp...")
            
    # 2. Ghi file package_inventory.csv
    csv_path = staging_dir / "package_inventory.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f_csv:
        writer = csv.writer(f_csv)
        writer.writerow(["relative_path", "size_bytes"])
        writer.writerows(inventory_rows)
    print(f"✅ Đã tạo bảng kiểm kê: {csv_path.name}")
    
    # 3. Ghi file SHA256SUMS.txt
    sha_path = staging_dir / "SHA256SUMS.txt"
    with open(sha_path, "w", encoding="utf-8") as f_sha:
        f_sha.writelines(sha256_lines)
    print(f"✅ Đã tạo bảng mã băm: {sha_path.name}")
    print("🎉 Hoàn tất chuẩn bị! Thư mục đã sẵn sàng 100% để nén ZIP.")
if __name__ == "__main__":
    generate_integrity_package(STAGING_DIR)
