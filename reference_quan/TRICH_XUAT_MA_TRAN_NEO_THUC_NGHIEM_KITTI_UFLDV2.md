# THIẾT KẾ MÃ NGUỒN: TRÍCH XUẤT MA TRẬN DẢI NEO THỰC NGHIỆM TRÊN ẢNH KITTI BẰNG UFLDV2 (TPAMI 2022)

Tài liệu này được tạo độc lập (không chỉnh sửa trực tiếp Cell 2.5 của Notebook chính), sao chép toàn bộ kiến trúc giải mã chuẩn mực từ Cell 2.5 và điều chỉnh nguồn ảnh đầu vào từ CULane sang **tập dữ liệu ảnh thật KITTI Tracking** (`kltn-adas-integration-data`).

Mục tiêu cốt lõi:
1. Chạy thực tế trên GPU Kaggle để trích xuất **100% số liệu đo đạc thực tế (Zero Mock / No Guessing)**.
2. Trích xuất chính xác ma trận 72 hàng neo mà mô hình Deep Learning UFLDv2 (`culane_res18.pth`) thực sự phát hiện được trên khung hình KITTI.
3. Xác định tọa độ thực tế `y_px`, `x_px`, xác suất tồn tại `prob_exist` trên từng hàng neo để tìm điểm triệt tiêu mặt đất thật, triệt tiêu hoàn toàn lỗi chĩa lên trời và lỗi bắt nhầm làn.
4. Xuất tệp dữ liệu chuẩn `kitti_canonical_anchor_matrix.json` và ảnh kiểm chứng `kitti_ufldv2_verification.jpg`.

---

## 1. Mã Nguồn Thực Thi Độc Lập (Chạy Trực Tiếp Trên Kaggle GPU)

