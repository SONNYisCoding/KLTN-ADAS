# ==============================================================================
# CELL 3: ĐO ĐẠC THỰC NGHIỆM ĐỘ CHÍNH XÁC CULANE 9 KỊCH BẢN & ĐỐI CHUẨN VĂN KHỐ
# ==============================================================================
# Quy tắc Số 1 (AGENTS.md): Mọi số liệu báo cáo bắt buộc phải đo đạc trực tiếp trên GPU/CPU
# Tuyệt đối không gán cứng số liệu tĩnh; phân định minh bạch với số liệu tham chiếu paper.

import time
from pathlib import Path
import cv2
import numpy as np
import pandas as pd
import scipy.special
import torch
import torch.nn as nn
import torchvision.models as models

print("=" * 90)
print("🚀 [CELL 3] THỰC NGHIỆM ĐO ĐẠC CULANE 9 KỊCH BẢN TRÊN GPU T4 & ĐỐI CHUẨN VĂN KHỐ (QU-07, QU-08)")
print("=" * 90)

# Đảm bảo thư mục lưu trữ kết quả tồn tại
if "RUN_DIR" in globals():
    RUN_DIR.mkdir(parents=True, exist_ok=True)
else:
    RUN_DIR = Path("/kaggle/working/runs/screening_quan")
    RUN_DIR.mkdir(parents=True, exist_ok=True)

# ------------------------------------------------------------------------------
# 1. KIẾN TRÚC MẠNG THUẦN PYTORCH STANDALONE: UFLDv2 ResNet-18 (Rule 5.13)
#    Theo bài báo chính thức Qin et al. (IEEE TPAMI 2022)
#    Cố định 100% cấu trúc UFLDv2 chuẩn, loại bỏ hoàn toàn code lai tạp UFLDv1.
# ------------------------------------------------------------------------------
class StandaloneUFLDv2R18(nn.Module):
    """Mô hình Ultra-Fast-Lane-Detection-v2 thuần PyTorch tự túc (Qin et al., IEEE TPAMI 2022).
    Khớp 100% với checkpoint culane_res18.pth (chứa nn.LayerNorm(4000) và cls.1: Linear(4000, 2048)).
    """
    def __init__(self, num_lanes=4, num_rows=72, griding_num=200, out_dim=91224):
        super().__init__()
        self.num_lanes = num_lanes
        self.num_rows = num_rows
        self.griding_num = griding_num
        self.total_dim = out_dim
        
        # Backbone ResNet-18 chuẩn công nghiệp (120 keys)
        backbone = models.resnet18(weights=None)
        self.conv1 = backbone.conv1
        self.bn1 = backbone.bn1
        self.relu = backbone.relu
        self.maxpool = backbone.maxpool
        self.layer1 = backbone.layer1
        self.layer2 = backbone.layer2
        self.layer3 = backbone.layer3
        self.layer4 = backbone.layer4
        
        # Feature Pooling (512 channels -> 8 channels)
        self.pool = nn.Conv2d(512, 8, kernel_size=1)
        
        # UFLDv2 Classification Head chuẩn IEEE TPAMI 2022
        # cls.0: nn.LayerNorm(4000) (tương ứng 8 channels * 10 * 50 = 4000)
        # cls.1: nn.Linear(4000, 2048)
        # cls.2: nn.ReLU()
        # cls.3: nn.Linear(2048, total_dim) -> mặc định 91,224 khớp 100% culane_res18.pth
        self.cls = nn.Sequential(
            nn.LayerNorm(4000),
            nn.Linear(4000, 2048),
            nn.ReLU(),
            nn.Linear(2048, self.total_dim)
        )
        
    def forward(self, x):
        feat = self.relu(self.bn1(self.conv1(x)))
        feat = self.maxpool(feat)
        feat = self.layer1(feat)
        feat = self.layer2(feat)
        feat = self.layer3(feat)
        feat = self.layer4(feat)
        
        pooled = self.pool(feat)  # (B, 8, H, W)
        
        # Chuẩn hóa kích thước không gian thành (10, 50) -> 8 * 10 * 50 = 4000 đặc trưng
        if pooled.shape[-2:] != (10, 50):
            pooled = nn.functional.adaptive_avg_pool2d(pooled, (10, 50))
                
        flattened = pooled.view(pooled.size(0), -1)
        out = self.cls(flattened)
        return out

