# ==============================================================================
# CELL 1: CẤU HÌNH MÔI TRƯỜNG, WORKSPACE TẬP TRUNG & CỜ DRY_RUN TOÀN CỤC
# ==============================================================================
import os, sys, time, json, random, hashlib, shutil, glob, warnings
from pathlib import Path
import numpy as np
import cv2
import torch
import torch.nn as nn

warnings.filterwarnings("ignore", category=FutureWarning)

# 1. Cơ chế DRY_RUN toàn cục (Quy định bắt buộc theo AGENTS.md Mục 4.1)
# DRY_RUN = True  : Chạy kiểm thử cú pháp nhanh trong 30 giây bằng mock data.
# DRY_RUN = False : Chạy thực nghiệm chính thức trên 100% dữ liệu CULane & KITTI.
DRY_RUN = False

# 2. Quy hoạch Không gian làm việc tập trung (Quy định bắt buộc theo AGENTS.md Mục 4.5)
WORKSPACE = Path("/kaggle/working/KLTN_Lane") if os.path.exists("/kaggle") else Path("./runs/KLTN_Lane")
WORKSPACE.mkdir(parents=True, exist_ok=True)
CHECKPOINT_DIR = WORKSPACE / "checkpoints"
CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
RUN_DIR = WORKSPACE / "runs" / "lane_integration"
RUN_DIR.mkdir(parents=True, exist_ok=True)

# 3. Thiết lập Random Seed tái lập (Khóa đồng bộ Seed 17 trên toàn hệ thống KLTN-ADAS)
GLOBAL_SEED = 17
random.seed(GLOBAL_SEED)
np.random.seed(GLOBAL_SEED)
torch.manual_seed(GLOBAL_SEED)
if torch.cuda.is_available():
    torch.cuda.manual_seed_all(GLOBAL_SEED)

# 4. Kiểm tra Thiết Bị & Khởi tạo Giám sát VRAM
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
USE_FP16 = (DEVICE.type == "cuda")
CALC_DTYPE = torch.float16 if USE_FP16 else torch.float32

print("=" * 85)
print("🚀 [CELL 1] THIẾT LẬP HẠ TẦNG THỰC NGHIỆM PHÂN HỆ 2 (LANE DETECTION & INTEGRATION)")
print("=" * 85)
print(f"  • WORKSPACE      : {WORKSPACE.resolve()}")
print(f"  • DRY_RUN        : {DRY_RUN}")
print(f"  • Device         : {DEVICE} ({torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'})")
print(f"  • Precision      : {'Pure FP16 Tensor Cores' if USE_FP16 else 'FP32 Standard'}")
if torch.cuda.is_available():
    print(f"  • Total VRAM     : {torch.cuda.get_device_properties(0).total_memory / (1024**2):.1f} MB")
print("=" * 85)

# Cấu hình đường dẫn 6 Kaggle Datasets chính thức (Đã xác thực thực tế)
# 1. Định vị gốc Dataset kltn-adas-culane-eval (3.39 GB)
CULANE_EVAL_ROOT = None
for alt_eval in [
    Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-culane-eval"),
    Path("/kaggle/input/kltn-adas-culane-eval"),
    WORKSPACE / "kltn-adas-culane-eval"
]:
    if alt_eval.exists():
        CULANE_EVAL_ROOT = alt_eval
        break

# Phân giải chính xác thư mục chứa ảnh và thư mục chứa danh sách/cache
CULANE_EVAL_IMG_DIR = None
CULANE_EVAL_LIST_DIR = None
if CULANE_EVAL_ROOT:
    # A. Dò thư mục chứa ảnh (culane_eval_subset/kltn-adas-culane-eval)
    img_candidates = [
        CULANE_EVAL_ROOT / "culane_eval_subset" / "kltn-adas-culane-eval",
        CULANE_EVAL_ROOT / "culane_eval_subset",
        CULANE_EVAL_ROOT / "kltn-adas-culane-eval",
        CULANE_EVAL_ROOT
    ]
    for ic in img_candidates:
        if ic.exists() and any((ic / d).exists() for d in ["driver_23_30frame", "driver_100_30frame", "driver_193_90frame", "driver_37_30frame", "driver_161_90frame"]):
            CULANE_EVAL_IMG_DIR = ic
            break
            
    # B. Dò thư mục chứa list & cache (KLTN_CULane_Eval/kltn-adas-culane-eval/list)
    list_candidates = [
        CULANE_EVAL_ROOT / "KLTN_CULane_Eval" / "kltn-adas-culane-eval" / "list",
        CULANE_EVAL_ROOT / "culane_eval_subset" / "kltn-adas-culane-eval" / "list",
        CULANE_EVAL_ROOT / "list"
    ]
    for lc in list_candidates:
        if lc.exists() and (lc / "val.txt").exists():
            CULANE_EVAL_LIST_DIR = lc
            break

# 2. Các datasets thành phần khác
BASELINE_MODELS_DIR = Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-baseline-models")
if not BASELINE_MODELS_DIR.exists():
    BASELINE_MODELS_DIR = Path("/kaggle/input/kltn-adas-baseline-models")