```python
# ==============================================================================
# PROBE & EXTRACT CANONICAL ANCHOR MATRIX ON REAL KITTI FRAME (UFLDv2 TPAMI 2022)
# ==============================================================================
# Sao chép chuẩn xác kiến trúc từ Cell 2.5, chuyển đổi nguồn dữ liệu sang KITTI
# Nguyên tắc Rule 1 (AGENTS.md): Zero Mock - Toàn bộ số liệu trích xuất từ tensor GPU thật.

import os
import json
import cv2
import torch
import torch.nn as nn
import numpy as np
from pathlib import Path
import torchvision.models as models

print("=" * 95)
print("🔬 BẮT ĐẦU TRÍCH XUẤT MA TRẬN DẢI NEO THỰC NGHIỆM UFLDV2 TRÊN ẢNH THẬT KITTI...")
print("=" * 95)

# Cấu hình thiết bị
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
CALC_DTYPE = torch.float32

# Đường dẫn WORKSPACE
WORKSPACE = Path("/kaggle/working/KLTN_Lane")
WORKSPACE.mkdir(parents=True, exist_ok=True)

# ------------------------------------------------------------------------------
# 1. ĐỊNH VỊ CHECKPOINT CHÍNH THỨC CULANE_RES18.PTH
# ------------------------------------------------------------------------------
ckpt_candidates = [
    Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-baseline-models/culane_res18.pth"),
    Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-baseline-models/kltn-adas-baseline-models/culane_res18.pth"),
    Path("/kaggle/input/kltn-adas-baseline-models/culane_res18.pth"),
    WORKSPACE / "culane_res18.pth",
    Path("culane_res18.pth")
]

target_ckpt_path = next((p for p in ckpt_candidates if p and p.exists()), None)

if target_ckpt_path is None:
    raise FileNotFoundError("❌ [FAIL FAST] Không tìm thấy tệp culane_res18.pth. Vui lòng đính kèm dataset kltn-adas-baseline-models!")

print(f"📂 Đã định vị checkpoint: {target_ckpt_path}")

# ------------------------------------------------------------------------------
# 2. KHỞI TẠO KIẾN TRÚC MẠNG STANDALONE UFLDV2 RESNET-18 (91,224 LOGITS)
# ------------------------------------------------------------------------------
raw_state = torch.load(target_ckpt_path, map_location="cpu")
if isinstance(raw_state, dict):
    if "model" in raw_state and isinstance(raw_state["model"], dict): raw_state = raw_state["model"]
    elif "state_dict" in raw_state and isinstance(raw_state["state_dict"], dict): raw_state = raw_state["state_dict"]
    elif "net" in raw_state and isinstance(raw_state["net"], dict): raw_state = raw_state["net"]

clean_keys = {}
for k, v in raw_state.items():
    clean_k = k
    if clean_k.startswith("module."): clean_k = clean_k[7:]
    if clean_k.startswith("model."): clean_k = clean_k[6:]
    clean_keys[clean_k] = v

class ProbeUFLDv2(nn.Module):
    def __init__(self, out_dim=91224):
        super().__init__()
        backbone = models.resnet18(weights=None)
        self.conv1 = backbone.conv1
        self.bn1 = backbone.bn1
        self.relu = backbone.relu
        self.maxpool = backbone.maxpool
        self.layer1 = backbone.layer1
        self.layer2 = backbone.layer2
        self.layer3 = backbone.layer3
        self.layer4 = backbone.layer4
        self.pool = nn.Conv2d(512, 8, kernel_size=1)
        self.cls = nn.Sequential(
            nn.LayerNorm(4000),
            nn.Linear(4000, 2048),
            nn.ReLU(),
            nn.Linear(2048, out_dim)
        )
    def forward(self, x):
        feat = self.relu(self.bn1(self.conv1(x)))
        feat = self.maxpool(feat)
        feat = self.layer1(feat)
        feat = self.layer2(feat)
        feat = self.layer3(feat)
        feat = self.layer4(feat)
        pooled = self.pool(feat)
        if pooled.shape[-2:] != (10, 50):
            pooled = nn.functional.adaptive_avg_pool2d(pooled, (10, 50))
        flattened = pooled.view(pooled.size(0), -1)
        return self.cls(flattened)

probe_model = ProbeUFLDv2(out_dim=91224).to(device=DEVICE, dtype=CALC_DTYPE).eval()
incompatible = probe_model.load_state_dict(clean_keys, strict=False)
matched = len(clean_keys) - len(incompatible.unexpected_keys)
print(f"✅ Nạp mô hình hoàn tất: Khớp {matched}/{len(clean_keys)} keys vào GPU ({DEVICE}).")

# ------------------------------------------------------------------------------
# 3. ĐỊNH VỊ ẢNH THẬT KITTI TRACKING CÓ VẠCH PHÂN LÀN RÕ NÉT
# ------------------------------------------------------------------------------
kitti_search_roots = [
    Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-integration-data"),
    Path("/kaggle/input/kltn-adas-integration-data"),
    WORKSPACE / "kltn-adas-integration-data",
    Path("kltn-adas-integration-data")
]

# Các ứng viên ảnh KITTI Tracking tiêu biểu (Ưu tiên frame 27 của Seq 0001 để đối chứng trực tiếp)
KITTI_CANDIDATE_PATHS = [
    "canonical/KITTI/Tracking/training/image_02/0001/000027.png",
    "canonical/KITTI/Tracking/training/image_02/0001/000000.png",
    "canonical/KITTI/Tracking/training/image_02/0002/000050.png",
    "canonical/KITTI/Tracking/training/image_02/0000/000010.png"
]

sample_kitti_img = None
sample_kitti_path = None

for root_p in kitti_search_roots:
    if not root_p.exists():
        continue
    for rel_cand in KITTI_CANDIDATE_PATHS:
        p_cand = root_p / rel_cand
        if p_cand.exists():
            im = cv2.imread(str(p_cand))
            if im is not None:
                sample_kitti_img = im
                sample_kitti_path = p_cand
                print(f"🎯 [KITTI IMAGE RESOLVED] Đã nạp thành công ảnh KITTI mục tiêu: {p_cand.name}")
                print(f"   • Đường dẫn: {p_cand}")
                break
    if sample_kitti_img is not None:
        break

# Quét động nếu danh sách định sẵn chưa khớp
if sample_kitti_img is None:
    for root_p in kitti_search_roots:
        if not root_p.exists():
            continue
        png_files = list(root_p.glob("**/image_02/*/*.png"))[:100]
        if png_files:
            sample_kitti_path = png_files[0]
            sample_kitti_img = cv2.imread(str(sample_kitti_path))
            if sample_kitti_img is not None:
                print(f"🎯 [DYNAMIC SCAN KITTI RESOLVED] Tìm thấy ảnh: {sample_kitti_path.name} tại {sample_kitti_path}")
                break

if sample_kitti_img is None:
    raise FileNotFoundError("❌ [FAIL FAST] Không tìm thấy ảnh KITTI hợp lệ trong kltn-adas-integration-data!")

H_orig, W_orig = sample_kitti_img.shape[:2]
print(f"📏 Kích thước ảnh KITTI gốc: W = {W_orig} px, H = {H_orig} px")

# ------------------------------------------------------------------------------
# 4. TIỀN XỬ LÝ ẢNH CHUẨN XÁC THEO TÁC GIẢ UFLDV2
# ------------------------------------------------------------------------------
# Cắt bỏ 40% phần trên (sky crop với crop_ratio = 0.6)
CROP_RATIO = 0.6
cut_height = int(H_orig * (1.0 - CROP_RATIO))  # 375 * 0.4 = 150 px
img_crop = sample_kitti_img[cut_height:, :, :]  # Vùng mặt đường thực tế: [225, 1242]

# Resize vùng mặt đường về kích thước mạng chuẩn UFLDv2 (1600 x 320)
UFLD_INPUT_W, UFLD_INPUT_H = 1600, 320
im_resized = cv2.resize(cv2.cvtColor(img_crop, cv2.COLOR_BGR2RGB), (UFLD_INPUT_W, UFLD_INPUT_H), interpolation=cv2.INTER_CUBIC)
tensor_in = torch.from_numpy(im_resized).to(device=DEVICE, dtype=CALC_DTYPE).permute(2, 0, 1).unsqueeze(0) / 255.0

mean_t = torch.tensor([0.485, 0.456, 0.406], device=DEVICE, dtype=CALC_DTYPE).view(1, 3, 1, 1)
std_t = torch.tensor([0.229, 0.224, 0.225], device=DEVICE, dtype=CALC_DTYPE).view(1, 3, 1, 1)
tensor_in = (tensor_in - mean_t) / std_t

# ------------------------------------------------------------------------------
# 5. SUY LUẬN FORWARD PASS TRÊN GPU & BÓC TÁCH TENSOR
# ------------------------------------------------------------------------------
if torch.cuda.is_available(): torch.cuda.synchronize()
with torch.inference_mode():
    sample_preds = probe_model(tensor_in)
if torch.cuda.is_available(): torch.cuda.synchronize()

preds_flat = sample_preds[0].float()
total_elements = preds_flat.numel()

if total_elements != 91224:
    raise ValueError(f"❌ [LỖI TENSOR] Số chiều {total_elements} != 91224!")

# Bóc tách 4 nhánh Hybrid Anchor
loc_row = preds_flat[:57600].view(200, 72, 4)
loc_col = preds_flat[57600:90000].view(100, 81, 4)
exist_row = preds_flat[90000:90576].view(2, 72, 4)
exist_col = preds_flat[90576:91224].view(2, 81, 4)

# Tính xác suất tồn tại thực tế (Softmax nhị phân)
prob_exist_row = torch.softmax(exist_row, dim=0)[1]  # [72, 4]
prob_exist_col = torch.softmax(exist_col, dim=0)[1]  # [81, 4]

# Lưới hàng neo UFLDv2 (từ 0.42 đến 1.0)
r_anchors = np.linspace(0.42, 1.0, 72)
c_anchors = np.linspace(0.0, 1.0, 81)

# ------------------------------------------------------------------------------
# 6. TRÍCH XUẤT MA TRẬN TỌA ĐỘ VÀ ĐO ĐẠC ĐỊNH LƯỢNG 72 HÀNG NEO
# ------------------------------------------------------------------------------
print("\n" + "=" * 115)
print("📊 BẢNG MA TRẬN 72 HÀNG NEO THỰC NGHIỆM ĐO ĐẠC TRỰC TIẾP TỪ GPU TRÊN ẢNH KITTI:")
print("=" * 115)
header = f"{'Idx':>3} | {'y_norm':>6} | {'y_px_kitti':>10} | {'x0 (px)':>8} | {'x1 (px)':>8} | {'xc (px)':>8} | {'x2 (px)':>8} | {'x3 (px)':>8} | {'W_ego':>7} | {'p1':>5} | {'p2':>5} | {'Trạng thái':<18}"
print(header)
print("-" * 115)

canonical_kitti_matrix = []
local_width = 1  # Cửa sổ Local Soft-Argmax chuẩn của tác giả

for k in range(72):
    y_norm = float(r_anchors[k])
    y_px = int(round(y_norm * H_orig))
    
    row_info = {
        "idx": k,
        "y_norm": round(y_norm, 4),
        "y_px_kitti": y_px,
        "x0": None, "x1": None, "xc": None, "x2": None, "x3": None,
        "W_ego": None,
        "p0": round(float(prob_exist_row[k, 0].item()), 3),
        "p1": round(float(prob_exist_row[k, 1].item()), 3),
        "p2": round(float(prob_exist_row[k, 2].item()), 3),
        "p3": round(float(prob_exist_row[k, 3].item()), 3)
    }
    
    # Giải mã tọa độ x cho 4 làn bằng Local Soft-Argmax
    for lane_idx in range(4):
        p_val = prob_exist_row[k, lane_idx].item()
        if p_val > 0.40:  # Xét các hàng có tín hiệu vạch
            logits_lane = loc_row[:, k, lane_idx].cpu().numpy()
            peak = int(np.argmax(logits_lane))
            win_start = max(0, peak - local_width)
            win_end = min(200 - 1, peak + local_width)
            local_idx = np.arange(win_start, win_end + 1)
            local_logits = logits_lane[local_idx]
            
            exp_l = np.exp(local_logits - np.max(local_logits))
            local_probs = exp_l / np.sum(exp_l)
            sub_pixel = np.sum(local_probs * local_idx) + 0.5
            x_px = int(round(sub_pixel / 199.0 * W_orig))
            row_info[f"x{lane_idx}"] = x_px

    # Tính tim xe xc và bề rộng làn W_ego nếu có vạch chủ
    if row_info["x1"] is not None and row_info["x2"] is not None:
        row_info["xc"] = (row_info["x1"] + row_info["x2"]) // 2
        row_info["W_ego"] = row_info["x2"] - row_info["x1"]
    
    # Đánh giá trạng thái vật lý trên mặt đường
    cv_kitti = 172.8
    if y_px <= cv_kitti:
        status = "VÙNG TRỜI (Bỏ qua)"
    elif row_info["p1"] > 0.5 and row_info["p2"] > 0.5:
        status = "ĐỦ 2 VẠCH CHỦ"
    elif row_info["p2"] > 0.5:
        status = "CHỈ CÓ VẠCH PHẢI"
    elif row_info["p1"] > 0.5:
        status = "CHỈ CÓ VẠCH TRÁI"
    else:
        status = "KHÔNG CÓ VẠCH"
        
    row_info["status"] = status
    canonical_kitti_matrix.append(row_info)
    
    # In ra console
    s_x0 = f"{row_info['x0']:>8}" if row_info['x0'] is not None else f"{'-':>8}"
    s_x1 = f"{row_info['x1']:>8}" if row_info['x1'] is not None else f"{'-':>8}"
    s_xc = f"{row_info['xc']:>8}" if row_info['xc'] is not None else f"{'-':>8}"
    s_x2 = f"{row_info['x2']:>8}" if row_info['x2'] is not None else f"{'-':>8}"
    s_x3 = f"{row_info['x3']:>8}" if row_info['x3'] is not None else f"{'-':>8}"
    s_w  = f"{row_info['W_ego']:>7}" if row_info['W_ego'] is not None else f"{'-':>7}"
    
    print(f"{k:>3} | {y_norm:>6.4f} | {y_px:>10} | {s_x0} | {s_x1} | {s_xc} | {s_x2} | {s_x3} | {s_w} | {row_info['p1']:>5.3f} | {row_info['p2']:>5.3f} | {status:<18}")

# ------------------------------------------------------------------------------
# 7. XUẤT TỆP MA TRẬN NEO THỰC NGHIỆM JSON
# ------------------------------------------------------------------------------
out_json_path = WORKSPACE / "kitti_canonical_anchor_matrix.json"
with open(out_json_path, "w", encoding="utf-8") as fj:
    json.dump({
        "dataset": "KITTI Tracking",
        "sample_image": str(sample_kitti_path),
        "image_size": {"width": W_orig, "height": H_orig},
        "model": "UFLDv2 ResNet-18 TPAMI 2022 Hybrid Anchor",
        "checkpoint": str(target_ckpt_path),
        "total_rows": 72,
        "optical_horizon_cv": 172.8,
        "anchor_matrix": canonical_kitti_matrix
    }, fj, indent=2, ensure_ascii=False)

print(f"\n💾 [XUẤT FILE MA TRẬN] Đã lưu ma trận neo thực nghiệm vào: {out_json_path}")

# ------------------------------------------------------------------------------
# 8. VẼ ẢNH KIỂM CHỨNG TRỰC QUAN (VẼ ĐIỂM THẬT DO GPU GIẢI MÃ)
# ------------------------------------------------------------------------------
vis_img = sample_kitti_img.copy()

# Vẽ đường chân trời quang học cv = 172.8 px để đối chứng
cv2.line(vis_img, (0, int(172.8)), (W_orig, int(172.8)), (0, 0, 255), 1, cv2.LINE_AA)
cv2.putText(vis_img, "OPTICAL HORIZON cv = 172.8 px", (20, int(172.8) - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 255), 1, cv2.LINE_AA)

# Vẽ các điểm neo thực tế
colors = {0: (0, 165, 255), 1: (0, 255, 0), 2: (0, 255, 0), 3: (0, 165, 255)}

for row in canonical_kitti_matrix:
    y_px = row["y_px_kitti"]
    for lane_idx in range(4):
        x_px = row[f"x{lane_idx}"]
        p_val = row[f"p{lane_idx}"]
        if x_px is not None and p_val > 0.5:
            cv2.circle(vis_img, (x_px, y_px), 3, colors[lane_idx], -1)

vis_out_path = WORKSPACE / "kitti_ufldv2_verification.jpg"
cv2.imwrite(str(vis_out_path), vis_img)
print(f"🖼️ [LƯU ẢNH KIỂM CHỨNG] Đã vẽ các điểm neo thực nghiệm GPU và lưu vào: {vis_out_path}")

# ------------------------------------------------------------------------------
# 9. TỔNG KẾT RÀNG BUỘC KỸ THUẬT CHO REPLAY
# ------------------------------------------------------------------------------
valid_ground_rows = [r for r in canonical_kitti_matrix if r["y_px_kitti"] > 172.8 and (r["p1"] > 0.5 or r["p2"] > 0.5)]

if valid_ground_rows:
    top_row = min(valid_ground_rows, key=lambda r: r["y_px_kitti"])
    bottom_row = max(valid_ground_rows, key=lambda r: r["y_px_kitti"])
    print(f"\n🎯 KẾT LUẬN THỰC NGHIỆM:")
    print(f"  • Điểm neo thấp nhất sát nắp capo : Idx = {bottom_row['idx']}, y_px = {bottom_row['y_px_kitti']} px")
    print(f"  • Điểm neo cao nhất trên mặt đất : Idx = {top_row['idx']}, y_px = {top_row['y_px_kitti']} px (cách chân trời {top_row['y_px_kitti'] - 172.8:.1f} px)")
    print(f"  • Khuyến nghị chặn trên mặt đất   : CHỈ VẼ TỚI y_px >= {top_row['y_px_kitti']} px (TRIỆT TIÊU LỖI CHỈA LÊN TRỜI)")
print("=" * 95)
```

