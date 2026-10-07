"""Convert BDD100K per-image JSON labels from bdd100k_labels.zip to YOLO format.

Standard 10 classes with canonical alias mapping:
  0: pedestrian  (aliases: person)
  1: rider
  2: car
  3: truck
  4: bus
  5: train
  6: motorcycle  (aliases: motor)
  7: bicycle     (aliases: bike)
  8: traffic light
  9: traffic sign
"""

import collections
import json
from pathlib import Path
import sys
import time
import zipfile

# Ensure UTF-8 output on Windows console
if sys.stdout.encoding.lower() != "utf-8":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

ZIP_PATH = Path(r"e:\KLTN_ADAS_LABEL_BDD100K\bdd100k_labels.zip")
OUTPUT_ROOT = Path(r"e:\KLTN_ADAS_LABEL_BDD100K")

BDD100K_CLASSES = (
    "pedestrian",
    "rider",
    "car",
    "truck",
    "bus",
    "train",
    "motorcycle",
    "bicycle",
    "traffic light",
    "traffic sign",
)
BDD100K_CLASS_TO_ID = {name: index for index, name in enumerate(BDD100K_CLASSES)}

BDD100K_CATEGORY_ALIASES = {
    "person": "pedestrian",
    "motor": "motorcycle",
    "bike": "bicycle",
}

IMG_WIDTH = 1280.0
IMG_HEIGHT = 720.0


def convert_box(box):
    if not isinstance(box, dict):
        return None
    try:
        x1 = float(box["x1"])
        y1 = float(box["y1"])
        x2 = float(box["x2"])
        y2 = float(box["y2"])
    except (KeyError, TypeError, ValueError):
        return None

    # Clip to image boundaries
    x1 = min(max(x1, 0.0), IMG_WIDTH)
    y1 = min(max(y1, 0.0), IMG_HEIGHT)
    x2 = min(max(x2, 0.0), IMG_WIDTH)
    y2 = min(max(y2, 0.0), IMG_HEIGHT)

    if x2 <= x1 or y2 <= y1:
        return None

    cx = ((x1 + x2) / 2.0) / IMG_WIDTH
    cy = ((y1 + y2) / 2.0) / IMG_HEIGHT
    w = (x2 - x1) / IMG_WIDTH
    h = (y2 - y1) / IMG_HEIGHT
    return cx, cy, w, h


def process_split(z, prefix, out_labels_dir):
    out_labels_dir.mkdir(parents=True, exist_ok=True)
    all_names = [n for n in z.namelist() if n.startswith(prefix) and n.endswith(".json")]
    all_names.sort()

    total = len(all_names)
    print(f"\n[INFO] Processing {prefix} ({total} files)...")
    t0 = time.time()

    stats = collections.Counter()
    class_counter = collections.Counter()
    empty_label_files = 0

    for idx, entry_name in enumerate(all_names, 1):
        raw_data = z.read(entry_name).decode("utf-8")
        payload = json.loads(raw_data)

        # File stem is the image UUID
        stem = Path(entry_name).stem
        txt_path = out_labels_dir / f"{stem}.txt"

        lines = []
        frames = payload.get("frames", [])
        for frame in frames:
            objects = frame.get("objects", [])
            for obj in objects:
                raw_cat = obj.get("category")
                if not raw_cat:
                    continue
                cat = BDD100K_CATEGORY_ALIASES.get(raw_cat, raw_cat)
                if cat not in BDD100K_CLASS_TO_ID:
                    stats["ignored_category"] += 1
                    continue
                box = obj.get("box2d")
                if not box:
                    continue
                converted = convert_box(box)
                if converted is None:
                    stats["invalid_or_zero_area_box"] += 1
                    continue
                class_id = BDD100K_CLASS_TO_ID[cat]
                cx, cy, w, h = converted
                lines.append((class_id, cx, cy, w, h))
                class_counter[cat] += 1
                stats["valid_boxes"] += 1

        lines.sort()
        content = "".join(f"{cid} {cx:.6f} {cy:.6f} {w:.6f} {h:.6f}\n" for cid, cx, cy, w, h in lines)
        txt_path.write_text(content, encoding="utf-8", newline="\n")

        if not lines:
            empty_label_files += 1

        if idx % 10000 == 0 or idx == total:
            elapsed = time.time() - t0
            speed = idx / elapsed if elapsed > 0 else 0
            print(f"  [{idx}/{total}] ({idx/total*100:.1f}%) in {elapsed:.1f}s - {speed:.1f} files/s")

    elapsed = time.time() - t0
    print(f"[OK] Done {prefix} in {elapsed:.1f}s.")
    return {
        "total_files": total,
        "empty_files": empty_label_files,
        "elapsed_s": round(elapsed, 2),
        "class_counts": dict(class_counter.most_common()),
        "stats": dict(stats),
    }


def main():
    print("=" * 60)
    print("[START] BAT DAU CHUYEN DOI BDD100K LABELS SANG YOLO DAY DU 10 LOP")
    print(f"[SOURCE] Nguon: {ZIP_PATH}")
    print(f"[TARGET] Dich: {OUTPUT_ROOT}")
    print("=" * 60)

    with zipfile.ZipFile(ZIP_PATH, "r") as z:
        # Standard labels directory structure
        train_labels_dir = OUTPUT_ROOT / "labels" / "train"
        val_labels_dir = OUTPUT_ROOT / "labels" / "val"

        train_res = process_split(z, "100k/train/", train_labels_dir)
        val_res = process_split(z, "100k/val/", val_labels_dir)

    # Save summary report
    report = {
        "classes": list(BDD100K_CLASSES),
        "aliases": BDD100K_CATEGORY_ALIASES,
        "image_size": {"width": int(IMG_WIDTH), "height": int(IMG_HEIGHT)},
        "train": train_res,
        "val": val_res,
    }
    report_path = OUTPUT_ROOT / "conversion_report.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[REPORT] Da luu bao cao tai: {report_path}")

    # Pack into zip for Kaggle upload
    zip_out = OUTPUT_ROOT / "bdd100k_labels_10classes.zip"
    print(f"\n[ZIP] Dang nen toan bo nhan vao: {zip_out}...")
    t0 = time.time()
    with zipfile.ZipFile(zip_out, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z_out:
        for split, ldir in [("train", train_labels_dir), ("val", val_labels_dir)]:
            for f in ldir.glob("*.txt"):
                # Pack both: labels/train/*.txt and train/labels/*.txt for maximum compatibility
                z_out.write(f, arcname=f"labels/{split}/{f.name}")
                z_out.write(f, arcname=f"{split}/labels/{f.name}")
        z_out.write(report_path, arcname="conversion_report.json")

    zip_size_mb = zip_out.stat().st_size / (1024 * 1024)
    print(f"[DONE] Hoan tat dong goi! Kich thuoc: {zip_size_mb:.2f} MB trong {time.time() - t0:.1f}s")
    print("=" * 60)


if __name__ == "__main__":
    main()
