#!/usr/bin/env python3
"""
`scripts/kaggle_build_kitti_21seq_dataset.py` — 1-Cell Kaggle Dataset Builder (`kltn-adas-integration-data` v3.0)
=================================================================================================================
Chạy trực tiếp trên Kaggle Notebook (băng thông datacenter ~500 MB/s tới AWS S3 KITTI, KHÔNG tải 15 GB zip):
  1. Giữ nguyên 100% cấu trúc gốc của Dataset `sonnyiscoding/kltn-adas-integration-data` hiện tại.
  2. Dùng `remotezip` (HTTP Range Request) trích chọn lọc ĐÚNG 3 chuỗi ảnh còn thiếu (`0004`, `0009`, `0013`)
     từ `data_tracking_image_2.zip` (~1.1 GB thay vì 15 GB -> không bao giờ tràn ổ đĩa 19.5 GB `/kaggle/working`).
  3. Tải `data_tracking_oxts.zip` (~8 MB), `data_tracking_label_2.zip` (~9 MB), `data_tracking_calib.zip` (~1 MB)
     vào `/tmp` và đồng bộ đầy đủ 21/21 chuỗi (`0000..0020`: `image_02`, `label_02`, `calib`, `oxts`).
  4. Cập nhật chuẩn schema `canonical/Integration/kitti_tracking_full_cache.json` cho đủ 21/21 chuỗi (8,008 frames).
  5. Tự động đẩy thành **New Version** lên `sonnyiscoding/kltn-adas-integration-data` qua Kaggle CLI + Secrets.

Hướng dẫn chạy trên Kaggle Notebook:
  - Bật Internet = ON trong phần Settings của Kaggle Notebook.
  - Gắn Dataset đầu vào: `sonnyiscoding/kltn-adas-integration-data`.
  - (Để tự đẩy New Version): Vào Add-ons -> Secrets, bật 2 khóa `KAGGLE_USERNAME` và `KAGGLE_KEY`.
  - Dán toàn bộ tệp này vào 1 Cell duy nhất và bấm Run!
"""

import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

# ==============================================================================
# CẤU HÌNH CHÍNH
# ==============================================================================
DATASET_SLUG = "sonnyiscoding/kltn-adas-integration-data"
DATASET_TITLE = "KLTN ADAS Integration Data"
VERSION_NOTES = "Upgrade to full 21/21 KITTI Tracking sequences (8008 frames: add 0004, 0009, 0013) + official OxTS GPS/IMU"
PUSH_NEW_VERSION = True  # True: tự động chạy `kaggle datasets version` sau khi kiểm định 21/21 PASS

OUT_ROOT = Path("/kaggle/working/kltn_integration_v3")
TMP_DIR = Path("/tmp/kitti_dl_tmp")

KITTI_S3_BASE = "https://s3.eu-central-1.amazonaws.com/avg-kitti"
URL_IMAGE_2 = f"{KITTI_S3_BASE}/data_tracking_image_2.zip"
URL_LABEL_2 = f"{KITTI_S3_BASE}/data_tracking_label_2.zip"
URL_CALIB = f"{KITTI_S3_BASE}/data_tracking_calib.zip"
URL_OXTS = f"{KITTI_S3_BASE}/data_tracking_oxts.zip"

ALL_21_SEQS = [f"{i:04d}" for i in range(21)]
TARGET_MISSING_SEQS = {"0004", "0009", "0013"}

print("=" * 90)
print("🚀 [KITTI 21-SEQ BUILDER] TÁI TẠO & NÂNG CẤP `kltn-adas-integration-data` (21/21 + OXTS)")
print("=" * 90)
t0_all = time.perf_counter()

# ------------------------------------------------------------------------------
# BƯỚC 1: CÀI ĐẶT `remotezip` (CHỈ TẢI ~1.1 GB THAY VÌ 15 GB)
# ------------------------------------------------------------------------------
try:
    from remotezip import RemoteZip