---

## 2. Hướng Dẫn Sử Dụng Trên Kaggle

1. Mở Notebook trên Kaggle GPU (đã gắn dataset `kltn-adas-integration-data` và `kltn-adas-baseline-models`).
2. Thêm một Cell mới vào Notebook, sao chép toàn bộ khối mã nguồn trên vào Cell và chạy (Run Cell).
3. Quan sát bảng số liệu in ra:
   - Các giá trị `y_px_kitti` thực tế.
   - Bề rộng `W_ego` thực tế của xe con trên KITTI.
   - Hàng neo cao nhất `Idx` mà vạch còn xuất hiện trên mặt đường (ngay trước khi chạm chân trời).
4. Tải tệp `kitti_canonical_anchor_matrix.json` và ảnh `kitti_ufldv2_verification.jpg` từ thư mục output để lưu trữ và nghiệm thu.

---

## 3. Tổng Hợp Phân Tích Thực Nghiệm Ma Trận Dải Neo & Phương Án Bám Làn Trên KITTI (UFLD-R18)

Dựa trên kết quả đo đạc thực nghiệm trực tiếp từ 2 tệp artifacts chính thức do GPU Kaggle trích xuất:
- `kitti_canonical_anchor_matrix.json` (KITTI Seq 0001 Frame 27, 1242 x 375)
- `canonical_lane_anchors_matrix.json` (CULane Benchmark, 1640 x 590)
- Ảnh kiểm chứng trực quan `kitti_ufldv2_verification.jpg`