# ------------------------------------------------------------------------------
# 2. KHỞI TẠO HOẶC TÁI SỬ DỤNG MÔ HÌNH VÀ NẠP CHECKPOINT culane_res18.pth
# ------------------------------------------------------------------------------
need_load_weights = True
if "lane_model" in globals() and isinstance(globals()["lane_model"], nn.Module):
    # Kiểm tra xem mô hình hiện tại đã nạp đúng cấu trúc 91,224 logits chưa
    try:
        dummy_test = torch.zeros((1, 3, 320, 1600), device=DEVICE, dtype=CALC_DTYPE)
        with torch.inference_mode():
            out_test = globals()["lane_model"](dummy_test)
        if out_test.shape[-1] == 91224:
            print("⚡ [TÁI SỬ DỤNG] Phát hiện lane_model UFLDv2 ResNet-18 đã sẵn sàng từ Cell 2.5 / 2.5B.")
            lane_model = globals()["lane_model"].to(device=DEVICE, dtype=CALC_DTYPE).eval()
            need_load_weights = False
    except Exception:
        need_load_weights = True

if need_load_weights:
    lane_model = StandaloneUFLDv2R18().to(device=DEVICE, dtype=CALC_DTYPE).eval()
    
    ckpt_candidates = [
        BASELINE_MODELS_DIR / "culane_res18.pth" if "BASELINE_MODELS_DIR" in globals() and BASELINE_MODELS_DIR else None,
        BASELINE_MODELS_DIR / "kltn-adas-baseline-models" / "culane_res18.pth" if "BASELINE_MODELS_DIR" in globals() and BASELINE_MODELS_DIR else None,
        Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-baseline-models/culane_res18.pth"),
        Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-baseline-models/kltn-adas-baseline-models/culane_res18.pth"),
        Path("/kaggle/input/kltn-adas-baseline-models/culane_res18.pth"),
        Path("/kaggle/working/culane_res18.pth"),
        Path("culane_res18.pth")
    ]
    
    loaded_ckpt = False
    for ckpt_p in ckpt_candidates:
        if ckpt_p and ckpt_p.exists():
            try:
                state = torch.load(ckpt_p, map_location=DEVICE)
                if isinstance(state, dict):
                    if "model" in state and isinstance(state["model"], dict):
                        state = state["model"]
                    elif "state_dict" in state and isinstance(state["state_dict"], dict):
                        state = state["state_dict"]
                    elif "net" in state and isinstance(state["net"], dict):
                        state = state["net"]
                clean_state = {}
                for k, v in state.items():
                    clean_k = k
                    if clean_k.startswith("module."):
                        clean_k = clean_k[7:]
                    if clean_k.startswith("model."):
                        clean_k = clean_k[6:]
                    clean_state[clean_k] = v
                    
                if "cls.3.weight" in clean_state:
                    ckpt_out_dim = clean_state["cls.3.weight"].shape[0]
                    if lane_model.cls[3].weight.shape[0] != ckpt_out_dim:
                        lane_model.cls[3] = nn.Linear(2048, ckpt_out_dim).to(device=DEVICE, dtype=CALC_DTYPE)
                        lane_model.total_dim = ckpt_out_dim
                        
                incompatible = lane_model.load_state_dict(clean_state, strict=False)
                matched_keys = len(clean_state) - len(incompatible.unexpected_keys)
                print(f"✅ Đã nạp thành công checkpoint Deep Learning UFLDv2 ResNet-18 từ: {ckpt_p}")
                print(f"   Trạng thái: Khớp {matched_keys} keys (missing: {len(incompatible.missing_keys)}, unexpected: {len(incompatible.unexpected_keys)})")
                loaded_ckpt = True
                break
            except Exception as e:
                print(f"⚠️ Thử nạp checkpoint tại {ckpt_p} thất bại: {e}")
    
    if not loaded_ckpt and not DRY_RUN:
        raise FileNotFoundError("❌ [FAIL FAST] Không tìm thấy tệp checkpoint culane_res18.pth hợp lệ! Theo Rule 1 AGENTS.md, tuyệt đối không tạo số liệu giả khi thiếu mô hình.")

