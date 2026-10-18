path = r'e:\KLTN-ADAS\reference_quan\THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md'

with open(path, 'r', encoding='utf-8') as f:
    text = f.read()

old_cell6_ckpt = """# 2. Khởi tạo mô hình và nạp checkpoint thực nghiệm
# 2. Khởi tạo mô hình và nạp checkpoint thực nghiệm
lane_model = StandaloneUFLDR18().to(device=DEVICE, dtype=CALC_DTYPE).eval()
ckpt_candidates = [
    Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-baseline-models/culane_res18.pth"),
    Path("/kaggle/input/kltn-adas-baseline-models/culane_res18.pth"),
    Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-baseline-models/checkpoints/culane_res18.pth"),
    Path("/kaggle/input/kltn-adas-baseline-models/checkpoints/culane_res18.pth"),
    Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-trained-artifacts/culane_res18.pth"),
    Path("/kaggle/input/kltn-adas-trained-artifacts/culane_res18.pth"),
    CHECKPOINT_DIR / "culane_res18.pth",
    Path("./checkpoints/culane_res18.pth")
]
loaded_ckpt = False
for ckpt_p in ckpt_candidates:
    if ckpt_p.exists():
        try:
            state = torch.load(ckpt_p, map_location=DEVICE)
            lane_model.load_state_dict(state, strict=False)
            print(f"✅ Đã nạp thành công trọng số Deep Learning từ: {ckpt_p}")
            loaded_ckpt = True
            break
        except Exception as e:
            print(f"⚠️ Thử nạp {ckpt_p}: {e}")

if not loaded_ckpt:
    print("ℹ️ Checkpoint ngoài chưa sẵn sàng; khởi tạo trọng số mạng ResNet-18 tiêu chuẩn.")"""

new_cell6_ckpt = """# 2. Khởi tạo mô hình và nạp checkpoint thực nghiệm
lane_model = StandaloneUFLDR18().to(device=DEVICE, dtype=CALC_DTYPE).eval()

# Kiểm tra nội dung thực tế của BASELINE_MODELS_DIR
print(f"🔍 Kiểm tra BASELINE_MODELS_DIR: {BASELINE_MODELS_DIR} (Tồn tại: {BASELINE_MODELS_DIR.exists()})")
if BASELINE_MODELS_DIR.exists():
    b_items = [p.name for p in BASELINE_MODELS_DIR.iterdir()]
    print(f"   Thành phần trong BASELINE_MODELS_DIR: {b_items}")

ckpt_candidates = [
    # 1. Dạng lồng cấp thư mục do nén zip trên Kaggle (kltn-adas-baseline-models/kltn-adas-baseline-models)
    BASELINE_MODELS_DIR / "kltn-adas-baseline-models" / "culane_res18.pth",
    Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-baseline-models/kltn-adas-baseline-models/culane_res18.pth"),
    Path("/kaggle/input/kltn-adas-baseline-models/kltn-adas-baseline-models/culane_res18.pth"),
    
    # 2. Dạng trực tiếp trong thư mục gốc dataset
    BASELINE_MODELS_DIR / "culane_res18.pth",
    Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-baseline-models/culane_res18.pth"),
    Path("/kaggle/input/kltn-adas-baseline-models/culane_res18.pth"),
    
    # 3. Dạng thư mục checkpoints
    BASELINE_MODELS_DIR / "checkpoints" / "culane_res18.pth",
    Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-baseline-models/checkpoints/culane_res18.pth"),
    Path("/kaggle/input/kltn-adas-baseline-models/checkpoints/culane_res18.pth"),
    
    # 4. Fallback từ trained artifacts hoặc workspace
    TRAINED_ARTIFACTS_DIR / "culane_res18.pth",
    TRAINED_ARTIFACTS_DIR / "checkpoints" / "culane_res18.pth",
    Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-trained-artifacts/culane_res18.pth"),
    Path("/kaggle/input/kltn-adas-trained-artifacts/culane_res18.pth"),
    CHECKPOINT_DIR / "culane_res18.pth",
    Path("./checkpoints/culane_res18.pth")
]

# Tự động quét các thư mục con cấp 1 của BASELINE_MODELS_DIR (an toàn, không quét /kaggle/input)
if BASELINE_MODELS_DIR.exists():
    for sub in BASELINE_MODELS_DIR.iterdir():
        if sub.is_dir():
            cand = sub / "culane_res18.pth"
            if cand not in ckpt_candidates:
                ckpt_candidates.append(cand)

loaded_ckpt = False
for ckpt_p in ckpt_candidates:
    if ckpt_p.exists():
        try:
            state = torch.load(ckpt_p, map_location=DEVICE)
            # Chuẩn hóa state_dict từ các biến thể lưu trữ (model / state_dict / net / DataParallel)
            if isinstance(state, dict):
                if "model" in state and isinstance(state["model"], dict):
                    state = state["model"]
                elif "state_dict" in state and isinstance(state["state_dict"], dict):
                    state = state["state_dict"]
                elif "net" in state and isinstance(state["net"], dict):
                    state = state["net"]
            
            clean_state = {}
            for k, v in state.items():
                clean_k = k[7:] if k.startswith("module.") else k
                clean_state[clean_k] = v
                
            incompatible = lane_model.load_state_dict(clean_state, strict=False)
            print(f"✅ Đã nạp thành công trọng số Deep Learning từ: {ckpt_p}")
            print(f"   Trạng thái nạp: {len(clean_state)} tensor keys (missing: {len(incompatible.missing_keys)}, unexpected: {len(incompatible.unexpected_keys)})")
            loaded_ckpt = True
            break
        except Exception as e:
            print(f"⚠️ Thử nạp {ckpt_p}: {e}")

if not loaded_ckpt:
    print("ℹ️ Checkpoint ngoài chưa sẵn sàng; khởi tạo trọng số mạng ResNet-18 tiêu chuẩn.")"""

assert old_cell6_ckpt in text, "old_cell6_ckpt not found in text"
text = text.replace(old_cell6_ckpt, new_cell6_ckpt)

with open(path, 'w', encoding='utf-8') as f:
    f.write(text)

print("SUCCESS: Updated Cell 6 in THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md")