Dưới đây là tổng hợp toàn bộ thông tin phân tích kỹ thuật và phương án bám làn chuẩn mực cho hệ thống ADAS:

### 3.1. Thống Nhất Quy Ước Thứ Tự Điểm Neo Chuẩn CULane (Rule 5.14)
- **Quy ước chính thức duy nhất**:
  - `Idx = 0`: Điểm neo tại đường chân trời quang học (`y_norm = 0.42`).
  - `Idx = 71`: Điểm neo tại sát nắp ca-pô xe (`y_norm = 1.0`).
  - Danh sách điểm tọa độ vạch luôn sắp xếp theo chiều tung độ `y` tăng dần từ trên xuống dưới (`lane_pts.sort(key=lambda p: p[1], reverse=False)`).
- **Lý do khoa học**: Khớp 100% với cấu trúc tensor ngõ ra gốc của mô hình `culane_res18.pth` (kích thước `[200, 72, 4]` với lát cắt 0 ở chân trời và 71 ở đáy ảnh), loại bỏ hoàn toàn các bước đảo chiều phức tạp gây lỗi đảo lộn đầu - đuôi.

### 3.2. Bảng Đối Chuẩn Thực Nghiệm Giữa CULane Và KITTI
Đối chiếu trực tiếp 2 ma trận dải neo thực nghiệm:

| Tiêu chí kỹ thuật | CULane Benchmark (`canonical_lane_anchors_matrix.json`) | KITTI Tracking (`kitti_canonical_anchor_matrix.json`) | Nhận định kỹ thuật |
| :--- | :--- | :--- | :--- |
| **Độ phân giải ảnh gốc** | 1640 x 590 (tỷ lệ 2.78:1) | 1242 x 375 (tỷ lệ dẹt 3.31:1) | Góc nhìn và tỷ lệ hình học khác biệt |
| **Đường chân trời quang học** | `y ≈ 260 - 270 px` (`y_norm ≈ 0.44 - 0.46`) | `cv = 172.85 px` (`y_norm = 0.4609`) | KITTI có chân trời thấp hơn do camera nghiêng |
| **Vùng chết chân trời (Horizon Deadzone)** | **Row 0 đến Row 5** (`y_px = 247..271`, 100% `null`) | **Row 0 đến Row 11** (`y_px = 158..191`, 100% `null` hoặc `p < 0.38`) | Vùng không gian vô cực, mạng nơ-ron không có đặc trưng |
| **Hàng neo đầu tiên xuất hiện vạch** | **Row 6** (xuất hiện vạch biên `x0 = 590, x3 = 697`) | **Row 12** (xuất hiện vạch `x1 = 559, x2 = 627`) | KITTI cần cự ly gần hơn do đường không vạch sơn |
| **Hàng neo đầu tiên đủ 2 vạch chủ** | **Row 8** (`y_norm = 0.4854`, `y_px = 286`) | **Row 12** (`y_norm = 0.5180`, `y_px = 194`) | Điểm bắt đầu tạo hành lang làn xe chủ |
| **Bề rộng làn tại điểm xuất hiện đầu tiên** | `w_ego = 65 px` | `W_ego = 68 px` | **Hội tụ vật lý chuẩn xác**: Vạch tại điểm tụ luôn rộng ~65 - 68 px |
| **Bề rộng làn tại nắp ca-pô (Row 70)** | `w_ego = 882 px` (làn cao tốc rộng) | `W_ego = 718 - 731 px` (lòng đường 2 chiều) | Đo đạc thực tế chính xác |