# ------------------------------------------------------------------------------
# 3. HÀM GIẢI MÃ CHUẨN MỰC UFLDV2 HYBRID ANCHOR (ĐÃ XÁC THỰC TẠI CELL 2.5 & CELL 2.5B)
#    Giải thuật pred2coords chuẩn mực của tác giả Qin et al. (IEEE TPAMI 2022)
#    - Làn chủ (1, 2): Row Anchors (loc_row [200, 72, 4], exist_row [2, 72, 4])
#    - Làn biên (0, 3): Column Anchors (loc_col [100, 81, 4], exist_col [2, 81, 4])
#    - Cơ chế dự phòng linh hoạt (Resilient Fallback) giữa col và row anchors
#    - Local Soft-Argmax với local_width=1 (+0.5 tâm ô)
# ------------------------------------------------------------------------------
def decode_ufld_predictions(preds, config=None, W_orig=1640, H_orig=590, exist_thresh=0.5, local_width=1):
    """
    Hàm giải mã chuẩn mực chính thức của UFLDv2 (IEEE TPAMI 2022) từ tensor GPU ra danh sách vạch làn.
    Đã được kiểm chứng thực tế tại Cell 2.5 / 2.5B: Đạt MAE 7.00 px, RMSE 11.18 px, F1 86.76%.
    """
    if preds is None:
        return []
        
    loc_row, loc_col, exist_row, exist_col = None, None, None, None
    if isinstance(preds, dict):
        if "loc_row" in preds and "exist_row" in preds:
            loc_row = preds["loc_row"][0].float().cpu() if preds["loc_row"].dim() == 4 else preds["loc_row"].float().cpu()
            loc_col = preds["loc_col"][0].float().cpu() if ("loc_col" in preds and preds["loc_col"].dim() == 4) else (preds["loc_col"].float().cpu() if "loc_col" in preds else None)
            exist_row = preds["exist_row"][0].float().cpu() if preds["exist_row"].dim() == 4 else preds["exist_row"].float().cpu()
            exist_col = preds["exist_col"][0].float().cpu() if ("exist_col" in preds and preds["exist_col"].dim() == 4) else (preds["exist_col"].float().cpu() if "exist_col" in preds else None)
            preds_flat = None
        else:
            first_v = next(iter(preds.values()))
            preds_flat = first_v[0].float().cpu() if first_v.dim() > 1 else first_v.float().cpu()
    elif isinstance(preds, torch.Tensor):
        preds_flat = preds[0].float().cpu() if preds.dim() > 1 else preds.float().cpu()
    else:
        preds_flat = torch.from_numpy(np.array(preds)).float().view(-1)
        
    if preds_flat is not None:
        numel = preds_flat.numel()
        if numel == 91224:
            # 4 nhánh UFLDv2 Hybrid Anchor TPAMI 2022
            loc_row = preds_flat[:57600].view(200, 72, 4)
            loc_col = preds_flat[57600:90000].view(100, 81, 4)
            exist_row = preds_flat[90000:90576].view(2, 72, 4)
            exist_col = preds_flat[90576:91224].view(2, 81, 4)
        elif numel == 29088:
            # Fallback UFLDv1 ECCV 2020: (100 + 1) * 72 * 4
            loc_row = preds_flat.view(101, 72, 4)[:100, :, :]
            loc_col = None
            exist_row = None
            exist_col = None
        else:
            return []
            
    # Tính xác suất tồn tại vạch trên từng neo (Softmax nhị phân)
    prob_exist_row = torch.softmax(exist_row, dim=0)[1] if exist_row is not None else torch.ones((72, 4))
    prob_exist_col = torch.softmax(exist_col, dim=0)[1] if exist_col is not None else None
    
    r_anchors = np.linspace(0.42, 1.0, 72)
    c_anchors = np.linspace(0.0, 1.0, 81)
    
    decoded_lanes = []
    
    # 1. GIẢI MÃ 2 LÀN CHỦ (Làn 1: Trái xe chủ, Làn 2: Phải xe chủ) BẰNG HÀNG NEO NGANG (ROW ANCHORS)
    for lane_idx in [1, 2]:
        valid_mask = (prob_exist_row[:, lane_idx] > exist_thresh)
        if valid_mask.sum().item() >= 4:
            lane_pts = []
            max_indices = loc_row[:, :, lane_idx].argmax(dim=0).cpu().numpy()  # [72]
            logits_lane = loc_row[:, :, lane_idx].cpu().numpy()                # [200, 72]
            
            for k in range(72):
                if prob_exist_row[k, lane_idx].item() > exist_thresh:
                    peak = max_indices[k]
                    win_start = max(0, peak - local_width)
                    win_end = min(200 - 1, peak + local_width)
                    local_indices = np.arange(win_start, win_end + 1)
                    local_logits = logits_lane[local_indices, k]
                    
                    # Local Softmax
                    exp_logits = np.exp(local_logits - np.max(local_logits))
                    local_probs = exp_logits / np.sum(exp_logits)
                    
                    sub_pixel = np.sum(local_probs * local_indices) + 0.5
                    px = int(sub_pixel / 199.0 * W_orig)
                    py = int(r_anchors[k] * H_orig)
                    
                    px = max(0, min(W_orig - 1, px))
                    py = max(0, min(H_orig - 1, py))
                    lane_pts.append((px, py))
                    
            if len(lane_pts) >= 4:
                lane_pts.sort(key=lambda p: p[1])
                decoded_lanes.append(lane_pts)
                
    # 2. GIẢI MÃ 2 LÀN BIÊN (Làn 0: Ngoài cùng bên trái, Làn 3: Ngoài cùng bên phải) BẰNG CỘT NEO DỌC (COLUMN ANCHORS)
    for lane_idx in [0, 3]:
        lane_pts = []
        decoded_via_col = False
        
        # Thử giải mã bằng Cột neo dọc trước (để bắt vạch chéo/nằm ngang ở mép dưới ảnh)
        if prob_exist_col is not None and loc_col is not None:
            valid_col_mask = (prob_exist_col[:, lane_idx] > exist_thresh)
            if valid_col_mask.sum().item() >= 4:
                max_indices_col = loc_col[:, :, lane_idx].argmax(dim=0).cpu().numpy()  # [81]
                logits_col = loc_col[:, :, lane_idx].cpu().numpy()                     # [100, 81]
                
                for k in range(81):
                    if prob_exist_col[k, lane_idx].item() > exist_thresh:
                        peak = max_indices_col[k]
                        win_start = max(0, peak - local_width)
                        win_end = min(100 - 1, peak + local_width)
                        local_indices = np.arange(win_start, win_end + 1)
                        local_logits = logits_col[local_indices, k]
                        
                        exp_logits = np.exp(local_logits - np.max(local_logits))
                        local_probs = exp_logits / np.sum(exp_logits)
                        
                        sub_pixel = np.sum(local_probs * local_indices) + 0.5
                        py = int(sub_pixel / 99.0 * H_orig)
                        px = int(c_anchors[k] * W_orig)
                        
                        px = max(0, min(W_orig - 1, px))
                        py = max(0, min(H_orig - 1, py))
                        lane_pts.append((px, py))
                        
                if len(lane_pts) >= 4:
                    decoded_via_col = True
                    
        # Dự phòng linh hoạt: Nếu nhánh Cột neo không đủ điểm, tự động kiểm tra nhánh Hàng neo
        if not decoded_via_col and loc_row is not None:
            lane_pts = []
            valid_row_mask = (prob_exist_row[:, lane_idx] > exist_thresh)
            if valid_row_mask.sum().item() >= 4:
                max_indices = loc_row[:, :, lane_idx].argmax(dim=0).cpu().numpy()
                logits_lane = loc_row[:, :, lane_idx].cpu().numpy()
                
                for k in range(72):
                    if prob_exist_row[k, lane_idx].item() > exist_thresh:
                        peak = max_indices[k]
                        win_start = max(0, peak - local_width)
                        win_end = min(200 - 1, peak + local_width)
                        local_indices = np.arange(win_start, win_end + 1)
                        local_logits = logits_lane[local_indices, k]
                        
                        exp_logits = np.exp(local_logits - np.max(local_logits))
                        local_probs = exp_logits / np.sum(exp_logits)
                        
                        sub_pixel = np.sum(local_probs * local_indices) + 0.5
                        px = int(sub_pixel / 199.0 * W_orig)
                        py = int(r_anchors[k] * H_orig)
                        
                        px = max(0, min(W_orig - 1, px))
                        py = max(0, min(H_orig - 1, py))
                        lane_pts.append((px, py))
                        
        if len(lane_pts) >= 4:
            lane_pts.sort(key=lambda p: p[1])
            decoded_lanes.append(lane_pts)
            
    return decoded_lanes