CULANE_SPLIT_DIR = Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-culane-split")
if not CULANE_SPLIT_DIR.exists():
    CULANE_SPLIT_DIR = Path("/kaggle/input/kltn-adas-culane-split")

# Nếu chưa thấy CULANE_EVAL_LIST_DIR thì fallback sang CULANE_SPLIT_DIR
if CULANE_EVAL_LIST_DIR is None and CULANE_SPLIT_DIR.exists():
    CULANE_EVAL_LIST_DIR = CULANE_SPLIT_DIR

INTEGRATION_DIR = Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-integration-data")
if not INTEGRATION_DIR.exists():
    INTEGRATION_DIR = Path("/kaggle/input/kltn-adas-integration-data")

TRAINED_ARTIFACTS_DIR = Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-trained-artifacts")
if not TRAINED_ARTIFACTS_DIR.exists():
    TRAINED_ARTIFACTS_DIR = Path("/kaggle/input/kltn-adas-trained-artifacts")

# Fallback dự phòng CULane 46GB (nếu có)
CULANE_DATASET_ROOT = Path("/kaggle/input/datasets/manideep1108/culane/CULane")
if not CULANE_DATASET_ROOT.exists():
    for alt_p in [Path("/kaggle/input/culane/CULane"), Path("/kaggle/input/datasets/manideep1108/culane"), Path("/kaggle/input/culane")]:
        if alt_p.exists():
            CULANE_DATASET_ROOT = alt_p
            break

print("📂 ĐƯỜNG DẪN 6 KAGGLE DATASETS ĐÍNH KÈM:")
print(f"  1. CULane Eval Root     : {CULANE_EVAL_ROOT} (Tồn tại: {CULANE_EVAL_ROOT is not None})")
print(f"     ├── Images Directory : {CULANE_EVAL_IMG_DIR}")
print(f"     └── Lists/Cache Dir  : {CULANE_EVAL_LIST_DIR}")
print(f"  2. Baseline Models      : {BASELINE_MODELS_DIR} (Tồn tại: {BASELINE_MODELS_DIR.exists()})")
print(f"  3. CULane Split & Cache : {CULANE_SPLIT_DIR} (Tồn tại: {CULANE_SPLIT_DIR.exists()})")
print(f"  4. Integration Data     : {INTEGRATION_DIR} (Tồn tại: {INTEGRATION_DIR.exists()})")
print(f"  5. Trained Artifacts    : {TRAINED_ARTIFACTS_DIR} (Tồn tại: {TRAINED_ARTIFACTS_DIR.exists()})")
print(f"  6. Source Bundle        : /kaggle/input/.../kltn-adas-source-bundle")
print("=" * 85)

# 5. Bung mã nguồn từ FULL_SOURCE_BUNDLE.md (Dataset kltn-adas-source-bundle)
BUNDLE_CANDIDATES = [
    "/kaggle/input/datasets/sonnyiscoding/kltn-adas-source-bundle/FULL_SOURCE_BUNDLE.md",
    "/kaggle/input/kltn-adas-source-bundle/FULL_SOURCE_BUNDLE.md",
    os.path.join(WORKSPACE, "FULL_SOURCE_BUNDLE.md"),
    "./FULL_SOURCE_BUNDLE.md"
]
bundle_path = next((p for p in BUNDLE_CANDIDATES if os.path.exists(p)), None)
if bundle_path and os.path.exists(bundle_path):
    print(f"📦 Đang giải nén mã nguồn framework từ: {bundle_path}...")
    with open(bundle_path, 'r', encoding='utf-8') as f:
        content = f.read().replace('\r\n', '\n')
    repo_marker = '==== REPOSITORY_PAYLOAD_START ===='
    if repo_marker in content:
        content = content.split(repo_marker)[-1]
        blocks = content.split('=== START FILE: ')[1:]
        for b in blocks:
            rel_path = b.split(' ===')[0].strip()
            raw_content = b.split('--- RAW CONTENT BEGIN ---\n')[1].split('\n--- RAW CONTENT END ---')[0]
            target_path = os.path.join(WORKSPACE, rel_path)
            os.makedirs(os.path.dirname(target_path), exist_ok=True)
            with open(target_path, 'w', encoding='utf-8', newline='\n') as out_f:
                out_f.write(raw_content)
        print(f"✅ Phục dựng thành công {len(blocks)} tệp mã nguồn vào {WORKSPACE}!")
else:
    print("ℹ️ Không tìm thấy bundle qua đường dẫn cố định, sử dụng mã nguồn có sẵn.")

src_path = os.path.join(WORKSPACE, "src")
if os.path.exists(src_path) and src_path not in sys.path:
    sys.path.insert(0, src_path)

# Khóa 9 Kịch Bản Đánh Giá CULane Chuẩn Học Thuật (Pan et al., CVPR 2018)
CULANE_SCENARIOS = [
    "normal", "crowded", "night", "no_line", 
    "shadow", "arrow", "dazzle_light", "curve", "crossroad"
]

# Thông số hình học xe & Chuẩn cảnh báo chệch làn đường ISO 17361
STANDARD_LANE_WIDTH_METERS = 3.7
LDW_ALERT_LATERAL_OFFSET_THRESHOLD = 0.45  # mét (cảnh báo khi xe lệch khỏi tâm làn > 0.45m)