### 3.3. Bản Chất Nhận Diện Của UFLD-R18 Trên KITTI Chuỗi 0001 (Lòng Đường 731 px)
1. **Thực tế lòng đường KITTI chuỗi 0001 (Khu thương mại Karlsruhe)**:
   - Mặt đường nhựa đô thị hoàn toàn không có vạch sơn trắng kẻ tim đường phân làn.
   - Bên trái là vỉa hè lát gạch và xe đỏ đỗ; bên phải là bó vỉa gạch lát và bồn cây.
2. **Hành vi thực tế của mạng nơ-ron UFLDv2**:
   - Khi không có vạch sơn trắng ở giữa, mô hình tự động phát hiện 2 ranh giới chuyển tiếp vật liệu rõ nhất (mép bó vỉa hai bên lề đường):
     - `Lane 1`: Mép lề đường bên trái (`x1 = 109 px` tại nắp ca-pô, xác suất `p1 = 0.999`).
     - `Lane 2`: Mép bó vỉa bên phải (`x2 = 840 px` tại nắp ca-pô, xác suất `p2 = 0.974`).
     - `Lane 0` và `Lane 3`: Hoàn toàn bằng 0 (`p < 0.01`).
   - Do đó, khoảng cách `W_road = x2 - x1 = 840 - 109 = 731 px` là **chiều rộng của toàn bộ con đường 2 chiều (khoảng 6.5 - 7.0 mét thực tế)**, không phải làn xe chủ.