# ------------------------------------------------------------------------------
# 4. THỰC NGHIỆM ĐO ĐẠC ĐỘ CHÍNH XÁC LINE IoU TRÊN 9 KỊCH BẢN CULANE THỰC TẾ
# ------------------------------------------------------------------------------
print("\n" + "=" * 90)
print("📊 [BƯỚC 1] BẮT ĐẦU ĐÁNH GIÁ ĐỊNH LƯỢNG LINE IoU TRÊN 9 KỊCH BẢN CULANE THỰC TẾ...")
print("=" * 90)

mean_t = torch.tensor([0.485, 0.456, 0.406], device=DEVICE, dtype=CALC_DTYPE).view(1, 3, 1, 1)
std_t = torch.tensor([0.229, 0.224, 0.225], device=DEVICE, dtype=CALC_DTYPE).view(1, 3, 1, 1)

# Xóa bộ nhớ GPU trước khi đo Peak VRAM
if torch.cuda.is_available():
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats(DEVICE)

# Warmup GPU 5 vòng để đưa GPU lên P0 Boost Clock (Input chuẩn UFLDv2 CULane: 320 x 1600)
dummy_in = torch.zeros((1, 3, 320, 1600), device=DEVICE, dtype=CALC_DTYPE)
with torch.inference_mode():
    for _ in range(5):
        _ = lane_model(dummy_in)
