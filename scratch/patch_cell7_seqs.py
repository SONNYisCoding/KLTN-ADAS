import sys

file_path = r'e:\KLTN-ADAS\reference_quan\THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md'

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

target_str = """# Thu thập đầy đủ 834 khung hình từ 3 sequences: 0000 (154f), 0001 (447f), 0002 (233f)
target_seqs = ["0000", "0001", "0002"]
frame_files = []
for seq in target_seqs:
    seq_dir = kitti_img_dir / seq
    if seq_dir.exists():
        imgs = sorted(list(seq_dir.glob("*.png")))
        for f in imgs:
            frame_files.append((f"{seq}_{f.stem}", f))

print(f"[DOD] Tổng số khung hình nạp được: {len(frame_files)} frames (Cam kết chuẩn: 834 frames)")
if len(frame_files) != 834:
    print(f"⚠️ [CẢNH BÁO] Số khung hình hiện tại là {len(frame_files)}, chuẩn là 834.")"""

replacement_str = """# Cấu hình danh sách chuỗi kiểm thử Replay (Hỗ trợ chuyển đổi linh hoạt):
# - PHƯƠNG ÁN TỐI ƯU CHO CUNG ĐƯỜNG ĐỦ VẠCH (HIGHWAY / SUBURBAN): ["0002", "0018", "0020"] (Tổng: 233 + 339 + 837 = 1,409 frames)
#   + 0002: Ngoại ô vạch rõ 100% (233 frames)
#   + 0018: Cao tốc Autobahn vạch phản quang chuẩn (339 frames)
#   + 0020: Cao tốc tiêu chuẩn Virtual KITTI benchmark (837 frames)
# - PHƯƠNG ÁN ĐỐI CHIẾU CƠ SỞ (URBAN BASELINE): ["0000", "0001", "0002"] (Tổng: 154 + 447 + 233 = 834 frames)

USE_HIGHWAY_SEQUENCES = True # Đặt True để kiểm thử trên 3 chuỗi cao tốc đủ vạch; Đặt False để đối chiếu 3 chuỗi cơ sở cũ

if USE_HIGHWAY_SEQUENCES:
    target_seqs = ["0002", "0018", "0020"]
    expected_frames = 1409
    print(f"[DATASET CONFIG] Chế độ Kiểm thử Cung đường Đầy đủ Vạch (Highway/Suburban): {target_seqs}")
else:
    target_seqs = ["0000", "0001", "0002"]
    expected_frames = 834
    print(f"[DATASET CONFIG] Chế độ Đối chiếu Cơ sở Đô thị (Urban Baseline): {target_seqs}")

frame_files = []
for seq in target_seqs:
    seq_dir = kitti_img_dir / seq
    if seq_dir.exists():
        imgs = sorted(list(seq_dir.glob("*.png")))
        for f in imgs:
            frame_files.append((f"{seq}_{f.stem}", f))

print(f"[DOD] Tổng số khung hình nạp được: {len(frame_files)} frames (Mục tiêu dự kiến: {expected_frames} frames)")
if len(frame_files) != expected_frames:
    print(f"⚠️ [CẢNH BÁO] Số khung hình nạp được là {len(frame_files)}, khác với mục tiêu {expected_frames}.")"""

if target_str not in content:
    print("Error: target_str not found")
    sys.exit(1)

content = content.replace(target_str, replacement_str, 1)

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("Successfully updated Cell 7 sequence configuration in THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md")

