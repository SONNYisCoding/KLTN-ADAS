# Walkthrough - Create Group Source Bundle & Update Group Kaggle Guide

## Summary of Completed Tasks

### 1. Created `pack_bundle_group.py`
- Location: [`reference/pack_bundle_group.py`](file:///j:/Capstone/KLTN-ADAS/reference/pack_bundle_group.py)
- Packs **76 files** in total:
  - 70 core baseline code/config/test/notebook files from `Phân chia/Triết`.
  - 1 unified dataset guide: [`DATASET_PATHS_GROUP.md`](file:///j:/Capstone/KLTN-ADAS/reference/DATASET_PATHS_GROUP.md).
  - 4 CULane dataset manifest files (`culane_summary.json`, `culane_test.jsonl`, `culane_train.jsonl`, `culane_val.jsonl`) from `Phân chia/Quân/manifests/`.

### 2. Created `DATASET_PATHS_GROUP.md`
- Location: [`reference/DATASET_PATHS_GROUP.md`](file:///j:/Capstone/KLTN-ADAS/reference/DATASET_PATHS_GROUP.md)
- Unifies dataset path guidelines for Track 1 (Triết), Track 2 (Quân), and Track 3 (Khang).

### 3. Generated `FULL_SOURCE_BUNDLE_GROUP.md`
- Location: [`reference/FULL_SOURCE_BUNDLE_GROUP.md`](file:///j:/Capstone/KLTN-ADAS/reference/FULL_SOURCE_BUNDLE_GROUP.md)
- Size: ~35.2 MB.
- Contains 100% executable raw payload for all 76 files with SHA-256 integrity metadata.

### 4. Updated Group Kaggle Guide Document
- Location: [`reference/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_CHAY_NHOM.md`](file:///j:/Capstone/KLTN-ADAS/reference/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_CHAY_NHOM.md)
- Added Section 3: Bundle comparison and verification findings.
- Added Section 5: Cell 2 code (`extract_group_bundle()`) to restore all 76 group files on Kaggle Kernels.

## Verification Results

### Automated Verification
- Executed `python reference/pack_bundle_group.py`: Exit code 0, 76 files packed.
- Executed Python payload verification script: Verified 76 blocks after `==== REPOSITORY_PAYLOAD_START ====`.
- Verified 4 CULane manifest files under `manifests/` path in the bundle.