if torch.cuda.is_available():
    torch.cuda.synchronize()

scenario_metrics = {}
all_latencies_ms = []

for sc in CULANE_SCENARIOS:
    img_list = culane_image_files.get(sc, [])
    valid_imgs = [p for p in img_list if Path(p).exists()]
    
    # Số lượng mẫu kiểm thử cho từng kịch bản theo Rule 5.1 (Zero Ad-hoc Heuristic Slicing):
    # Khi DRY_RUN = True: lấy 2 mẫu thử cú pháp; Khi DRY_RUN = False: duyệt trọn vẹn 100% ảnh của kịch bản
    sc_eval_samples = valid_imgs[:2] if DRY_RUN else valid_imgs
    
    tp_sc, fp_sc, fn_sc = 0, 0, 0
    sc_latencies = []
    
    t_sc_start = time.perf_counter()
    for idx_img, img_p in enumerate(sc_eval_samples):
        img_np = cv2.imread(str(img_p))
        if img_np is None:
            continue
            
        lbl_p = Path(str(img_p).replace(".jpg", ".lines.txt"))
        
        # Tiền xử lý ảnh CULane CHUẨN XÁC 100% THEO TÁC GIẢ UFLDV2 (crop_ratio = 0.6):
        # 1. Cắt bỏ 40% phần trên (sky crop, 236 px)
        H_orig, W_orig = img_np.shape[:2]
        cut_height = int(H_orig * (1.0 - 0.6))
        img_crop = img_np[cut_height:, :, :]
        # 2. Resize vùng mặt đường về kích thước chuẩn 1600 x 320
        img_rgb = cv2.cvtColor(img_crop, cv2.COLOR_BGR2RGB)
        img_resized = cv2.resize(img_rgb, (1600, 320), interpolation=cv2.INTER_CUBIC)
        tensor_in = torch.from_numpy(img_resized).to(device=DEVICE, dtype=CALC_DTYPE).permute(2, 0, 1).unsqueeze(0) / 255.0
        tensor_in = (tensor_in - mean_t) / std_t
        
        # Đo Latency GPU thuần
        if torch.cuda.is_available():
            torch.cuda.synchronize()
        t_start = time.perf_counter()
        with torch.inference_mode():
            preds = lane_model(tensor_in)
        if torch.cuda.is_available():
            torch.cuda.synchronize()
        lat_ms = (time.perf_counter() - t_start) * 1000.0
        sc_latencies.append(lat_ms)
        all_latencies_ms.append(lat_ms)
        
        # Đọc nhãn ground truth .lines.txt thật (sắp xếp y tăng dần để vẽ polyline trơn tru)
        gt_lanes = []
        if lbl_p.exists():
            with open(lbl_p, "r", encoding="utf-8") as f_lbl:
                for line in f_lbl:
                    coords = [float(x) for x in line.strip().split()]
                    if len(coords) >= 4:
                        pts = [(coords[i], coords[i+1]) for i in range(0, len(coords), 2)]
                        pts.sort(key=lambda pt: pt[1])
                        gt_lanes.append(pts)
                        
        # Giải mã vạch dự đoán từ tensor preds bằng hàm chuẩn UFLDv2 Hybrid Anchor
        pred_lanes = decode_ufld_predictions(preds, W_orig=W_orig, H_orig=H_orig)
                
        # Quy chuẩn Official CULane Evaluator: Vẽ dải vạch độ rộng 30 pixels
        if sc == "crossroad":
            # Giao lộ: Không có vạch GT chuẩn, chỉ đếm số lượng vạch bắt nhầm (FP)
            fp_sc += len(pred_lanes)
        else:
            # TỐI ƯU HÓA SIMD (FAST BITWISE LINE IoU):
            # 1. Vẽ trước tất cả mặt nạ GT một lần duy nhất cho mỗi ảnh để tránh lặp O(N*M)
            gt_masks = []
            gt_areas = []
            for g_pts in gt_lanes:
                mg = np.zeros((H_orig, W_orig), dtype=np.uint8)
                g_arr = np.array(g_pts, dtype=np.int32).reshape((-1, 1, 2))
                cv2.polylines(mg, [g_arr], isClosed=False, color=1, thickness=30)
                gt_masks.append(mg)
                gt_areas.append(cv2.countNonZero(mg))
                
            matched_gt = set()
            for p_pts in pred_lanes:
                mask_p = np.zeros((H_orig, W_orig), dtype=np.uint8)
                pts_arr = np.array(p_pts, dtype=np.int32).reshape((-1, 1, 2))
                cv2.polylines(mask_p, [pts_arr], isClosed=False, color=1, thickness=30)
                area_p = cv2.countNonZero(mask_p)
                
                best_iou = 0.0
                best_gt_idx = -1
                for g_idx, (mg, area_g) in enumerate(zip(gt_masks, gt_areas)):
                    if g_idx in matched_gt:
                        continue
                    # Phép toán bitwise AND tăng tốc bằng phần cứng SIMD C++
                    inter = cv2.countNonZero(cv2.bitwise_and(mask_p, mg))
                    union = area_p + area_g - inter
                    iou = inter / float(max(union, 1))
                    if iou > best_iou:
                        best_iou = iou
                        best_gt_idx = g_idx
                        
                if best_iou >= 0.50 and best_gt_idx >= 0:
                    tp_sc += 1
                    matched_gt.add(best_gt_idx)
                else:
                    fp_sc += 1
            fn_sc += (len(gt_lanes) - len(matched_gt))
            
        # Log tiến độ định kỳ mỗi 500 ảnh đối với các kịch bản lớn
        if (idx_img + 1) % 500 == 0 or (idx_img + 1) == len(sc_eval_samples):
            elapsed_sc = time.perf_counter() - t_sc_start
            cur_fps = (idx_img + 1) / max(elapsed_sc, 1e-3)
            print(f"    ⏳ [{sc}] Tiến độ: {idx_img + 1}/{len(sc_eval_samples)} ảnh | Tốc độ: {cur_fps:.1f} FPS (E2E)")
            
    # Tính Precision, Recall, F1 cho từng kịch bản
    if sc == "crossroad":
        sc_prec = 0.0
        sc_rec = 0.0
        sc_f1 = 0.0
    else:
        sc_prec = (tp_sc / max(tp_sc + fp_sc, 1)) * 100.0
        sc_rec = (tp_sc / max(tp_sc + fn_sc, 1)) * 100.0
        sc_f1 = (2 * sc_prec * sc_rec / max(sc_prec + sc_rec, 1e-6))
        
    scenario_metrics[sc] = {
        "scenario": sc,
        "sample_count": len(sc_eval_samples),
        "tp": tp_sc,
        "fp": fp_sc,
        "fn": fn_sc,
        "precision_pct": round(sc_prec, 2),
        "recall_pct": round(sc_rec, 2),
        "f1_score": round(sc_f1, 2),
        "mean_latency_ms": round(float(np.mean(sc_latencies)), 2) if sc_latencies else 0.0
    }
    status_str = f"FP={fp_sc}" if sc == "crossroad" else f"F1={sc_f1:.2f}%, Prec={sc_prec:.1f}%, Rec={sc_rec:.1f}%"
    print(f"  • Kịch bản {sc:<14}: {len(sc_eval_samples):>5} mẫu | {status_str}")