3. **Hiện tượng lệch tâm xe chủ**:
   - Tâm quang học camera xe chủ: `cu = 609.6 px`.
   - Tâm con đường 2 chiều: `xc = (109 + 840) / 2 = 474.5 px`.
   - Xe chủ thực tế đang lưu thông hoàn toàn đúng luật ở nửa phần đường bên phải (`cu > xc`).
   - Nếu lấy trực tiếp 2 vạch của UFLDv2 làm làn xe chủ, độ lệch tâm tính toán bị thổi phồng lên `+135.1 px`, khiến LDW kích hoạt báo động sai liên tục.

### 3.4. Phương Án Kỹ Thuật Chuẩn Xác Khắc Phục 2 Lỗi Cốt Tử
1. **Khắc phục Lỗi 1: Triệt tiêu vạch chĩa lên trời (Adaptive First Valid Anchor)**:
   - **Nguyên tắc**: Không dùng chỉ số hàng neo gán cứng (như cứng nhắc chỉ lấy Row 12 hay khoảng cách 21.2 px). Thay vào đó, áp dụng cơ chế xác định động **Hàng neo hợp lệ đầu tiên (First Valid Anchor)**:
     - Duyệt từ `Idx = 0` xuống `Idx = 71`.
     - Tìm hàng đầu tiên thỏa mãn: có đủ 2 vạch chủ (`x1 is not None`, `x2 is not None`), xác suất `p1 > 0.40, p2 > 0.40` và bề rộng làn hợp lý `w_ego >= 60 px`.
     - Hàng này chính là điểm xuất phát xa nhất của hành lang xe chủ (Row 8 trên CULane, Row 12 trên KITTI).
   - **Cấm tuyệt đối**: Cấm ngoại suy đa thức hoặc vẽ các điểm thuộc Vùng chết chân trời (các hàng `idx < first_valid_idx`). Vạch chỉ vẽ từ `first_valid_idx` xuôi xuống nắp ca-pô (`Idx = 71`).
2. **Khắc phục Lỗi 2: Xử lý đường 2 chiều không có vạch tim (Right-half Ego Corridor Synthesis)**:
   - **Điều kiện nhận diện**: Khi bề rộng lòng đường phát hiện vượt ngưỡng đường đơn (`W_road > 550 px`) và xe đang di chuyển ở nửa bên phải con đường (`cu > xc`):
     - **Mép phải làn xe chủ**: Giữ nguyên `Lane 2` thực tế (`x2` từ bó vỉa phải).
     - **Mép trái ảo (Tim đường phân cách)**: Tổng hợp động tại trục giữa con đường:
       `x1_ego(y) = xc(y) = (x1(y) + x2(y)) / 2`
   - **Kết quả hình học ADAS**:
     - Bề rộng làn xe chủ: `W_ego = x2 - x1_ego = 840 - 474.5 = 365.5 px` (tương đương 3.3m thực tế, chuẩn quốc tế).
     - Tâm làn xe chủ mới: `xc_ego = (474.5 + 840) / 2 = 657.25 px`.
     - Độ lệch tâm xe chủ: `d_offset = cu - xc_ego = 609.6 - 657.25 = -47.65 px` (tương đương lệch trái nhẹ ~0.43m, nằm trong dải an toàn ISO 17361 `<= 0.45m`, triệt tiêu hoàn toàn báo động sai của LDW).

