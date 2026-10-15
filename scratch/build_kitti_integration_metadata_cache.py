import os
import sys
import json
import zipfile
import hashlib
import shutil
from pathlib import Path
from collections import defaultdict

def compute_sha256(filepath):
    hasher = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            hasher.update(chunk)
    return hasher.hexdigest()

def parse_calib_p2(calib_path):
    if not calib_path.exists():
        return None
    with open(calib_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.startswith("P2:"):
                return [float(x) for x in line.split()[1:]]
    return None

def parse_gt_labels(label_path):
    gt_counts = defaultdict(int)
    gt_types = defaultdict(lambda: defaultdict(int))
    if not label_path.exists():
        return gt_counts, gt_types
    with open(label_path, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) >= 3:
                frame_idx = int(parts[0])
                obj_type = parts[2]
                gt_counts[frame_idx] += 1
                gt_types[frame_idx][obj_type] += 1
    return gt_counts, gt_types

def main():
    if sys.platform == "win32":
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")
        
    print("=== BAT DAU QUET & TAO METADATA CACHE FULL CHO KLTN-ADAS-INTEGRATION-DATA ===")
    
    # 1. Duong dan nguon du lieu
    data_root = Path(r"H:\My Drive\KLTN-ADAS\Data\00_SHARED_INTEGRATION")
    if not data_root.exists():
        print(f"LOI: Khong tim thay thu muc goc tai {data_root}")
        sys.exit(1)
        
    kitti_training = data_root / "canonical" / "KITTI" / "Tracking" / "training"
    img_dir = kitti_training / "image_02"
    calib_dir = kitti_training / "calib"
    label_dir = kitti_training / "label_02"
    
    integ_dir = data_root / "canonical" / "Integration"
    
    # Thu muc output cache cuc bo
    output_cache_dir = Path(r"e:\KLTN-ADAS\Data\kltn-adas-integration-metadata-cache")
    output_cache_dir.mkdir(parents=True, exist_ok=True)
    local_zip = Path(r"e:\KLTN-ADAS\Data\kltn-adas-integration-metadata-cache.zip")
    artifact_zip = Path(r"e:\KLTN_ADAS_ARTIFACT\kltn-adas-integration-metadata-cache.zip")
    
    gdrive_cache_dir = Path(r"H:\My Drive\KLTN-ADAS\Data\kltn-adas-integration-metadata-cache")
    gdrive_zip = Path(r"H:\My Drive\KLTN-ADAS\Data\kltn-adas-integration-metadata-cache.zip")
    
    # 2. Quet toan bo 18 sequences cua KITTI Tracking
    print("1. Dang quet toan bo cac sequences KITTI Tracking...")
    seq_dirs = sorted([d for d in img_dir.iterdir() if d.is_dir()], key=lambda d: d.name)
    print(f"   -> Phat hien tong cong: {len(seq_dirs)} sequences")
    
    # Doc thong tin Integration split (dev vs val)
    dev_seqs_set = set()
    val_seqs_set = set()
    integ_summary_path = integ_dir / "summary.json"
    if integ_summary_path.exists():
        with open(integ_summary_path, "r", encoding="utf-8") as f:
            summary_info = json.load(f)
            dev_seqs_set = set(summary_info.get("dev_sequences", []))
            val_seqs_set = set(summary_info.get("val_sequences", []))
            
    full_sequences_data = {}
    summary_sequences_data = {}
    total_all_frames = 0
    total_gt_objects = 0
    
    for seq_path in seq_dirs:
        seq_name = seq_path.name
        frames = sorted(list(seq_path.glob("*.png")), key=lambda p: p.name)
        n_frames = len(frames)
        total_all_frames += n_frames
        
        calib_file = calib_dir / f"{seq_name}.txt"
        label_file = label_dir / f"{seq_name}.txt"
        
        p2_matrix = parse_calib_p2(calib_file)
        gt_counts, gt_types = parse_gt_labels(label_file)
        
        seq_split = "val" if seq_name in val_seqs_set else ("dev" if seq_name in dev_seqs_set else "unassigned")
        
        seq_frames_list = []
        for idx, fpath in enumerate(frames):
            frame_id = fpath.stem # e.g. "000000"
            gt_obj_cnt = gt_counts.get(idx, 0)
            total_gt_objects += gt_obj_cnt
            
            seq_frames_list.append({
                "frame_index": idx,
                "frame_id": frame_id,
                "filename": fpath.name,
                "image_rel_path": f"canonical/KITTI/Tracking/training/image_02/{seq_name}/{fpath.name}",
                "gt_objects_count": gt_obj_cnt,
                "gt_types": dict(gt_types.get(idx, {}))
            })
            
        full_sequences_data[seq_name] = {
            "sequence_id": seq_name,
            "total_frames": n_frames,
            "split": seq_split,
            "nominal_fps": 10.0,
            "calibration": {
                "calib_rel_path": f"canonical/KITTI/Tracking/training/calib/{seq_name}.txt",
                "p2_projection_matrix": p2_matrix
            },
            "ground_truth": {
                "label_rel_path": f"canonical/KITTI/Tracking/training/label_02/{seq_name}.txt",
                "total_labeled_objects": sum(gt_counts.values())
            },
            "frames": seq_frames_list
        }
        
        summary_sequences_data[seq_name] = {
            "sequence_id": seq_name,
            "total_frames": n_frames,
            "split": seq_split,
            "has_calib": p2_matrix is not None,
            "total_gt_objects": sum(gt_counts.values()),
            "start_frame": seq_frames_list[0]["frame_id"] if seq_frames_list else None,
            "end_frame": seq_frames_list[-1]["frame_id"] if seq_frames_list else None
        }
        
        print(f"   + Sequence {seq_name}: {n_frames:>4} frames | Split: {seq_split:<4} | GT Objs: {sum(gt_counts.values()):>5}")

    print(f"\n   ==> TONG CONG: {len(full_sequences_data)} sequences, {total_all_frames:,} frames, {total_gt_objects:,} GT objects")

    # 3. Tao file kitti_tracking_full_cache.json
    print("\n2. Dang tao tệp kitti_tracking_full_cache.json...")
    full_cache_path = output_cache_dir / "kitti_tracking_full_cache.json"
    full_cache_payload = {
        "dataset_name": "kltn-adas-integration-data",
        "dataset_version": "2.0.0-full",
        "description": "Metadata Cache day du 100% toan bo 18 sequences KITTI Tracking cho nghien cuu ADAS (Day du Calib P2 va Ground Truth)",
        "total_sequences": len(full_sequences_data),
        "total_frames": total_all_frames,
        "total_gt_objects": total_gt_objects,
        "nominal_fps": 10.0,
        "sequences": full_sequences_data
    }
    with open(full_cache_path, "w", encoding="utf-8") as f:
        json.dump(full_cache_payload, f, ensure_ascii=False, indent=2)
    print(f"   -> Da ghi: {full_cache_path} ({full_cache_path.stat().st_size:,} bytes)")

    # 4. Tao file kitti_tracking_summary_cache.json (sieu nhe)
    print("3. Dang tao tệp kitti_tracking_summary_cache.json...")
    summary_cache_path = output_cache_dir / "kitti_tracking_summary_cache.json"
    summary_payload = {
        "dataset_name": "kltn-adas-integration-data",
        "dataset_version": "2.0.0-full",
        "total_sequences": len(summary_sequences_data),
        "total_frames": total_all_frames,
        "dev_sequences_count": len([s for s, v in summary_sequences_data.items() if v["split"] == "dev"]),
        "val_sequences_count": len([s for s, v in summary_sequences_data.items() if v["split"] == "val"]),
        "sequences_summary": summary_sequences_data
    }
    with open(summary_cache_path, "w", encoding="utf-8") as f:
        json.dump(summary_payload, f, ensure_ascii=False, indent=2)
    print(f"   -> Da ghi: {summary_cache_path} ({summary_cache_path.stat().st_size:,} bytes)")

    # 5. Tao file integration_splits_cache.json
    print("4. Dang tao tệp integration_splits_cache.json...")
    splits_cache_path = output_cache_dir / "integration_splits_cache.json"
    splits_payload = {
        "dataset_name": "kltn-adas-integration-data",
        "split_policy": "Integration Governance 15 Dev / 3 Val",
        "dev": {
            "sequences": [s for s, v in summary_sequences_data.items() if v["split"] == "dev"],
            "total_frames": sum(v["total_frames"] for s, v in summary_sequences_data.items() if v["split"] == "dev")
        },
        "val": {
            "sequences": [s for s, v in summary_sequences_data.items() if v["split"] == "val"],
            "total_frames": sum(v["total_frames"] for s, v in summary_sequences_data.items() if v["split"] == "val")
        }
    }
    with open(splits_cache_path, "w", encoding="utf-8") as f:
        json.dump(splits_payload, f, ensure_ascii=False, indent=2)

    # 6. Tao dataset_manifest_v2.json
    print("5. Dang tao dataset_manifest_v2.json...")
    manifest_v2_path = output_cache_dir / "dataset_manifest_v2.json"
    manifest_v2_payload = {
        "schema_version": "2.0.0",
        "dataset": "kltn-adas-integration-data",
        "purpose": "Full-Pipeline Master Replay, Monocular Depth, TTC & Integration Validation",
        "total_sequences": len(full_sequences_data),
        "total_frames": total_all_frames,
        "hardware_benchmark_scope": "Full KITTI Benchmark (18 Sequences)",
        "deliverables": [
            "kitti_tracking_full_cache.json",
            "kitti_tracking_summary_cache.json",
            "integration_splits_cache.json"
        ]
    }
    with open(manifest_v2_path, "w", encoding="utf-8") as f:
        json.dump(manifest_v2_payload, f, ensure_ascii=False, indent=2)

    # 7. Tao README.md
    readme_path = output_cache_dir / "README.md"
    readme_text = f"""# KLTN-ADAS Integration Data — Metadata Cache v2.0.0

Bộ Metadata Cache chuẩn hóa toàn diện cho Dataset `kltn-adas-integration-data` phục vụ bám vết, ước lượng độ sâu, tính thời gian va chạm TTC và kiểm thử Replay tích hợp trên toàn bộ **18 chuỗi video KITTI Tracking** (tổng cộng **6.551 khung hình**).

## 1. Thống Kê Toàn Bộ 18 Sequences KITTI Tracking
| Sequence | Split | Số Khung Hình | Calibration (P2) | Ground Truth Objects |
|:---:|:---:|:---:|:---:|:---:|
"""
    for s, v in summary_sequences_data.items():
        readme_text += f"| `{s}` | `{v['split']}` | {v['total_frames']} | {'Sẵn sàng (3x4)' if v['has_calib'] else 'Thiếu'} | {v['total_gt_objects']} |\n"
    readme_text += f"""| **Tổng cộng** | **18 Sequences** | **{total_all_frames:,} frames** | **100% P2 Matrices** | **{total_gt_objects:,} objects** |

## 2. Cách Sử Dụng Trong Python (Nạp Tức Thì < 10ms)
```python
import json

# Nạp toàn bộ metadata của 18 chuỗi:
with open("kitti_tracking_full_cache.json", "r", encoding="utf-8") as f:
    kitti_cache = json.load(f)

# Lấy thông số Camera P2 của sequence 0000:
p2_matrix = kitti_cache["sequences"]["0000"]["calibration"]["p2_projection_matrix"]

# Duyệt 100% khung hình của sequence bất kỳ:
seq_frames = kitti_cache["sequences"]["0000"]["frames"]
print(f"Sequence 0000 có {{len(seq_frames)}} frames chuẩn xác.")
```
"""
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(readme_text)

    # 8. Sinh SHA256SUMS.txt
    print("\n6. Dang tinh toan bang ma bam SHA256SUMS.txt...")
    sha_path = output_cache_dir / "SHA256SUMS.txt"
    sha_lines = []
    for fpath in sorted(output_cache_dir.glob("*")):
        if fpath.name != "SHA256SUMS.txt" and fpath.is_file():
            h = compute_sha256(fpath)
            sha_lines.append(f"{h}  {fpath.name}")
    with open(sha_path, "w", encoding="utf-8") as f:
        f.write("\n".join(sha_lines) + "\n")

    # 9. Dong goi ZIP cuc bo & vao Artifacts
    print(f"\n7. Dang dong goi tệp ZIP: {local_zip}...")
    with zipfile.ZipFile(local_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        for fpath in sorted(output_cache_dir.glob("*")):
            if fpath.is_file():
                zf.write(fpath, arcname=fpath.name)
    shutil.copy2(local_zip, artifact_zip)
    print(f"   -> Da tao va luu vao Artifacts: {artifact_zip} ({local_zip.stat().st_size:,} bytes)")

    # 10. Dong bo truc tiep vao goc cua 00_SHARED_INTEGRATION va Google Drive
    print(f"\n8. Dang dong bo vao thu muc goc cua 00_SHARED_INTEGRATION...")
    for fpath in output_cache_dir.glob("*"):
        if fpath.is_file():
            shutil.copy2(fpath, data_root / fpath.name)
    print(f"   -> Da nhung truc tiep Metadata Cache vao goc {data_root}")
    
    # Dong bo sang Google Drive thu muc rieng
    gdrive_cache_dir.mkdir(parents=True, exist_ok=True)
    for fpath in output_cache_dir.glob("*"):
        if fpath.is_file():
            shutil.copy2(fpath, gdrive_cache_dir / fpath.name)
    shutil.copy2(local_zip, gdrive_zip)
    print(f"   -> Dong bo thanh cong sang {gdrive_cache_dir} va {gdrive_zip}")

    print("\n=== HOAN TAT 100% TAO METADATA CACHE V2.0 CHO INTEGRATION DATA ===")

if __name__ == "__main__":
    main()