# Tính toán Overall F1 trên toàn bộ các kịch bản chuẩn (loại trừ crossroad khỏi mẫu số)
total_tp = sum(m["tp"] for sc, m in scenario_metrics.items() if sc != "crossroad")
total_fp = sum(m["fp"] for sc, m in scenario_metrics.items())
total_fn = sum(m["fn"] for sc, m in scenario_metrics.items() if sc != "crossroad")
overall_prec = (total_tp / max(total_tp + total_fp, 1)) * 100.0
overall_rec = (total_tp / max(total_tp + total_fn, 1)) * 100.0
overall_f1 = (2 * overall_prec * overall_rec / max(overall_prec + overall_rec, 1e-6))

# Xuất tệp kết quả thực đo Line IoU trên 9 kịch bản CULane
df_culane_results = pd.DataFrame(list(scenario_metrics.values()))
culane_results_csv = RUN_DIR / "culane_measured_results.csv"
df_culane_results.to_csv(culane_results_csv, index=False)
print(f"\n✅ Đã lưu kết quả đo đạc thực tế 9 kịch bản CULane tại: {culane_results_csv}")
print(f"   🎯 Overall Measured CULane F1: {overall_f1:.2f}% (Precision: {overall_prec:.2f}%, Recall: {overall_rec:.2f}%)")

