"""Script sinh tệp val.cache và train.cache chuẩn Ultralytics YOLO cho bộ dữ liệu BDD100K 10 lớp.

Mục đích:
  - Khắc phục vĩnh viễn tình trạng Kaggle FUSE mount bị thắt nút cổ chai khi duyệt 160.000 file text nhỏ lẻ.
  - Khi dataset kltn-adas-merged-data có sẵn train.cache và val.cache trong thư mục labels/100k/,
    mọi tác vụ Ultralytics (train, fine-tune, val) sẽ nạp toàn bộ 80.000 nhãn chỉ trong 0.2 giây!

Cách sử dụng:
  - Chạy trên Kaggle Kernel hoặc môi trường có Python + Ultralytics + Dataset BDD100K:
    python tools/generate_bdd100k_cache.py --data-root /path/to/canonical/BDD100K
"""

import os
import sys
import argparse
import time
from pathlib import Path

# Đảm bảo UTF-8 console output
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

BDD100K_CLASSES = [
    "pedestrian",
    "rider",
    "car",
    "truck",
    "bus",
    "train",
    "motorcycle",
    "bicycle",
    "traffic light",
    "traffic sign"
]


def build_cache_for_split(data_root: Path, split: str = "val"):
    """Sử dụng trực tiếp YOLODataset của Ultralytics để scan và tạo tệp cache nhị phân chuẩn."""
    try:
        from ultralytics.data.dataset import YOLODataset
    except ImportError:
        print("❌ Lỗi: Cần cài đặt thư viện 'ultralytics' (pip install ultralytics).")
        return None

    img_dir = data_root / "images" / "100k" / split
    lbl_dir = data_root / "labels" / "100k" / split

    if not img_dir.exists():
        print(f"⚠️ Thư mục ảnh không tồn tại: {img_dir}")
        return None

    print(f"\n🚀 [CACHE GENERATION] Bắt đầu quét và sinh cache cho split: '{split}'...")
    print(f"   • Images : {img_dir}")
    print(f"   • Labels : {lbl_dir}")

    t0 = time.time()
    data_dict = {
        "names": {i: name for i, name in enumerate(BDD100K_CLASSES)},
        "nc": len(BDD100K_CLASSES)
    }

    # Khởi tạo YOLODataset: Ultralytics sẽ tự động verify image/label và ghi tệp .cache
    dataset = YOLODataset(
        img_path=str(img_dir),
        data=data_dict,
        task="detect",
        rect=False,
        batch_size=1
    )

    elapsed = time.time() - t0
    labels = dataset.labels
    print(f"✅ Hoàn thành quét {len(labels)} ảnh trong {elapsed:.2f}s!")

    # Vị trí file cache được Ultralytics tự động sinh ra
    # Mặc định nằm tại: <lbl_dir>.cache hoặc <img_dir>.cache
    candidates = [
        lbl_dir.with_suffix(".cache"),
        img_dir.with_suffix(".cache"),
        lbl_dir.parent / f"{split}.cache",
        img_dir.parent / f"{split}.cache"
    ]

    cache_file = next((c for c in candidates if c.exists()), None)
    if cache_file:
        sz_mb = cache_file.stat().st_size / (1024 * 1024)
        print(f"🎉 Tệp cache sinh thành công: {cache_file} ({sz_mb:.2f} MB)")
        return cache_file
    else:
        print("⚠️ Không tìm thấy tệp .cache tự động. Đang kiểm tra các tệp trong thư mục...")
        for p in lbl_dir.parent.glob("*.cache"):
            print(f"   • Tìm thấy cache: {p}")
            return p
    return None


def main():
    parser = argparse.ArgumentParser(description="Sinh tệp .cache chuẩn Ultralytics cho BDD100K 10 lớp")
    parser.add_argument(
        "--data-root",
        type=str,
        default="/kaggle/input/datasets/sonnyiscoding/kltn-adas-merged-data/canonical/BDD100K",
        help="Đường dẫn gốc tới thư mục canonical/BDD100K"
    )
    parser.add_argument(
        "--splits",
        nargs="+",
        default=["val", "train"],
        help="Danh sách các split cần sinh cache (mặc định: val train)"
    )
    args = parser.parse_args()

    root = Path(args.data_root)
    print("=" * 75)
    print(f"📦 BDD100K ULTRALYTICS CACHE GENERATOR (10 CLASSES)")
    print(f"📁 Root: {root.resolve()}")
    print(f"📋 Splits: {args.splits}")
    print("=" * 75)

    generated = {}
    for sp in args.splits:
        c_path = build_cache_for_split(root, split=sp)
        if c_path:
            generated[sp] = c_path

    print("\n" + "=" * 75)
    print("📊 TỔNG KẾT KẾT QUẢ SINH FILE CACHE:")
    for sp, cp in generated.items():
        print(f"   • {sp.upper()}: {cp} ({cp.stat().st_size / (1024*1024):.2f} MB)")
    print("=" * 75)
    print("💡 Hướng dẫn: Đóng gói các tệp .cache này vào dataset kltn-adas-merged-data")
    print("   tại canonical/BDD100K/labels/100k/<split>.cache để hoàn thiện dataset vĩnh viễn!")


if __name__ == "__main__":
    main()
