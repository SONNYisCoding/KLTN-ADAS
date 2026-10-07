"""Reorganize and pack BDD100K 10-class labels into canonical structure.

Canonical layout:
  canonical/BDD100K/labels/100k/train/*.txt  (70,000 files)
  canonical/BDD100K/labels/100k/val/*.txt    (10,000 files)
  convert_bdd100k_labels.py
  conversion_report.json
"""

from pathlib import Path
import shutil
import sys
import time
import zipfile

# Ensure UTF-8 output
if sys.stdout.encoding.lower() != "utf-8":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

ROOT = Path(r"e:\KLTN_ADAS_LABEL_BDD100K")
CANONICAL_DIR = ROOT / "canonical" / "BDD100K" / "labels" / "100k"
TRAIN_SRC = ROOT / "labels" / "train"
VAL_SRC = ROOT / "labels" / "val"

SCRIPT_SRC = Path(r"e:\KLTN-ADAS\tools\convert_bdd100k_labels.py")
SCRIPT_DST = ROOT / "convert_bdd100k_labels.py"
REPORT_PATH = ROOT / "conversion_report.json"
ZIP_OUT = ROOT / "bdd100k_labels_10classes.zip"


def main():
    print("=" * 65)
    print("[START] REORGANIZING & PACKING BDD100K LABELS INTO CANONICAL LAYOUT")
    print(f"[ROOT] {ROOT}")
    print("=" * 65)

    # 1. Copy conversion script to target directory for reproducibility
    if SCRIPT_SRC.exists():
        shutil.copy2(SCRIPT_SRC, SCRIPT_DST)
        print(f"[COPY] Copied conversion script -> {SCRIPT_DST}")

    # 2. Reorganize local folders: move labels/train and labels/val to canonical/BDD100K/labels/100k/
    train_canonical = CANONICAL_DIR / "train"
    val_canonical = CANONICAL_DIR / "val"
    train_canonical.mkdir(parents=True, exist_ok=True)
    val_canonical.mkdir(parents=True, exist_ok=True)

    print("\n[INFO] Moving label files into canonical layout...")
    t0 = time.time()

    # Move train files
    train_files = list(TRAIN_SRC.glob("*.txt")) if TRAIN_SRC.exists() else list(train_canonical.glob("*.txt"))
    if TRAIN_SRC.exists() and TRAIN_SRC != train_canonical:
        for f in train_files:
            target = train_canonical / f.name
            if not target.exists():
                shutil.move(str(f), str(target))
        # Remove empty train src
        try:
            TRAIN_SRC.rmdir()
        except Exception:
            pass

    # Move val files
    val_files = list(VAL_SRC.glob("*.txt")) if VAL_SRC.exists() else list(val_canonical.glob("*.txt"))
    if VAL_SRC.exists() and VAL_SRC != val_canonical:
        for f in val_files:
            target = val_canonical / f.name
            if not target.exists():
                shutil.move(str(f), str(target))
        # Remove empty val src
        try:
            VAL_SRC.rmdir()
        except Exception:
            pass

    # Clean up empty parent labels folder if empty
    labels_parent = ROOT / "labels"
    if labels_parent.exists():
        try:
            labels_parent.rmdir()
        except Exception:
            pass

    # Clean up any empty train / val dirs if present
    for d in [ROOT / "train", ROOT / "val"]:
        if d.exists():
            shutil.rmtree(d, ignore_errors=True)

    total_train = len(list(train_canonical.glob("*.txt")))
    total_val = len(list(val_canonical.glob("*.txt")))
    print(f"[OK] Canonical train labels: {total_train} files")
    print(f"[OK] Canonical val labels:   {total_val} files")
    print(f"[OK] Reorganization done in {time.time() - t0:.1f}s")

    # 3. Pack into clean canonical zip file
    print(f"\n[ZIP] Packing clean canonical zip -> {ZIP_OUT}...")
    t_zip = time.time()
    if ZIP_OUT.exists():
        ZIP_OUT.unlink()

    with zipfile.ZipFile(ZIP_OUT, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        # Pack train labels
        for f in train_canonical.glob("*.txt"):
            z.write(f, arcname=f"canonical/BDD100K/labels/100k/train/{f.name}")

        # Pack val labels
        for f in val_canonical.glob("*.txt"):
            z.write(f, arcname=f"canonical/BDD100K/labels/100k/val/{f.name}")

        # Pack script and report
        if SCRIPT_DST.exists():
            z.write(SCRIPT_DST, arcname="convert_bdd100k_labels.py")
        if REPORT_PATH.exists():
            z.write(REPORT_PATH, arcname="conversion_report.json")

    zip_size_mb = ZIP_OUT.stat().st_size / (1024 * 1024)
    item_count = len(zipfile.ZipFile(ZIP_OUT).namelist())
    print(f"[DONE] Created canonical zip successfully!")
    print(f"       Items inside zip: {item_count}")
    print(f"       Zip file size:    {zip_size_mb:.2f} MB")
    print(f"       Zip creation time:{time.time() - t_zip:.1f}s")
    print("=" * 65)


if __name__ == "__main__":
    main()