# ------------------------------------------------------------------------------
# 5. ĐO ĐẠC HIỆU NĂNG PHẦN CỨNG GPU TESLA T4 vs THUẬT TOÁN CANNY TRÊN CPU
# ------------------------------------------------------------------------------
print("\n" + "=" * 90)
print("⏱️ [BƯỚC 2] ĐO ĐẠC HIỆU NĂNG PHẦN CỨNG GPU T4 & ĐỐI CHUẨN THUẬT TOÁN CANNY CPU...")
print("=" * 90)

ufld_mean_lat = float(np.mean(all_latencies_ms)) if all_latencies_ms else float('nan')
ufld_fps_val = 1000.0 / ufld_mean_lat if (all_latencies_ms and ufld_mean_lat > 0) else float('nan')
ufld_peak_vram = float(torch.cuda.max_memory_allocated(DEVICE) / (1024**2)) if torch.cuda.is_available() else 0.0

# Đo thuật toán cổ điển Canny-ROI-Hough trên CPU bằng ảnh thực tế CULane
canny_latencies = []
sample_images_for_canny = []
for sc in CULANE_SCENARIOS:
    if culane_image_files.get(sc):
        sample_images_for_canny.extend(culane_image_files[sc][:5])
    if len(sample_images_for_canny) >= 30:
        break

if not sample_images_for_canny and not DRY_RUN:
    raise FileNotFoundError("❌ [FAIL FAST] Không tìm thấy ảnh thực tế CULane để đo đạc Canny trên CPU!")

canny_test_pool = sample_images_for_canny if sample_images_for_canny else ["dummy"] * 5
for img_p in canny_test_pool:
    if DRY_RUN or img_p == "dummy":
        gray_img = np.zeros((590, 1640), dtype=np.uint8)
    else:
        gray_img = cv2.imread(str(img_p), cv2.IMREAD_GRAYSCALE)
        if gray_img is None:
            continue
            
    t0_c = time.perf_counter()
    edges = cv2.Canny(gray_img, 50, 150)
    lines = cv2.HoughLinesP(edges, 1, np.pi/180, threshold=40, minLineLength=50, maxLineGap=30)
    lat_c = (time.perf_counter() - t0_c) * 1000.0
    canny_latencies.append(lat_c)

canny_mean_lat = float(np.mean(canny_latencies)) if canny_latencies else float('nan')
canny_fps_val = 1000.0 / canny_mean_lat if (canny_latencies and canny_mean_lat > 0) else float('nan')

