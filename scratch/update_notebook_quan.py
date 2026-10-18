path = r'e:\KLTN-ADAS\reference_quan\THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md'

with open(path, 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Update Section 3: 5 Kaggle Input Datasets
old_sec3 = """## 3. Danh Sách 3 Kaggle Input Datasets Đính Kèm Chính Thức (Official Multi-Dataset Layout)

Tuân thủ nghiêm ngặt **Quy tắc 4.7 (Official Multi-Dataset Layout)** trong `AGENTS.md`, hệ thống đã loại bỏ hoàn toàn dataset `kltn-adas-config` và các dataset dư thừa. Notebook Phân hệ 2 chỉ yêu cầu gắn đúng **3 Kaggle Datasets chính thức**:

| STT | Tên Kaggle Dataset | Đường dẫn chính thức trên Kaggle | Thành phần bên trong | Vai trò trong Notebook |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **`kltn-adas-culane-split`** | `/kaggle/input/datasets/sonnyiscoding/kltn-adas-culane-split` | `culane_split_cache.json`, 9 kịch bản kiểm thử CULane (`test0_normal.txt` -> `test8_night.txt`) | Cung cấp tập dữ liệu và chỉ mục đánh giá 9 kịch bản CULane (Cell 2, 3, 5). |
| **2** | **`kltn-adas-integration-data`** | `/kaggle/input/datasets/sonnyiscoding/kltn-adas-integration-data` | `canonical/Integration/kitti_tracking_full_cache.json`, `canonical/KITTI/Tracking/` (18 chuỗi, 6.551 frames) | Cung cấp video thực tế để chạy Master Replay & Render MP4 (Cell 2, 7). |
| **3** | **`kltn-adas-trained-artifacts`** | `/kaggle/input/datasets/sonnyiscoding/kltn-adas-trained-artifacts` | `culane_res18.pth`, `trajectories_yolov10s.jsonl`, `pipeline_replay_frames.jsonl` | Cung cấp trọng số mô hình UFLDv2, quỹ đạo bám vết (Phân hệ 1) và cự ly metric / TTC (Phân hệ 3) (Cell 2, 6, 7). |"""

new_sec3 = """## 3. Danh Sách 5 Kaggle Input Datasets Đính Kèm Chính Thức (Official Multi-Dataset Layout)

Để vận hành trọn vẹn 100% dữ liệu thực tế và xuất đủ các deliverables (`QU-07` đến `QU-14`), Notebook Phân hệ 2 yêu cầu đính kèm đúng **5 Kaggle Datasets chính thức** (đồng bộ với kiến trúc toàn nhóm):

| STT | Tên Kaggle Dataset | Đường dẫn chính thức trên Kaggle | Thành phần bên trong | Vai trò trong Notebook |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **`kltn-adas-baseline-models`** | `/kaggle/input/datasets/sonnyiscoding/kltn-adas-baseline-models`<br>hoặc `/kaggle/input/kltn-adas-baseline-models` | `culane_res18.pth` (~53.4 MB), `depth_anything_v2_metric_vkitti_vits.pth`, `yolov10s.pt`, `SHA256SUMS.txt` | Cung cấp trọng số Deep Learning offline cho mô hình UFLDv2 ResNet-18 (Cell 2, Cell 6). |
| **2** | **`kltn-adas-culane-split`** | `/kaggle/input/datasets/sonnyiscoding/kltn-adas-culane-split`<br>hoặc `/kaggle/input/kltn-adas-culane-split` | `culane_split_cache.json`, 9 kịch bản kiểm thử CULane (`test0_normal.txt` -> `test8_night.txt`), `test.txt`, `train.txt`, `val.txt`, `dataset_manifest.json`, `SHA256SUMS.txt`, `README.md` | Cung cấp metadata cache O(1) và danh sách phân tách 9 kịch bản kiểm thử CULane (Cell 2, Cell 3, Cell 5). |
| **3** | **`kltn-adas-integration-data`** | `/kaggle/input/datasets/sonnyiscoding/kltn-adas-integration-data`<br>hoặc `/kaggle/input/kltn-adas-integration-data` | `canonical/Integration/kitti_tracking_full_cache.json`, `canonical/KITTI/Tracking/` (18 chuỗi, 6.551 frames) | Cung cấp toàn bộ video hình ảnh thực tế KITTI Tracking (834 frames cho 3 sequence 0000, 0001, 0002) để chạy Master Replay & Render MP4 (Cell 2, Cell 7). |
| **4** | **`kltn-adas-trained-artifacts`** | `/kaggle/input/datasets/sonnyiscoding/kltn-adas-trained-artifacts`<br>hoặc `/kaggle/input/kltn-adas-trained-artifacts` | `benchmark_yolov10s/trajectories_yolov10s.jsonl`, `pipeline_replay_frames.jsonl`, các bảng Pareto / Ablation report | Cung cấp kết quả bám vết thực tế của Phân hệ 1 và dữ liệu downstream cự ly / TTC để kiểm thử nối tầng liên phân hệ (Cell 2, Cell 7). |
| **5** | **`kltn-adas-source-bundle`** | `/kaggle/input/datasets/sonnyiscoding/kltn-adas-source-bundle`<br>hoặc `/kaggle/input/kltn-adas-source-bundle` | `FULL_SOURCE_BUNDLE.md` | Giải nén tự động package mã nguồn chuẩn `adas_baselines` vào `WORKSPACE` (Cell 1). |

> **Quy chế Dữ liệu Hình ảnh CULane (Do Dung lượng Lớn ~41 GiB)**:
> - Do tập dữ liệu ảnh gốc CULane có dung lượng rất lớn (~41.42 GiB), việc tải lặp lại lên private dataset sẽ làm cạn kiệt quota lưu trữ Kaggle (giới hạn 20GB).
> - Vì vậy, hệ thống phân định rõ ràng 2 cơ chế:
>   1. **Đánh giá Cấu trúc & Metadata 9 Kịch bản**: Sử dụng trực tiếp `kltn-adas-culane-split` chứa metadata cache `culane_split_cache.json` và 9 file list chính thức. Khi cần benchmark hình ảnh trên diện rộng, notebook liên kết linh hoạt tới public CULane dataset có sẵn trên Kaggle hoặc nạp từ dataset gốc.
>   2. **Thực Nghiệm Replay Toàn Hệ Thống**: Sử dụng 100% hình ảnh thực tế từ `kltn-adas-integration-data` (834 frames KITTI Tracking), bảo đảm tính thời gian thực và tương thích đồng bộ tuyệt đối giữa cả 3 phân hệ."""

assert old_sec3 in text, "old_sec3 not found in text"
text = text.replace(old_sec3, new_sec3)

# 2. Update Cell 1: Add Source Bundle Unpacker
old_cell1_end = """# Khóa 9 Kịch Bản Đánh Giá CULane Chuẩn Học Thuật (Pan et al., CVPR 2018)
CULANE_SCENARIOS = [
    "normal", "crowded", "night", "no_line", 
    "shadow", "arrow", "dazzle_light", "curve", "crossroad"
]

# Thông số hình học xe & Chuẩn cảnh báo chệch làn đường ISO 17361
STANDARD_LANE_WIDTH_METERS = 3.7
LDW_ALERT_LATERAL_OFFSET_THRESHOLD = 0.45  # mét (cảnh báo khi xe lệch khỏi tâm làn > 0.45m)
```"""

new_cell1_end = """# 5. Bung mã nguồn từ FULL_SOURCE_BUNDLE.md (Dataset kltn-adas-source-bundle)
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
        content = f.read().replace('\\r\\n', '\\n')
    repo_marker = '==== REPOSITORY_PAYLOAD_START ===='
    if repo_marker in content:
        content = content.split(repo_marker)[-1]
        blocks = content.split('=== START FILE: ')[1:]
        for b in blocks:
            rel_path = b.split(' ===')[0].strip()
            raw_content = b.split('--- RAW CONTENT BEGIN ---\\n')[1].split('\\n--- RAW CONTENT END ---')[0]
            target_path = os.path.join(WORKSPACE, rel_path)
            os.makedirs(os.path.dirname(target_path), exist_ok=True)
            with open(target_path, 'w', encoding='utf-8', newline='\\n') as out_f:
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
```"""

assert old_cell1_end in text, "old_cell1_end not found in text"
text = text.replace(old_cell1_end, new_cell1_end)

# 3. Update Cell 6: ckpt_candidates for culane_res18.pth to point to kltn-adas-baseline-models
old_ckpt = """lane_model = StandaloneUFLDR18().to(device=DEVICE, dtype=CALC_DTYPE).eval()
ckpt_candidates = [
    Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-trained-artifacts/culane_res18.pth"),
    Path("/kaggle/input/kltn-adas-trained-artifacts/culane_res18.pth"),
    CHECKPOINT_DIR / "culane_res18.pth",
    Path("./checkpoints/culane_res18.pth")
]"""

new_ckpt = """lane_model = StandaloneUFLDR18().to(device=DEVICE, dtype=CALC_DTYPE).eval()
ckpt_candidates = [
    Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-baseline-models/culane_res18.pth"),
    Path("/kaggle/input/kltn-adas-baseline-models/culane_res18.pth"),
    Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-baseline-models/checkpoints/culane_res18.pth"),
    Path("/kaggle/input/kltn-adas-baseline-models/checkpoints/culane_res18.pth"),
    Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-trained-artifacts/culane_res18.pth"),
    Path("/kaggle/input/kltn-adas-trained-artifacts/culane_res18.pth"),
    CHECKPOINT_DIR / "culane_res18.pth",
    Path("./checkpoints/culane_res18.pth")
]"""

assert old_ckpt in text, "old_ckpt not found in text"
text = text.replace(old_ckpt, new_ckpt)

with open(path, 'w', encoding='utf-8') as f:
    f.write(text)

print("SUCCESS: Updated THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md matching Kaggle layout.")