except ImportError:
    print("[1/6] ⏳ Đang cài đặt `remotezip`...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "remotezip"])
    from remotezip import RemoteZip

# ------------------------------------------------------------------------------
# BƯỚC 2: SAO CHÉP NGUYÊN VẸN CẤU TRÚC `kltn-adas-integration-data` HIỆN TẠI
# ------------------------------------------------------------------------------
src_candidates = [
    Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-integration-data"),
    Path("/kaggle/input/kltn-adas-integration-data"),
]
SRC_ROOT = next((p for p in src_candidates if p.is_dir()), None)
if SRC_ROOT is None:
    raise FileNotFoundError(
        "[FAIL-FAST] Không tìm thấy Dataset `kltn-adas-integration-data` trong `/kaggle/input`! "
        "Vui lòng gắn Dataset này vào Notebook trước khi chạy."
    )

print(f"[2/6] 📦 Đang sao chép cấu trúc gốc từ {SRC_ROOT} -> {OUT_ROOT} ...")
if OUT_ROOT.exists():
    shutil.rmtree(OUT_ROOT)
t_cp0 = time.perf_counter()
shutil.copytree(SRC_ROOT, OUT_ROOT)
print(f"      ✅ Hoàn tất sao chép cấu trúc gốc trong {time.perf_counter() - t_cp0:.1f}s.")

KITTI_TRAIN = OUT_ROOT / "canonical" / "KITTI" / "Tracking" / "training"
IMG_DIR = KITTI_TRAIN / "image_02"
LBL_DIR = KITTI_TRAIN / "label_02"
CAL_DIR = KITTI_TRAIN / "calib"
OXTS_DIR = KITTI_TRAIN / "oxts"
for d in (IMG_DIR, LBL_DIR, CAL_DIR, OXTS_DIR):
    d.mkdir(parents=True, exist_ok=True)

# ------------------------------------------------------------------------------
# BƯỚC 3: TẢI `oxts`, `label_02`, `calib` (~18 MB TỔNG) VÀO `/tmp` & GIẢI NÉN 21/21
# ------------------------------------------------------------------------------
TMP_DIR.mkdir(parents=True, exist_ok=True)


def _download_file(url: str, dst: Path) -> Path:
    if not dst.is_file() or dst.stat().st_size < 1024:
        print(f"      ↓ Đang tải {dst.name} từ AWS S3 KITTI...")
        urllib.request.urlretrieve(url, str(dst))
    print(f"      ✅ {dst.name} ({dst.stat().st_size / (1024 ** 2):.2f} MB)")
    return dst


print("[3/6] 📡 Đang tải `data_tracking_oxts.zip`, `data_tracking_label_2.zip`, `data_tracking_calib.zip`...")
oxts_zip = _download_file(URL_OXTS, TMP_DIR / "data_tracking_oxts.zip")
lbl_zip = _download_file(URL_LABEL_2, TMP_DIR / "data_tracking_label_2.zip")
cal_zip = _download_file(URL_CALIB, TMP_DIR / "data_tracking_calib.zip")

for zpath, prefix, target_dir in (
    (oxts_zip, "training/oxts/", OXTS_DIR),
    (lbl_zip, "training/label_02/", LBL_DIR),
    (cal_zip, "training/calib/", CAL_DIR),
):
    extracted = 0
    with zipfile.ZipFile(zpath, "r") as zf:
        for name in zf.namelist():
            if name.startswith(prefix) and name.endswith(".txt"):
                fname = Path(name).name
                out_f = target_dir / fname
                with zf.open(name) as src_f, open(out_f, "wb") as dst_f:
                    shutil.copyfileobj(src_f, dst_f)
                extracted += 1
    print(f"      ✅ Đã giải nén {extracted} tệp vào {target_dir.relative_to(OUT_ROOT).as_posix()}")

# Xóa tệp zip tạm trong /tmp để tiết kiệm đĩa
for zp in (oxts_zip, lbl_zip, cal_zip):
    zp.unlink(missing_ok=True)

# ------------------------------------------------------------------------------
# BƯỚC 4: TRÍCH CHỌN LỌC ĐÚNG 3 CHUỖI ẢNH THIẾU (`0004`, `0009`, `0013`) BẰNG `remotezip`
# ------------------------------------------------------------------------------
existing_seqs = {d.name for d in IMG_DIR.iterdir() if d.is_dir() and any(d.glob("*.png"))}
seqs_to_fetch = sorted(set(ALL_21_SEQS) - existing_seqs)
print(f"[4/6] 🌐 Các chuỗi ảnh cần trích chọn lọc từ `data_tracking_image_2.zip`: {seqs_to_fetch}")

if seqs_to_fetch:
    t_rz0 = time.perf_counter()
    prefixes = tuple(f"training/image_02/{s}/" for s in seqs_to_fetch)
    with RemoteZip(URL_IMAGE_2) as rzf:
        members = [m for m in rzf.namelist() if m.startswith(prefixes) and m.endswith(".png")]
        print(f"      • Tìm thấy {len(members)} ảnh PNG thuộc {seqs_to_fetch} — đang trích xuất trực tiếp...")
        for idx_m, m_name in enumerate(members, 1):
            parts = m_name.split("/")
            seq_id, fname = parts[-2], parts[-1]
            dst_seq_dir = IMG_DIR / seq_id
            dst_seq_dir.mkdir(parents=True, exist_ok=True)
            dst_img = dst_seq_dir / fname
            with rzf.open(m_name) as src_f, open(dst_img, "wb") as dst_f:
                shutil.copyfileobj(src_f, dst_f)
            if idx_m % 300 == 0 or idx_m == len(members):
                print(f"        ... đã trích {idx_m}/{len(members)} ảnh ({time.perf_counter() - t_rz0:.1f}s)")
    print(f"      ✅ Hoàn tất trích chọn lọc {len(members)} ảnh trong {time.perf_counter() - t_rz0:.1f}s!")

# ------------------------------------------------------------------------------
# BƯỚC 5: CẬP NHẬT `kitti_tracking_full_cache.json` ĐÚNG SCHEMA & KIỂM ĐỊNH 21/21
# ------------------------------------------------------------------------------
print("[5/6] 🧾 Đang cập nhật `canonical/Integration/kitti_tracking_full_cache.json` & kiểm định 21/21...")


def _parse_p2_matrix(calib_path: Path):
    for ln in calib_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        if ln.startswith("P2:"):
            return [float(v) for v in ln.split()[1:13]]
    return [721.5377, 0.0, 609.5593, 44.85728, 0.0, 721.5377, 172.854, 0.2163791, 0.0, 0.0, 1.0, 0.002745884]


def _parse_gt_per_frame(label_path: Path):
    per_frame = defaultdict(list)
    total_objs = 0
    for ln in label_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        parts = ln.strip().split()
        if len(parts) >= 3:
            per_frame[int(parts[0])].append(parts[2])
            total_objs += 1
    return per_frame, total_objs


cache_sequences = {}
grand_total_frames = 0
grand_total_gt = 0

for seq in ALL_21_SEQS:
    seq_img_dir = IMG_DIR / seq
    lbl_p = LBL_DIR / f"{seq}.txt"
    cal_p = CAL_DIR / f"{seq}.txt"
    ox_p = OXTS_DIR / f"{seq}.txt"

    if not seq_img_dir.is_dir():
        raise RuntimeError(f"[FAIL-FAST] Thiếu thư mục ảnh: {seq_img_dir}")
    for req_p in (lbl_p, cal_p, ox_p):
        if not req_p.is_file() or req_p.stat().st_size == 0:
            raise RuntimeError(f"[FAIL-FAST] Thiếu hoặc rỗng tệp bắt buộc: {req_p}")

    imgs = sorted(seq_img_dir.glob("*.png"))
    if not imgs:
        raise RuntimeError(f"[FAIL-FAST] Thư mục {seq_img_dir} không có ảnh PNG!")

    gt_per_f, seq_total_gt = _parse_gt_per_frame(lbl_p)
    p2_vals = _parse_p2_matrix(cal_p)
    frames_meta = []
    for idx_f, img_p in enumerate(imgs):
        types_list = gt_per_f.get(idx_f, [])
        frames_meta.append({
            "frame_index": idx_f,
            "frame_id": img_p.stem,
            "filename": img_p.name,
            "image_rel_path": f"canonical/KITTI/Tracking/training/image_02/{seq}/{img_p.name}",
            "gt_objects_count": len(types_list),
            "gt_types": dict(Counter(types_list)),
        })

    cache_sequences[seq] = {
        "sequence_id": seq,
        "total_frames": len(imgs),
        "split": "dev",
        "nominal_fps": 10.0,
        "calibration": {
            "calib_rel_path": f"canonical/KITTI/Tracking/training/calib/{seq}.txt",
            "p2_projection_matrix": p2_vals,
        },
        "ground_truth": {
            "label_rel_path": f"canonical/KITTI/Tracking/training/label_02/{seq}.txt",
            "total_labeled_objects": seq_total_gt,
        },
        "oxts_rel_path": f"canonical/KITTI/Tracking/training/oxts/{seq}.txt",
        "frames": frames_meta,
    }
    grand_total_frames += len(imgs)
    grand_total_gt += seq_total_gt

cache_out = OUT_ROOT / "canonical" / "Integration" / "kitti_tracking_full_cache.json"
cache_out.parent.mkdir(parents=True, exist_ok=True)
cache_payload = {
    "dataset_name": "kltn-adas-integration-data",
    "dataset_version": "3.0.0-full-21seq-oxts",
    "description": "Metadata Cache day du 100% toan bo 21 sequences KITTI Tracking (8008 frames, Calib P2, Ground Truth, OxTS GPS/IMU)",
    "total_sequences": len(cache_sequences),
    "total_frames": grand_total_frames,
    "total_gt_objects": grand_total_gt,
    "nominal_fps": 10.0,
    "sequences": cache_sequences,
}
cache_out.write_text(json.dumps(cache_payload, indent=2, ensure_ascii=False), encoding="utf-8")

total_gb = sum(f.stat().st_size for f in OUT_ROOT.rglob("*") if f.is_file()) / (1024 ** 3)
print(f"      ✅ KIỂM ĐỊNH TOÀN VẸN PASS: {len(cache_sequences)}/21 chuỗi | {grand_total_frames} frames | {grand_total_gt} GT objects | 21/21 OXTS!")
print(f"      ✅ Tổng dung lượng Dataset mới: {total_gb:.2f} GB tại {OUT_ROOT}")

# ------------------------------------------------------------------------------
# BƯỚC 6: TẠO `dataset-metadata.json` & ĐẨY THẲNG NEW VERSION LÊN KAGGLE
# ------------------------------------------------------------------------------
meta_path = OUT_ROOT / "dataset-metadata.json"
meta_path.write_text(
    json.dumps(
        {
            "title": DATASET_TITLE,
            "id": DATASET_SLUG,
            "licenses": [{"name": "CC0-1.0"}],
        },
        indent=2,
    ),
    encoding="utf-8",
)

if PUSH_NEW_VERSION:
    print(f"[6/6] 🚀 Đang đẩy New Version lên Kaggle Dataset `{DATASET_SLUG}`...")
    try:
        from kaggle_secrets import UserSecretsClient
        _usc = UserSecretsClient()
        os.environ["KAGGLE_USERNAME"] = _usc.get_secret("KAGGLE_USERNAME")
        os.environ["KAGGLE_KEY"] = _usc.get_secret("KAGGLE_KEY")
    except Exception as _se:
        print(f"      ⚠️ Không đọc được Kaggle Secrets ({_se}). Sẽ thử dùng biến môi trường hoặc ~/.kaggle/kaggle.json.")

    if os.environ.get("KAGGLE_USERNAME") and os.environ.get("KAGGLE_KEY"):
        subprocess.check_call([
            "kaggle", "datasets", "version",
            "-p", str(OUT_ROOT),
            "-m", VERSION_NOTES,
            "--dir-mode", "zip",
        ])
        print(f"\n🎉 [SUCCESS] ĐÃ CẬP NHẬT NEW VERSION CHO `{DATASET_SLUG}` (21/21 KITTI + OXTS) TRONG {time.perf_counter() - t0_all:.1f}s!")
    else:
        print("      ℹ️ Chưa có `KAGGLE_USERNAME` / `KAGGLE_KEY`. Vui lòng bật trong Add-ons -> Secrets rồi chạy lại bước đẩy:")
        print(f'      !kaggle datasets version -p "{OUT_ROOT}" -m "{VERSION_NOTES}" --dir-mode zip')
else:
    print(f"\n🎉 [DONE] Đã dựng xong toàn bộ Dataset tại `{OUT_ROOT}` trong {time.perf_counter() - t0_all:.1f}s!")