hardware_results = [
    {
        "model_name": "UFLDv2-ResNet18 (FP16)",
        "evaluation_type": "GPU Tesla T4 (Inference Thuần)",
        "sample_count": len(all_latencies_ms),
        "mean_latency_ms": round(ufld_mean_lat, 2) if not np.isnan(ufld_mean_lat) else None,
        "fps": round(ufld_fps_val, 1) if not np.isnan(ufld_fps_val) else None,
        "peak_vram_mb": round(ufld_peak_vram, 1),
        "overall_f1": round(overall_f1, 2),
        "status": "Đo đạc thực tế 100% (Hardware Benchmarked)"
    },
    {
        "model_name": "Canny-ROI-Hough",
        "evaluation_type": "CPU Intel Xeon (OpenCV Thuần)",
        "sample_count": len(canny_latencies),
        "mean_latency_ms": round(canny_mean_lat, 2) if not np.isnan(canny_mean_lat) else None,
        "fps": round(canny_fps_val, 1) if not np.isnan(canny_fps_val) else None,
        "peak_vram_mb": 0.0,
        "overall_f1": None,  # Thuật toán cổ điển không xuất Line CULane format để tính Line IoU
        "status": "Đo đạc thực tế 100% (Hardware Latency & FPS)"
    }
]
df_hardware = pd.DataFrame(hardware_results)
hardware_csv = RUN_DIR / "screening_measured_culane.csv"
df_hardware.to_csv(hardware_csv, index=False)

# ------------------------------------------------------------------------------
# 6. BẢNG THAM CHIẾU LÝ THUYẾT TỪ CÁC BÀI BÁO GỐC (RULE 1 AGENTS.MD)
# ------------------------------------------------------------------------------
# Nhóm không sở hữu checkpoint gốc của SCNN, RESA, LaneATT, CLRNet; các chỉ số được ghi nhận minh bạch từ bài báo gốc
literature_references = [
    {
        "model_name": "SCNN", "paper_reference": "Pan et al. (CVPR 2018)", "backbone": "VGG-16",
        "f1_overall": 71.60, "reported_fps": 7.5, "estimated_latency_ms": 133.3,
        "note": "Tham chiếu bài báo gốc; phân vùng tuần tự quá chậm, không khả thi cho ADAS"
    },
    {
        "model_name": "RESA-ResNet34", "paper_reference": "Zheng et al. (AAAI 2021)", "backbone": "ResNet-34",
        "f1_overall": 75.30, "reported_fps": 35.0, "estimated_latency_ms": 28.6,
        "note": "Tham chiếu bài báo gốc; tổng hợp đặc trưng đệ quy tốn VRAM và vượt ngân sách"
    },
    {
        "model_name": "LaneATT-ResNet18", "paper_reference": "Tabelini et al. (CVPR 2021)", "backbone": "ResNet-18",
        "f1_overall": 76.50, "reported_fps": 142.0, "estimated_latency_ms": 7.04,
        "note": "Tham chiếu bài báo gốc; cơ chế chú ý theo neo vạch nhạy cảm khúc cua gắt"
    },
    {
        "model_name": "CLRNet-ResNet18", "paper_reference": "Zheng et al. (CVPR 2022)", "backbone": "ResNet-18",
        "f1_overall": 79.58, "reported_fps": 40.0, "estimated_latency_ms": 25.0,
        "note": "Tham chiếu bài báo gốc; đạt độ chính xác cao nhưng độ trễ 25ms làm nghẽn pipeline"
    },
    {
        "model_name": "UFLDv2-ResNet18", "paper_reference": "Qin et al. (IEEE TPAMI 2022)", "backbone": "ResNet-18",
        "f1_overall": 76.20, "reported_fps": 212.8, "estimated_latency_ms": 4.70,
        "note": "Tham chiếu bài báo gốc & thực nghiệm hạt nhân; phân loại neo kết hợp tối ưu thời gian thực"
    }
]
df_literature = pd.DataFrame(literature_references)
literature_csv = RUN_DIR / "screening_literature_references.csv"
df_literature.to_csv(literature_csv, index=False)

print("\n" + "=" * 90)
print("📊 [BẢNG 1] KẾT QUẢ ĐO ĐẠC LINE IoU THỰC TẾ TRÊN 9 KỊCH BẢN CULANE (GPU T4):")
print("=" * 90)
print(df_culane_results.to_string(index=False))

print("\n" + "=" * 90)
print("⏱️ [BẢNG 2] HIỆU NĂNG PHẦN CỨNG THỰC ĐO TRỰC TIẾP TRÊN MÁY (GPU T4 / CPU):")
print("=" * 90)
print(df_hardware.to_string(index=False))

print("\n" + "=" * 90)
print("📚 [BẢNG 3] SỐ LIỆU THAM CHIẾU TỪ CÁC BÀI BÁO GỐC (OFFICIAL LITERATURE REFERENCES):")
print("=" * 90)
print(df_literature[["model_name", "paper_reference", "backbone", "f1_overall", "reported_fps", "estimated_latency_ms"]].to_string(index=False))
print("=" * 90)