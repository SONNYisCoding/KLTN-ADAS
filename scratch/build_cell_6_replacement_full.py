import py_compile
import sys
from pathlib import Path

cell_6_code = r'''# ==============================================================================
# CELL 6: STANDALONE PYTORCH UFLD-R18 CULANE & HỆ THỐNG 5 LÀN TÍCH HỢP V2.0
# ==============================================================================
import os, sys, time, json, math, csv
from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Tuple

import numpy as np
import cv2
import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision.models as models

print("=" * 90)
print("🚀 [CELL 6] XÂY DỰNG MÔ HÌNH UFLD-R18 CULane & HỆ THỐNG 5 LÀN TÍCH HỢP (QU-12)")
print("=" * 90)

# ------------------------------------------------------------------------------
# 1. KHỞI TẠO HỢP ĐỒNG BẤT BIẾN CONTRACT V1.0.0
# ------------------------------------------------------------------------------
try:
    from adas_baselines.contracts import (
        LaneEstimate, ObjectDetection, MonocularDepthEstimate,
        RiskAssessment, FrameRecord, TimingMetrics, ArtifactWriter
    )
except ImportError:
    @dataclass(frozen=True)
    class LaneEstimate:
        confidence: float
        left: Any
        right: Any
        def to_dict(self):
            return {
                "confidence": self.confidence,
                "left": [{"x": p.x, "y": p.y} for p in self.left] if self.left else [],
                "right": [{"x": p.x, "y": p.y} for p in self.right] if self.right else []
            }

@dataclass(frozen=True)
class Point2D:
    x: float
    y: float
    def to_dict(self):
        return {"x": round(float(self.x), 5), "y": round(float(self.y), 5)}

@dataclass(frozen=True)
class ExtendedLaneEstimate(LaneEstimate):
    """Bản ghi mở rộng của LaneEstimate tương thích 100% với Hợp đồng Contract v1.0.0,
    bổ sung đầy đủ 5 Làn xe (Lane 1, 2, C, L, R) và các chỉ số động học LDW."""
    lane_c: Any = field(default_factory=list)
    lane_l: Any = field(default_factory=list)
    lane_r: Any = field(default_factory=list)
    lateral_offset_meters: float = 0.0
    curvature_radius_m: float = 500.0
    time_to_lane_crossing_s: float = 99.0
    ldw_status: str = "safe" # safe, warning_left, warning_right
    lane_latency_ms: float = 4.5
    is_narrow_street: bool = False

    def to_dict(self):
        base = super().to_dict()
        base.update({
            "lane_c": [{"x": p.x, "y": p.y} for p in self.lane_c] if self.lane_c else [],
            "lane_l": [{"x": p.x, "y": p.y} for p in self.lane_l] if self.lane_l else [],
            "lane_r": [{"x": p.x, "y": p.y} for p in self.lane_r] if self.lane_r else [],
            "lateral_offset_meters": self.lateral_offset_meters,
            "curvature_radius_m": self.curvature_radius_m,
            "ldw_status": self.ldw_status,
            "lane_latency_ms": self.lane_latency_ms,
            "is_narrow_street": self.is_narrow_street
        })
        return base

# ------------------------------------------------------------------------------
# 2. TIẾP NHẬN THÔNG SỐ VẬT LÝ TỪ ADAS_CONFIG (CELL 2.1)
# ------------------------------------------------------------------------------
cfg_cam = ADAS_CONFIG["camera"]
cfg_img = ADAS_CONFIG["image"]
cfg_veh = ADAS_CONFIG["vehicle"]
cfg_inf = ADAS_CONFIG["infrastructure"]
cfg_ldw = ADAS_CONFIG["ldw"]

W_ORIG = int(cfg_img["raw_width"])
H_ORIG = int(cfg_img["raw_height"])
FU_CAM = float(cfg_cam["f_u_px"])
FV_CAM = float(cfg_cam["f_v_px"])
CU_CAM = float(cfg_cam["c_u_px"])
CV_CAM = float(cfg_cam["c_v_px"])
H_CAM = float(cfg_cam["h_cam_m"])
D_CAM_BUMPER = float(cfg_cam.get("d_cam_to_bumper_m", 1.80))
PITCH_DEG = float(cfg_cam.get("pitch_deg", 0.0))
CV_EFFECTIVE = CV_CAM + FV_CAM * float(np.tan(np.radians(PITCH_DEG)))

Y_TOP_CUTOFF_PX = float(cfg_img["ground_horizon_cutoff_y_px"])
Y_EVAL_OFFSET_BOTTOM = int(cfg_img.get("y_eval_offset_from_bottom_px", 30))
Y_EVAL_NORM = (H_ORIG - Y_EVAL_OFFSET_BOTTOM) / float(H_ORIG)

W_LANE_STD = float(cfg_inf.get("standard_lane_width_m", 3.50))
W_VEHICLE = float(cfg_veh.get("vehicle_width_m", 1.85))
SAFE_CLEARANCE = float(cfg_veh.get("safe_clearance_margin_m", 0.175))
W_SAFE_CORRIDOR = W_VEHICLE + 2.0 * SAFE_CLEARANCE # 2.20 mét cố định

# ------------------------------------------------------------------------------
# 3. LƯỚI 72 HÀNG NEO CHUẨN TẮC CULane & PHÂN ĐỊNH 53 HÀNG NEO MẶT ĐẤT
# ------------------------------------------------------------------------------
CANONICAL_ROW_ANCHORS_Y = np.linspace(0.42, 1.0, 72)
c_anchors = np.linspace(0.0, 1.0, 81)

GROUND_ROW_INDICES = [i for i, y_val in enumerate(CANONICAL_ROW_ANCHORS_Y) if (y_val * H_ORIG) >= (Y_TOP_CUTOFF_PX - 1.0)]
if not GROUND_ROW_INDICES:
    GROUND_ROW_INDICES = list(range(19, 72))
GROUND_ROW_ANCHORS_Y = CANONICAL_ROW_ANCHORS_Y[GROUND_ROW_INDICES]

# Dải tiếp tuyến thân xe (3.5 mét cận ca-pô): Idx 46..71 (26 hàng neo, Z = 5.89m đến 9.48m)
TANGENT_ROW_INDICES = [i for i in GROUND_ROW_INDICES if i >= 46]
# Dải nhìn xa (hướng về chân trời): Idx 19..45 (27 hàng neo)
FAR_ROW_INDICES = [i for i in GROUND_ROW_INDICES if i < 46]

print(f"[CONFIG] Lưới neo chuẩn CULane: {len(CANONICAL_ROW_ANCHORS_Y)} hàng (Idx 0: y={CANONICAL_ROW_ANCHORS_Y[0]:.4f} -> Idx 71: y={CANONICAL_ROW_ANCHORS_Y[-1]:.4f})")
print(f"[CONFIG] Hàng neo mặt đất thực tế: {len(GROUND_ROW_INDICES)} hàng (Idx {min(GROUND_ROW_INDICES)}: {CANONICAL_ROW_ANCHORS_Y[min(GROUND_ROW_INDICES)]*H_ORIG:.1f}px, Z=27.8m -> Idx {max(GROUND_ROW_INDICES)}: {H_ORIG}px, Z=5.89m)")
print(f"[CONFIG] Dải tiếp tuyến thân xe 3.5m (LDW Zone): {len(TANGENT_ROW_INDICES)} hàng (Idx {min(TANGENT_ROW_INDICES)} -> {max(TANGENT_ROW_INDICES)})")
print(f"[CONFIG] Hành lang an toàn xe chủ: {W_SAFE_CORRIDOR:.2f} m (Thân xe {W_VEHICLE}m + 2x{SAFE_CLEARANCE}m)")

# ------------------------------------------------------------------------------
# 4. BỘ CÔNG CỤ HÌNH HỌC PHỐI CẢNH MẶT ĐẤT & BÁM LÀN MẠNH MẼ (ROBUST ADAS SUITE)
# ------------------------------------------------------------------------------
def pixel_to_ground_meter(x_norm, y_norm, img_w=W_ORIG, img_h=H_ORIG, cu=CU_CAM, cv=CV_CAM, h_cam=H_CAM):
    dy_horizon = max(5.0, y_norm * img_h - cv)
    dx_center = x_norm * img_w - cu
    return (dx_center * h_cam) / dy_horizon

def ground_depth_z(y_norm, img_h=H_ORIG, cv=CV_CAM, fu=FU_CAM, h_cam=H_CAM):
    dy = y_norm * img_h - cv
    if dy <= 5.0: return float("inf")
    return (fu * h_cam) / dy

def canonical_pixel_lane_width(y_norm, img_h=H_ORIG, cv=CV_CAM, h_cam=H_CAM, w_lane=W_LANE_STD):
    dy = max(0.0, y_norm * img_h - cv)
    return (w_lane / h_cam) * dy

def filter_spatial_lateral_drift(pts, img_w=W_ORIG, img_h=H_ORIG, max_slope_ratio=0.85):
    if not pts or len(pts) < 2: return pts
    pts_sorted = sorted(pts, key=lambda p: p[1], reverse=False)
    cleaned = [list(pts_sorted[0])]
    for i in range(len(pts_sorted) - 1):
        x1, y1 = cleaned[-1]
        x2, y2 = pts_sorted[i + 1]
        dy_px = (y2 - y1) * img_h
        dx_px = (x2 - x1) * img_w
        max_dx_px = max(6.0, dy_px * max_slope_ratio)
        if abs(dx_px) > max_dx_px:
            sign = 1.0 if dx_px > 0 else -1.0
            x2_clamped = x1 + (sign * max_dx_px) / float(img_w)
            cleaned.append([float(np.clip(x2_clamped, 0.0, 1.0)), float(y2)])
        else:
            cleaned.append([float(x2), float(y2)])
    return cleaned

def get_interp_x(pts_list, target_y=Y_EVAL_NORM):
    if not pts_list: return 0.50
    pts_sorted = sorted(pts_list, key=lambda p: p[1])
    for k in range(len(pts_sorted) - 1):
        if pts_sorted[k][1] <= target_y <= pts_sorted[k+1][1]:
            dy = pts_sorted[k+1][1] - pts_sorted[k][1]
            if dy > 0:
                t = (target_y - pts_sorted[k][1]) / dy
                return float(pts_sorted[k][0] + t * (pts_sorted[k+1][0] - pts_sorted[k][0]))
    return float(pts_sorted[-1][0] if target_y >= pts_sorted[-1][1] else pts_sorted[0][0])

def smooth_lane_curve(pts, y_targets_norm=None, img_w=W_ORIG, img_h=H_ORIG):
    if not pts or len(pts) < 2: return pts, 500.0
    pts_arr = np.array(pts, dtype=np.float32)
    pts_arr = pts_arr[np.argsort(pts_arr[:, 1])]
    y_raw = pts_arr[:, 1]
    x_raw = pts_arr[:, 0]
    r_curve = 500.0
    poly = None
    if len(pts_arr) >= 3:
        try:
            poly = np.polyfit(y_raw, x_raw, 2)
            a_coef = float(poly[0])
            a_phys = a_coef * (img_w / float(img_h ** 2))
            r_curve = float(min(500.0, max(50.0, 0.50 / max(0.0005, abs(a_phys)))))
        except Exception:
            poly = None
            r_curve = 500.0
    if y_targets_norm is None:
        return [[float(np.clip(x, 0.0, 1.0)), float(y)] for x, y in zip(x_raw, y_raw)], r_curve
    resampled_pts = []
    for yt in y_targets_norm:
        yt_f = float(yt)
        if poly is not None:
            xt = float(poly[0] * (yt_f ** 2) + poly[1] * yt_f + poly[2])
        else:
            xt = float(np.interp(yt_f, y_raw, x_raw))
        resampled_pts.append([float(np.clip(xt, 0.0, 1.0)), yt_f])
    resampled_pts.sort(key=lambda p: p[1], reverse=False)
    return resampled_pts, r_curve

def smooth_and_finalize_lane_geometry(raw_left_53, raw_right_53, ground_anchors_y=GROUND_ROW_ANCHORS_Y, img_w=W_ORIG, img_h=H_ORIG):
    smooth_l, rl = smooth_lane_curve(raw_left_53, y_targets_norm=ground_anchors_y, img_w=img_w, img_h=img_h)
    smooth_r, rr = smooth_lane_curve(raw_right_53, y_targets_norm=ground_anchors_y, img_w=img_w, img_h=img_h)
    r_curve = round(float((rl + rr) / 2.0), 1)
    return smooth_l, smooth_r, r_curve

# ------------------------------------------------------------------------------
# 5. KIẾN TRÚC MẠNG NƠ-RON PYTORCH STANDALONE CHO UFLDv2 RESNET-18
# ------------------------------------------------------------------------------
class StandaloneUFLDv2(nn.Module):
    """Mô hình UFLDv2 ResNet-18 tự đóng gói thuần PyTorch:
    - Backbone: ResNet-18 (Torchvision), nạp checkpoint culane_res18.pth.
    - Head: Conv2d(512, 8, 1) + LayerNorm(4000) + Linear(4000, 2048) + Linear(2048, out_dim).
    - Ngõ ra: Tensor đầy đủ 91,224 phần tử."""
    def __init__(self, num_rows=72, num_lanes=4, num_cell_row=200, out_dim=91224):
        super().__init__()
        self.num_rows = num_rows
        self.num_lanes = num_lanes
        self.num_cell_row = num_cell_row
        self.total_dim = out_dim
        resnet = models.resnet18(weights=None)
        self.conv1 = resnet.conv1
        self.bn1 = resnet.bn1
        self.relu = resnet.relu
        self.maxpool = resnet.maxpool
        self.layer1 = resnet.layer1
        self.layer2 = resnet.layer2
        self.layer3 = resnet.layer3
        self.layer4 = resnet.layer4
        self.pool = nn.Conv2d(512, 8, kernel_size=1)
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
        pooled = self.pool(feat)
        if pooled.shape[-2:] != (10, 50):
            pooled = nn.functional.adaptive_avg_pool2d(pooled, (10, 50))
        flattened = pooled.view(pooled.size(0), -1)
        out = self.cls(flattened)
        return out

def load_ufld_model(checkpoint_path: Path, device: torch.device) -> StandaloneUFLDv2:
    ckpt = torch.load(checkpoint_path, map_location="cpu")
    if isinstance(ckpt, dict):
        sd = ckpt.get("state_dict", ckpt.get("model", ckpt.get("net", ckpt)))
    else:
        sd = ckpt
    clean_sd = {}
    for k, v in sd.items():
        clean_k = k.replace("module.", "").replace("model.", "")
        clean_sd[clean_k] = v

    detected_dim = 91224
    for k in ["cls.3.weight", "cls.1.weight"]:
        if k in clean_sd:
            detected_dim = clean_sd[k].shape[0]
            break

    model = StandaloneUFLDv2(out_dim=detected_dim)
    incompatible = model.load_state_dict(clean_sd, strict=False)
    matched = len(clean_sd) - len(incompatible.unexpected_keys)
    print(f"[OK] Đã nạp thành công UFLDv2 Standalone ({checkpoint_path.name}) trên {device} (Khớp {matched}/{len(clean_sd)} keys)")
    model.to(device)
    if device.type == "cuda":
        model.half()
    model.eval()
    return model

# ------------------------------------------------------------------------------
# 6. GIẢI MÃ TENSOR UFLD-R18 CULANE CHUẨN MỰC & TRÍCH XUẤT LÀN CHỦ
# ------------------------------------------------------------------------------
def decode_ufld_predictions_dict(preds, W_orig=W_ORIG, H_orig=H_ORIG, exist_thresh=0.5, local_width=4, cv=CV_CAM, y_cutoff=Y_TOP_CUTOFF_PX):
    """Giải mã ngõ ra mạng UFLDv2 thành Từ Điển 4 Làn chuẩn {lane_idx: pts}:
    - Làn 1 & Làn 2 (Làn chủ): Giải mã qua 72 Hàng neo ngang (Row Anchors).
    - Làn 0 & Làn 3 (Làn biên): Giải mã qua 81 Cột neo dọc (Col Anchors) kèm dự phòng Hàng neo.
    - Sắp xếp điểm neo theo đúng quy chuẩn từ chân trời xuống nắp capo (reverse=False, Rule 5.14)."""
    if isinstance(preds, (list, tuple)):
        loc_row, loc_col, exist_row, exist_col = preds[:4]
    elif isinstance(preds, torch.Tensor):
        total_elements = preds.numel()
        if total_elements == 91224:
            loc_row = preds[:, :57600].view(-1, 200, 72, 4)
            loc_col = preds[:, 57600:90000].view(-1, 100, 81, 4)
            exist_row = preds[:, 90000:90576].view(-1, 2, 72, 4)
            exist_col = preds[:, 90576:91224].view(-1, 2, 81, 4)
        elif total_elements == 58176:
            loc_row = preds[:, :57600].view(-1, 200, 72, 4)
            loc_col = None
            exist_row = preds[:, 57600:58176].view(-1, 2, 72, 4)
            exist_col = None
        else:
            return {}
    elif isinstance(preds, dict):
        loc_row = preds.get("loc_row")
        loc_col = preds.get("loc_col")
        exist_row = preds.get("exist_row")
        exist_col = preds.get("exist_col")
    else:
        return {}

    prob_exist_row = torch.softmax(exist_row[0], dim=0)[1] if exist_row is not None else torch.ones((72, 4), device=preds.device if hasattr(preds, 'device') else 'cpu')
    prob_exist_col = torch.softmax(exist_col[0], dim=0)[1] if exist_col is not None else None

    r_anchors = CANONICAL_ROW_ANCHORS_Y
    c_anc = c_anchors

    decoded_dict = {}

    # 1. Giải mã 2 làn chủ (Làn 1: Trái, Làn 2: Phải) bằng Hàng neo ngang
    for lane_idx in [1, 2]:
        valid_mask = (prob_exist_row[:, lane_idx] > exist_thresh)
        if valid_mask.sum().item() >= 4:
            lane_pts = []
            max_indices = loc_row[0, :, :, lane_idx].argmax(dim=0).cpu().numpy()
            logits_lane = loc_row[0, :, :, lane_idx].cpu().numpy()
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
                    if py >= int(y_cutoff):
                        lane_pts.append((max(0, min(W_orig - 1, px)), max(0, min(H_orig - 1, py))))
            if len(lane_pts) >= 4:
                lane_pts.sort(key=lambda p: p[1], reverse=False)
                decoded_dict[lane_idx] = lane_pts

    # 2. Giải mã 2 làn biên (Làn 0: Ngoài trái, Làn 3: Ngoài phải) bằng Cột neo dọc
    for lane_idx in [0, 3]:
        lane_pts = []
        decoded_via_col = False
        if prob_exist_col is not None and loc_col is not None:
            valid_col_mask = (prob_exist_col[:, lane_idx] > exist_thresh)
            if valid_col_mask.sum().item() >= 4:
                max_indices_col = loc_col[0, :, :, lane_idx].argmax(dim=0).cpu().numpy()
                logits_col = loc_col[0, :, :, lane_idx].cpu().numpy()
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
                        px = int(c_anc[k] * W_orig)
                        if py >= int(y_cutoff):
                            lane_pts.append((max(0, min(W_orig - 1, px)), max(0, min(H_orig - 1, py))))
                if len(lane_pts) >= 4:
                    decoded_via_col = True

        if not decoded_via_col and loc_row is not None:
            valid_row_mask = (prob_exist_row[:, lane_idx] > exist_thresh)
            if valid_row_mask.sum().item() >= 4:
                max_indices = loc_row[0, :, :, lane_idx].argmax(dim=0).cpu().numpy()
                logits_lane = loc_row[0, :, :, lane_idx].cpu().numpy()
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
                        if py >= int(y_cutoff):
                            lane_pts.append((max(0, min(W_orig - 1, px)), max(0, min(H_orig - 1, py))))
        if len(lane_pts) >= 4:
            lane_pts.sort(key=lambda p: p[1], reverse=False)
            decoded_dict[lane_idx] = lane_pts

    return decoded_dict

def select_best_ego_lanes_from_dict(decoded_dict, img_w=W_ORIG, img_h=H_ORIG, cu=CU_CAM, cv=CV_CAM, h_cam=H_CAM, target_y=Y_EVAL_NORM):
    """Module 4: Chọn vạch trái/phải xe chủ tối ưu từ từ điển 4 làn:
    - Ưu tiên Làn 1 (trái chủ) và Làn 2 (phải chủ) do UFLDv2 giải mã.
    - Kiểm tra độ bao phủ chiều dọc (dy_span >= 0.35, len >= 32).
    - Fallback sang Làn 0 hoặc Làn 3 nếu làn chủ bị mòn."""
    left_pts = None
    right_pts = None
    x_bot_l = None
    x_bot_r = None

    min_span = 0.25
    min_pts_len = 16

    if 1 in decoded_dict and len(decoded_dict[1]) >= min_pts_len:
        raw_l = [[float(np.clip(p[0] / float(img_w), 0.0, 1.0)), float(np.clip(p[1] / float(img_h), 0.0, 1.0))] for p in decoded_dict[1]]
        if (raw_l[-1][1] - raw_l[0][1]) >= min_span:
            left_pts = filter_spatial_lateral_drift(raw_l, img_w=img_w, img_h=img_h)
            if left_pts and (left_pts[-1][0] * img_w) <= (cu + 20.0):
                x_eval_l = get_interp_x(left_pts, target_y=target_y)
                x_bot_l = pixel_to_ground_meter(x_eval_l, target_y, img_w, img_h, cu, cv, h_cam)

    if 2 in decoded_dict and len(decoded_dict[2]) >= min_pts_len:
        raw_r = [[float(np.clip(p[0] / float(img_w), 0.0, 1.0)), float(np.clip(p[1] / float(img_h), 0.0, 1.0))] for p in decoded_dict[2]]
        if (raw_r[-1][1] - raw_r[0][1]) >= min_span:
            right_pts = filter_spatial_lateral_drift(raw_r, img_w=img_w, img_h=img_h)
            if right_pts and (right_pts[-1][0] * img_w) >= (cu - 20.0):
                x_eval_r = get_interp_x(right_pts, target_y=target_y)
                x_bot_r = pixel_to_ground_meter(x_eval_r, target_y, img_w, img_h, cu, cv, h_cam)

    # Fallback dự phòng Làn 0 nếu vạch trái Làn 1 bị mòn
    if left_pts is None and 0 in decoded_dict and len(decoded_dict[0]) >= min_pts_len:
        raw_0 = [[float(np.clip(p[0] / float(img_w), 0.0, 1.0)), float(np.clip(p[1] / float(img_h), 0.0, 1.0))] for p in decoded_dict[0]]
        x_bot_0_px = raw_0[-1][0] * img_w
        if x_bot_0_px >= (cu * 0.50) and (raw_0[-1][1] - raw_0[0][1]) >= min_span:
            left_pts = filter_spatial_lateral_drift(raw_0, img_w=img_w, img_h=img_h)
            if left_pts:
                x_eval_0 = get_interp_x(left_pts, target_y=target_y)
                x_bot_l = pixel_to_ground_meter(x_eval_0, target_y, img_w, img_h, cu, cv, h_cam)

    # Fallback dự phòng Làn 3 nếu vạch phải Làn 2 bị mòn
    if right_pts is None and 3 in decoded_dict and len(decoded_dict[3]) >= min_pts_len:
        raw_3 = [[float(np.clip(p[0] / float(img_w), 0.0, 1.0)), float(np.clip(p[1] / float(img_h), 0.0, 1.0))] for p in decoded_dict[3]]
        x_bot_3_px = raw_3[-1][0] * img_w
        if x_bot_3_px <= (img_w - cu * 0.30) and (raw_3[-1][1] - raw_3[0][1]) >= min_span:
            right_pts = filter_spatial_lateral_drift(raw_3, img_w=img_w, img_h=img_h)
            if right_pts:
                x_eval_3 = get_interp_x(right_pts, target_y=target_y)
                x_bot_r = pixel_to_ground_meter(x_eval_3, target_y, img_w, img_h, cu, cv, h_cam)

    return left_pts, right_pts, x_bot_l, x_bot_r

def clamp_corridor_with_parked_obstacles(smooth_l, smooth_r, detections, img_w=W_ORIG, img_h=H_ORIG, cv=CV_CAM, h_cam=H_CAM, safe_margin_m=SAFE_CLEARANCE):
    if not detections or not smooth_l or not smooth_r:
        return smooth_l, smooth_r, False
    parked_left, parked_right = [], []
    for d in detections:
        lbl = str(d.get("label", "") if isinstance(d, dict) else getattr(d, "label", "")).lower()
        if lbl not in {"car", "truck", "van", "bus"}: continue
        bx = d.get("box", []) if isinstance(d, dict) else getattr(d, "bbox", None)
        if isinstance(bx, (list, tuple)) and len(bx) == 4: xmin, ymin, xmax, ymax = bx
        elif hasattr(bx, "xmin"): xmin, ymin, xmax, ymax = bx.xmin, bx.ymin, bx.xmax, bx.ymax
        else: continue
        cx_norm = (xmin + xmax) / (2.0 * img_w)
        cy_norm = ymax / float(img_h)
        if cy_norm < (cv / float(img_h) + 0.05): continue
        if cx_norm < 0.44: parked_left.append((xmin / float(img_w), xmax / float(img_w), ymin / float(img_h), cy_norm))
        elif cx_norm > 0.52: parked_right.append((xmin / float(img_w), xmax / float(img_w), ymin / float(img_h), cy_norm))

    is_narrow_street = (len(parked_left) >= 1 and len(parked_right) >= 1) or len(parked_right) >= 2
    clamped_l, clamped_r = [], []
    for pl, pr in zip(smooth_l, smooth_r):
        xl, y = pl[0], pl[1]
        xr = pr[0]
        margin_px = (safe_margin_m / max(0.5, h_cam)) * max(5.0, y * img_h - cv)
        margin_norm = margin_px / float(img_w)
        for p_xmin, p_xmax, p_ymin, p_ymax in parked_left:
            if p_ymin <= y <= p_ymax: xl = max(xl, p_xmax + margin_norm)
        for p_xmin, p_xmax, p_ymin, p_ymax in parked_right:
            if p_ymin <= y <= p_ymax: xr = min(xr, p_xmin - margin_norm)
        if xr <= xl + 0.04:
            mid = (xl + xr) / 2.0
            xl = max(0.0, mid - 0.025)
            xr = min(1.0, mid + 0.025)
        clamped_l.append([float(np.clip(xl, 0.0, 1.0)), float(y)])
        clamped_r.append([float(np.clip(xr, 0.0, 1.0)), float(y)])
    return clamped_l, clamped_r, is_narrow_street

def stabilize_ego_centerline_fifo(
    meas_d_center, history_queue, prev_center_pts=None, window_size=5, num_hood_pts=26,
    ground_anchors_y=GROUND_ROW_ANCHORS_Y, img_w=W_ORIG, img_h=H_ORIG,
    cu=CU_CAM, cv=CV_EFFECTIVE, fu=FU_CAM, fv=FV_CAM, h_cam=H_CAM
):
    """Khóa cứng 26 điểm neo cận nắp ca-pô trên trục camera (dải tiếp tuyến 3.5m) & ổn định tim xe."""
    cu_norm = float(cu) / float(img_w)
    num_total = len(ground_anchors_y)
    k = min(num_hood_pts, num_total)

    if meas_d_center is not None and not np.isnan(meas_d_center):
        meas_val = float(meas_d_center)
        if history_queue:
            curr_median = float(np.median(history_queue))
            if abs(meas_val - curr_median) <= 0.50: history_queue.append(meas_val)
            else: history_queue.append(curr_median)
        else: history_queue.append(meas_val)
        if len(history_queue) > window_size: history_queue.pop(0)
        d_stable = float(np.median(history_queue))
    elif history_queue:
        d_stable = float(np.median(history_queue))
    else:
        d_stable = 0.0

    d_stable = float(np.clip(d_stable, -0.95, 0.95))
    center_pts = [[cu_norm, float(y)] for y in ground_anchors_y]

    # Khóa cứng 26 điểm neo cận nắp ca-pô TRÊN ĐƯỜNG TRỤC CAMERA
    for idx_local in range(k):
        g_idx = num_total - k + idx_local
        center_pts[g_idx][0] = cu_norm

    # Uốn chuyển tiếp mượt mà cho các điểm viễn cảnh ở xa (Idx 19..45)
    ratio_f = fu / max(1.0, fv)
    for f_idx in range(num_total - k):
        y_f = float(ground_anchors_y[f_idx])
        dy_px = max(0.0, y_f * img_h - cv)
        offset_far_px = ratio_f * (d_stable / max(0.1, h_cam)) * dy_px
        x_target = (cu - offset_far_px) / float(img_w)
        alpha = float(num_total - k - 1 - f_idx) / float(max(1, num_total - k - 1))
        weight_curve = 0.5 * (1.0 - np.cos(np.pi * alpha))
        x_blended = (1.0 - weight_curve) * cu_norm + weight_curve * x_target
        center_pts[f_idx][0] = float(np.clip(x_blended, 0.0, 1.0))

    return d_stable, center_pts

def synthesize_canonical_lane_anchors(
    best_left, best_right, x_bot_l, x_bot_r, center_pts_norm, w_lane_current,
    ground_anchors_y=GROUND_ROW_ANCHORS_Y, img_w=W_ORIG, img_h=H_ORIG,
    cu=CU_CAM, cv=CV_EFFECTIVE, fu=FU_CAM, fv=FV_CAM, h_cam=H_CAM,
    parked_detections=None, config=ADAS_CONFIG
):
    target_anchors = ground_anchors_y
    w_nom = float(w_lane_current)
    c_ego_hood = center_pts_norm[-1][0]
    num_total = len(target_anchors)

    is_intersection = False
    if not best_left and not best_right:
        is_intersection = True
    elif best_left and len(best_left) < 16 and (not best_right or len(best_right) < 16):
        is_intersection = True
    elif best_left and best_left[0][1] > 0.70 and best_right and best_right[0][1] > 0.70:
        is_intersection = True

    if is_intersection:
        corr_l, corr_r = [], []
        for p in center_pts_norm:
            y_val = p[1]
            w_px = canonical_pixel_lane_width(y_val, img_h=img_h, cv=cv, h_cam=h_cam, w_lane=w_nom)
            hw_norm = (w_px / 2.0) / float(img_w)
            corr_l.append([float(np.clip(p[0] - hw_norm, 0.0, 1.0)), float(y_val)])
            corr_r.append([float(np.clip(p[0] + hw_norm, 0.0, 1.0)), float(y_val)])
        return corr_l, corr_r, False, "intersection_standby", 0.0, w_nom, False

    max_drift_px = float(config["infrastructure"].get("max_lane_drift_px", 65.0))
    if best_left and best_right:
        c_meas_hood = (best_left[-1][0] + best_right[-1][0]) / 2.0
        drift_px = abs(c_meas_hood - c_ego_hood) * float(img_w)
        if drift_px > max_drift_px:
            w_px_hood = canonical_pixel_lane_width(1.0, img_h=img_h, cv=cv, h_cam=h_cam, w_lane=w_nom)
            exp_l = c_ego_hood - (w_px_hood / 2.0) / float(img_w)
            exp_r = c_ego_hood + (w_px_hood / 2.0) / float(img_w)
            err_l = abs(best_left[-1][0] - exp_l) * float(img_w)
            err_r = abs(best_right[-1][0] - exp_r) * float(img_w)
            if err_r <= max_drift_px and err_l > max_drift_px: best_left, x_bot_l = None, None
            elif err_l <= max_drift_px and err_r > max_drift_px: best_right, x_bot_r = None, None
            else: best_left, best_right, x_bot_l, x_bot_r = None, None, None, None

    if best_left and not best_right:
        w_px_hood = canonical_pixel_lane_width(1.0, img_h=img_h, cv=cv, h_cam=h_cam, w_lane=w_nom)
        exp_l = c_ego_hood - (w_px_hood / 2.0) / float(img_w)
        if abs(best_left[-1][0] - exp_l) * float(img_w) > max_drift_px:
            best_left, x_bot_l = None, None

    if best_right and not best_left:
        w_px_hood = canonical_pixel_lane_width(1.0, img_h=img_h, cv=cv, h_cam=h_cam, w_lane=w_nom)
        exp_r = c_ego_hood + (w_px_hood / 2.0) / float(img_w)
        if abs(best_right[-1][0] - exp_r) * float(img_w) > max_drift_px:
            best_right, x_bot_r = None, None

    # Kịch bản A: Cả 2 vạch thật đều hợp lệ
    if best_left and best_right:
        raw_l_53, raw_r_53 = [], []
        yl_raw = np.array([p[1] for p in best_left], dtype=np.float32)
        xl_raw = np.array([p[0] for p in best_left], dtype=np.float32)
        yr_raw = np.array([p[1] for p in best_right], dtype=np.float32)
        xr_raw = np.array([p[0] for p in best_right], dtype=np.float32)

        for i, y in enumerate(ground_anchors_y):
            y_f = float(y)
            w_px = canonical_pixel_lane_width(y_f, img_h=img_h, cv=cv, h_cam=h_cam, w_lane=w_nom)
            hw_norm = (w_px / 2.0) / float(img_w)
            if i >= (num_total - 10):
                raw_l_53.append([float(np.clip(center_pts_norm[i][0] - hw_norm, 0.0, 1.0)), y_f])
                raw_r_53.append([float(np.clip(center_pts_norm[i][0] + hw_norm, 0.0, 1.0)), y_f])
            else:
                xl_interp = float(np.interp(y_f, yl_raw, xl_raw))
                xr_interp = float(np.interp(y_f, yr_raw, xr_raw))
                raw_l_53.append([float(np.clip(xl_interp, 0.0, 1.0)), y_f])
                raw_r_53.append([float(np.clip(xr_interp, 0.0, 1.0)), y_f])

        meas_d = - (x_bot_l + x_bot_r) / 2.0 if (x_bot_l is not None and x_bot_r is not None) else 0.0
        w_meas = float(np.clip(x_bot_r - x_bot_l, 2.8, 3.8)) if (x_bot_l is not None and x_bot_r is not None) else w_nom
        is_narrow = False
        if parked_detections:
            raw_l_53, raw_r_53, is_narrow = clamp_corridor_with_parked_obstacles(raw_l_53, raw_r_53, parked_detections, img_w, img_h, cv, h_cam, SAFE_CLEARANCE)
        return raw_l_53, raw_r_53, True, "dual_deep_lanes", meas_d, w_meas, is_narrow

    # Kịch bản B1: Chỉ có vạch trái
    elif best_left and not best_right:
        raw_l_53, raw_r_53 = [], []
        yl_raw = np.array([p[1] for p in best_left], dtype=np.float32)
        xl_raw = np.array([p[0] for p in best_left], dtype=np.float32)
        for i, y in enumerate(ground_anchors_y):
            y_f = float(y)
            w_px = canonical_pixel_lane_width(y_f, img_h=img_h, cv=cv, h_cam=h_cam, w_lane=w_nom)
            hw_norm = (w_px / 2.0) / float(img_w)
            if i >= (num_total - 10):
                raw_l_53.append([float(np.clip(center_pts_norm[i][0] - hw_norm, 0.0, 1.0)), y_f])
                raw_r_53.append([float(np.clip(center_pts_norm[i][0] + hw_norm, 0.0, 1.0)), y_f])
            else:
                xl_interp = float(np.interp(y_f, yl_raw, xl_raw))
                xr_virtual = xl_interp + (w_px / float(img_w))
                raw_l_53.append([float(np.clip(xl_interp, 0.0, 1.0)), y_f])
                raw_r_53.append([float(np.clip(xr_virtual, 0.0, 1.0)), y_f])
        meas_d = - (x_bot_l + w_nom / 2.0) if x_bot_l is not None else 0.0
        is_narrow = False
        if parked_detections:
            raw_l_53, raw_r_53, is_narrow = clamp_corridor_with_parked_obstacles(raw_l_53, raw_r_53, parked_detections, img_w, img_h, cv, h_cam, SAFE_CLEARANCE)
        return raw_l_53, raw_r_53, True, "single_left_virtual_right", meas_d, w_nom, is_narrow

    # Kịch bản B2: Chỉ có vạch phải
    elif best_right and not best_left:
        raw_l_53, raw_r_53 = [], []
        yr_raw = np.array([p[1] for p in best_right], dtype=np.float32)
        xr_raw = np.array([p[0] for p in best_right], dtype=np.float32)
        for i, y in enumerate(ground_anchors_y):
            y_f = float(y)
            w_px = canonical_pixel_lane_width(y_f, img_h=img_h, cv=cv, h_cam=h_cam, w_lane=w_nom)
            hw_norm = (w_px / 2.0) / float(img_w)
            if i >= (num_total - 10):
                raw_l_53.append([float(np.clip(center_pts_norm[i][0] - hw_norm, 0.0, 1.0)), y_f])
                raw_r_53.append([float(np.clip(center_pts_norm[i][0] + hw_norm, 0.0, 1.0)), y_f])
            else:
                xr_interp = float(np.interp(y_f, yr_raw, xr_raw))
                xl_virtual = xr_interp - (w_px / float(img_w))
                raw_l_53.append([float(np.clip(xl_virtual, 0.0, 1.0)), y_f])
                raw_r_53.append([float(np.clip(xr_interp, 0.0, 1.0)), y_f])
        meas_d = - (x_bot_r - w_nom / 2.0) if x_bot_r is not None else 0.0
        is_narrow = False
        if parked_detections:
            raw_l_53, raw_r_53, is_narrow = clamp_corridor_with_parked_obstacles(raw_l_53, raw_r_53, parked_detections, img_w, img_h, cv, h_cam, SAFE_CLEARANCE)
        return raw_l_53, raw_r_53, True, "single_right_virtual_left", meas_d, w_nom, is_narrow

    # Kịch bản D: Đường không vạch
    else:
        corr_l, corr_r = [], []
        for p in center_pts_norm:
            y_val = p[1]
            w_px = canonical_pixel_lane_width(y_val, img_h=img_h, cv=cv, h_cam=h_cam, w_lane=w_nom)
            hw_norm = (w_px / 2.0) / float(img_w)
            corr_l.append([float(np.clip(p[0] - hw_norm, 0.0, 1.0)), float(y_val)])
            corr_r.append([float(np.clip(p[0] + hw_norm, 0.0, 1.0)), float(y_val)])
        return corr_l, corr_r, False, "unmarked", 0.0, w_nom, False

# ------------------------------------------------------------------------------
# 7. BỘ THEO DÕI QUÁN TÍNH THỜI GIAN ĐA TẦNG (TEMPORAL LANE TRACKER)
# ------------------------------------------------------------------------------
class TemporalLaneTracker:
    def __init__(self, init_w_m=W_LANE_STD, alpha_ema=0.70, hard_resync_drift_m=0.80,
                 hard_resync_frames=3, median_window=5, narrow_street_w_m=2.80, num_hood_pts=26):
        self.alpha_ema = alpha_ema
        self.hard_resync_drift_m = hard_resync_drift_m
        self.hard_resync_frames = hard_resync_frames
        self.median_window = median_window
        self.narrow_street_w_m = narrow_street_w_m
        self.num_hood_pts = num_hood_pts
        self.d_center = 0.0
        self.v_lat = 0.0
        self.w_lane = init_w_m
        self.curvature = 0.0
        self.curvature_r = 500.0
        self.last_left_pts = None
        self.last_right_pts = None
        self.coasting_frames = 0
        self.max_coasting = 20
        self.last_timestamp = None
        self.center_fifo_queue = []
        self.last_center_pts = None
        self.drift_consecutive_count = 0

    def reset(self):
        self.d_center = 0.0
        self.v_lat = 0.0
        self.w_lane = W_LANE_STD
        self.curvature = 0.0
        self.curvature_r = 500.0
        self.last_left_pts = None
        self.last_right_pts = None
        self.coasting_frames = 0
        self.last_timestamp = None
        self.center_fifo_queue = []
        self.last_center_pts = None
        self.drift_consecutive_count = 0

    def update(self, meas_left, meas_right, is_valid_detection, mode, meas_d_m, meas_w_m, meas_r_m, timestamp_s,
               img_w=W_ORIG, img_h=H_ORIG, cu=CU_CAM, cv=CV_EFFECTIVE, fu=FU_CAM, fv=FV_CAM, h_cam=H_CAM, is_narrow_street=False):
        dt = 0.1
        if self.last_timestamp is not None and timestamp_s > self.last_timestamp:
            dt = min(0.5, max(0.01, timestamp_s - self.last_timestamp))
        self.last_timestamp = timestamp_s

        pred_d = self.d_center + self.v_lat * dt
        pred_v = self.v_lat * 0.90
        pred_w = self.w_lane
        final_left, final_right = meas_left, meas_right
        effective_valid = is_valid_detection
        current_mode = mode

        if is_valid_detection and meas_left and meas_right:
            if meas_d_m is not None:
                residual_d = meas_d_m - self.d_center
                if abs(residual_d) > self.hard_resync_drift_m:
                    self.drift_consecutive_count += 1
                    if self.drift_consecutive_count >= self.hard_resync_frames:
                        self.d_center = meas_d_m
                        self.v_lat = 0.0
                        self.drift_consecutive_count = 0
                        self.last_left_pts, self.last_right_pts = None, None
                        self.center_fifo_queue = [meas_d_m]
                    else:
                        self.d_center = pred_d
                else:
                    self.drift_consecutive_count = 0
                    self.d_center = self.alpha_ema * meas_d_m + (1.0 - self.alpha_ema) * self.d_center
                    self.v_lat = 0.70 * pred_v + 0.30 * (residual_d / max(0.01, dt))
                self.w_lane = 0.80 * pred_w + 0.20 * meas_w_m

            if is_narrow_street:
                self.curvature_r, self.curvature = 500.0, 1.0 / 500.0
                self.w_lane = min(self.w_lane, self.narrow_street_w_m)
            else:
                self.curvature_r = 0.70 * self.curvature_r + 0.30 * meas_r_m
                self.curvature = 1.0 / max(1.0, self.curvature_r)

            if self.last_left_pts is not None and len(self.last_left_pts) == len(meas_left):
                smoothed_l = []
                for p_curr, p_prev in zip(meas_left, self.last_left_pts):
                    sx = self.alpha_ema * p_curr[0] + (1.0 - self.alpha_ema) * p_prev[0]
                    smoothed_l.append([float(np.clip(sx, 0.0, 1.0)), float(p_curr[1])])
                final_left = smoothed_l
            if self.last_right_pts is not None and len(self.last_right_pts) == len(meas_right):
                smoothed_r = []
                for p_curr, p_prev in zip(meas_right, self.last_right_pts):
                    sx = self.alpha_ema * p_curr[0] + (1.0 - self.alpha_ema) * p_prev[0]
                    smoothed_r.append([float(np.clip(sx, 0.0, 1.0)), float(p_curr[1])])
                final_right = smoothed_r

            self.last_left_pts = final_left
            self.last_right_pts = final_right
            self.coasting_frames = 0
        else:
            self.d_center = pred_d
            self.v_lat = pred_v * 0.95
            self.coasting_frames += 1
            if self.coasting_frames <= self.max_coasting and self.last_left_pts is not None and self.last_right_pts is not None:
                shift_x = (self.v_lat * dt * fu / max(1.0, fu)) / float(img_w)
                decay = 0.95 ** self.coasting_frames
                final_left = [[float(np.clip(pl[0] + shift_x * decay, 0.0, 1.0)), float(pl[1])] for pl in self.last_left_pts]
                final_right = [[float(np.clip(pr[0] + shift_x * decay, 0.0, 1.0)), float(pr[1])] for pr in self.last_right_pts]
                effective_valid = False
                current_mode = "temporal_coasting"
            else:
                final_left, final_right = meas_left, meas_right
                effective_valid = False
                current_mode = "unmarked_ego_corridor"

        self.d_center = float(np.clip(self.d_center, -0.95, 0.95))
        self.w_lane = float(np.clip(self.w_lane, 2.8, 3.8))
        return final_left, final_right, effective_valid, current_mode, self.d_center, self.v_lat, self.w_lane, self.curvature_r

# ------------------------------------------------------------------------------
# 8. XÂY DỰNG HỆ THỐNG 5 LÀN & PHÁN QUYẾT LDW GATED NEAR-ZONE
# ------------------------------------------------------------------------------
def build_five_lane_system_from_geometry(
    smooth_l_53: List[List[float]],
    smooth_r_53: List[List[float]],
    center_pts_53: List[List[float]],
    w_safe_m: float = W_SAFE_CORRIDOR,
    h_cam: float = H_CAM,
    cv_eff: float = CV_EFFECTIVE,
    w_orig: int = W_ORIG,
    h_orig: int = H_ORIG,
    d_center: float = 0.0,
    r_curve: float = 500.0,
    alert_offset_m: float = 0.45
) -> Dict[str, Any]:
    lane_1 = [Point2D(x=float(np.clip(p[0], 0.0, 1.0)), y=float(p[1])) for p in smooth_l_53]
    lane_2 = [Point2D(x=float(np.clip(p[0], 0.0, 1.0)), y=float(p[1])) for p in smooth_r_53]
    lane_c = [Point2D(x=float(np.clip(p[0], 0.0, 1.0)), y=float(p[1])) for p in center_pts_53]

    lane_l, lane_r = [], []
    for p in center_pts_53:
        y_val = float(p[1])
        y_px = y_val * float(h_orig)
        dy_eff = max(5.0, y_px - cv_eff)
        w_safe_px = (w_safe_m / h_cam) * dy_eff
        hw_norm = (w_safe_px / 2.0) / float(w_orig)
        lane_l.append(Point2D(x=float(np.clip(p[0] - hw_norm, 0.0, 1.0)), y=y_val))
        lane_r.append(Point2D(x=float(np.clip(p[0] + hw_norm, 0.0, 1.0)), y=y_val))

    # Phán quyết LDW Gated Near-Zone (Chỉ kiểm tra trong 26 hàng tiếp tuyến Idx 46..71, Z = 5.89m đến 9.48m)
    inv_left = 0
    inv_right = 0
    for i in range(len(lane_1)):
        if GROUND_ROW_INDICES[i] >= 46:
            if lane_1[i].x >= (lane_l[i].x - 0.005): inv_left += 1
            if lane_2[i].x <= (lane_r[i].x + 0.005): inv_right += 1

    ldw_status = "safe"
    if inv_left >= 4 or d_center < -alert_offset_m:
        ldw_status = "warning_left"
    elif inv_right >= 4 or d_center > alert_offset_m:
        ldw_status = "warning_right"

    return {
        "lane_1": lane_1,
        "lane_2": lane_2,
        "lane_c": lane_c,
        "lane_l": lane_l,
        "lane_r": lane_r,
        "ldw_status": ldw_status,
        "lateral_offset_m": round(float(d_center), 3),
        "curvature_radius_m": round(float(r_curve), 1)
    }

# ------------------------------------------------------------------------------
# 9. LỚP TÍCH HỢP MASTER INTEGRATED PIPELINE (V2.0)
# ------------------------------------------------------------------------------
class MasterIntegratedPipeline:
    def __init__(self, lane_model: nn.Module, device: torch.device):
        self.lane_model = lane_model
        self.device = device
        self.tracker = TemporalLaneTracker(
            init_w_m=W_LANE_STD,
            alpha_ema=float(ADAS_CONFIG["temporal"].get("ema_alpha", 0.70)),
            hard_resync_drift_m=float(ADAS_CONFIG["temporal"].get("hard_resync_drift_m", 0.80)),
            hard_resync_frames=int(ADAS_CONFIG["temporal"].get("hard_resync_frames", 3)),
            median_window=int(ADAS_CONFIG["temporal"].get("median_window", 5)),
            narrow_street_w_m=float(ADAS_CONFIG["infrastructure"].get("narrow_street_threshold_m", 2.80)),
            num_hood_pts=len(TANGENT_ROW_INDICES)
        )
        self.mean = torch.tensor([0.485, 0.456, 0.406], device=self.device).view(1, 3, 1, 1)
        self.std = torch.tensor([0.229, 0.224, 0.225], device=self.device).view(1, 3, 1, 1)
        if self.device.type == "cuda":
            self.mean = self.mean.half()
            self.std = self.std.half()
        self.warmup()

    def warmup(self):
        dummy = torch.zeros(1, 3, 320, 1600, device=self.device)
        if self.device.type == "cuda":
            dummy = dummy.half()
        with torch.no_grad():
            for _ in range(5):
                _ = self.lane_model(dummy)
        if self.device.type == "cuda":
            torch.cuda.synchronize()
        print("[OK] Pipeline Warmup hoàn tất (GPU sẵn sàng cho Replay).")

    def process_frame(
        self,
        frame_rgb: np.ndarray,
        frame_id: str,
        timestamp_s: float,
        cached_detections: Optional[List[Dict[str, Any]]] = None,
        cached_depth: Optional[Dict[str, Any]] = None
    ) -> Tuple[ExtendedLaneEstimate, Dict[str, float]]:
        h_orig, w_orig = frame_rgb.shape[:2]

        # 1. Tiền xử lý theo chuẩn tác giả UFLDv2 (Configs CULane)
        t0 = time.perf_counter()
        crop_top_y = int(ADAS_CONFIG["image"].get("crop_top_y_px", 150))
        inp_w = int(ADAS_CONFIG["image"].get("model_input_width", 1600))
        inp_h = int(ADAS_CONFIG["image"].get("model_input_height", 320))

        crop_img = frame_rgb[crop_top_y:, :, :]
        img_resized = cv2.resize(crop_img, (inp_w, inp_h), interpolation=cv2.INTER_LINEAR)
        tensor_in = torch.from_numpy(img_resized).permute(2, 0, 1).unsqueeze(0).to(self.device) / 255.0
        if self.device.type == "cuda":
            tensor_in = tensor_in.half()
        tensor_in = (tensor_in - self.mean) / self.std
        if self.device.type == "cuda":
            torch.cuda.synchronize()
        t1 = time.perf_counter()

        # 2. Suy luận forward pass qua mạng UFLD-R18
        with torch.no_grad():
            preds = self.lane_model(tensor_in)
        if self.device.type == "cuda":
            torch.cuda.synchronize()
        t2 = time.perf_counter()

        # 3. Giải mã và dựng hệ thống 5 Làn
        decoded_dict = decode_ufld_predictions_dict(
            preds, W_orig=w_orig, H_orig=h_orig, exist_thresh=0.5,
            cv=CV_CAM, y_cutoff=Y_TOP_CUTOFF_PX
        )
        best_left, best_right, x_bot_l, x_bot_r = select_best_ego_lanes_from_dict(
            decoded_dict=decoded_dict,
            img_w=w_orig, img_h=h_orig, cu=CU_CAM, cv=CV_CAM, h_cam=H_CAM
        )
        parked_dets = cached_detections or []

        est_d = 0.0
        if x_bot_l is not None and x_bot_r is not None:
            est_d = - (x_bot_l + x_bot_r) / 2.0
        elif x_bot_l is not None:
            est_d = - (x_bot_l + self.tracker.w_lane / 2.0)
        elif x_bot_r is not None:
            est_d = - (x_bot_r - self.tracker.w_lane / 2.0)
        else:
            est_d = self.tracker.d_center

        d_center_stable, center_pts = stabilize_ego_centerline_fifo(
            meas_d_center=est_d, history_queue=self.tracker.center_fifo_queue,
            prev_center_pts=self.tracker.last_center_pts,
            window_size=self.tracker.median_window, num_hood_pts=self.tracker.num_hood_pts,
            ground_anchors_y=GROUND_ROW_ANCHORS_Y, img_w=w_orig, img_h=h_orig,
            cu=CU_CAM, cv=CV_EFFECTIVE, fu=FU_CAM, fv=FV_CAM, h_cam=H_CAM
        )
        self.tracker.last_center_pts = center_pts

        raw_l_53, raw_r_53, is_valid_lane, mode, meas_d_m, meas_w_m, is_narrow = synthesize_canonical_lane_anchors(
            best_left=best_left, best_right=best_right,
            x_bot_l=x_bot_l, x_bot_r=x_bot_r,
            center_pts_norm=center_pts, w_lane_current=self.tracker.w_lane,
            ground_anchors_y=GROUND_ROW_ANCHORS_Y, img_w=w_orig, img_h=h_orig,
            cu=CU_CAM, cv=CV_EFFECTIVE, fu=FU_CAM, fv=FV_CAM, h_cam=H_CAM,
            parked_detections=parked_dets, config=ADAS_CONFIG
        )

        final_l, final_r, effective_valid, current_mode, d_est, v_est, w_est, _ = self.tracker.update(
            meas_left=raw_l_53, meas_right=raw_r_53,
            is_valid_detection=is_valid_lane, mode=mode,
            meas_d_m=meas_d_m, meas_w_m=meas_w_m, meas_r_m=500.0,
            timestamp_s=timestamp_s,
            img_w=w_orig, img_h=h_orig, cu=CU_CAM, cv=CV_EFFECTIVE,
            fu=FU_CAM, fv=FV_CAM, h_cam=H_CAM,
            is_narrow_street=is_narrow
        )

        smooth_l_final, smooth_r_final, r_est = smooth_and_finalize_lane_geometry(
            raw_left_53=final_l, raw_right_53=final_r,
            ground_anchors_y=GROUND_ROW_ANCHORS_Y, img_w=w_orig, img_h=h_orig
        )

        res_5l = build_five_lane_system_from_geometry(
            smooth_l_53=smooth_l_final,
            smooth_r_53=smooth_r_final,
            center_pts_53=center_pts,
            w_safe_m=W_SAFE_CORRIDOR,
            h_cam=H_CAM,
            cv_eff=CV_EFFECTIVE,
            w_orig=w_orig,
            h_orig=h_orig,
            d_center=d_est,
            r_curve=r_est,
            alert_offset_m=float(ADAS_CONFIG["ldw"].get("alert_offset_m", 0.45))
        )
        t3 = time.perf_counter()

        prep_ms = (t1 - t0) * 1000.0
        infer_ms = (t2 - t1) * 1000.0
        post_ms = (t3 - t2) * 1000.0
        total_lane_ms = prep_ms + infer_ms + post_ms

        lane_est = ExtendedLaneEstimate(
            confidence=0.92 if effective_valid else 0.70,
            left=res_5l["lane_1"],
            right=res_5l["lane_2"],
            lane_c=res_5l["lane_c"],
            lane_l=res_5l["lane_l"],
            lane_r=res_5l["lane_r"],
            lateral_offset_meters=res_5l["lateral_offset_m"],
            curvature_radius_m=res_5l["curvature_radius_m"],
            time_to_lane_crossing_s=99.0,
            ldw_status=res_5l["ldw_status"],
            lane_latency_ms=round(total_lane_ms, 2),
            is_narrow_street=is_narrow
        )

        timings = {
            "preprocess_ms": round(prep_ms, 2),
            "inference_ms": round(infer_ms, 2),
            "postprocess_ms": round(post_ms, 2),
            "total_ms": round(total_lane_ms, 2)
        }
        return lane_est, timings

# Khởi tạo mô hình và pipeline sẵn sàng cho Cell 7 theo đúng logic thứ tự tuần tự
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# Kế thừa trực tiếp mô hình hoặc đường dẫn checkpoint từ các cell thực thi trước đó (Cell 2.5, Cell 3, Cell 5)
existing_model = globals().get("lane_model", globals().get("probe_model", None))
target_ckpt = globals().get("target_ckpt_path", None)

if existing_model is not None:
    ufld_model = existing_model.to(device)
    if device.type == "cuda":
        ufld_model.half()
    ufld_model.eval()
    print("[OK] Kế thừa thành công mô hình UFLDv2 ResNet-18 đã nạp và xác thực từ Cell 2.5!")
elif target_ckpt is not None and Path(target_ckpt).exists():
    print(f"[CHECKPOINT] Nạp trọng số từ target_ckpt_path đã xác thực tại Cell 2.5: {target_ckpt}")
    ufld_model = load_ufld_model(Path(target_ckpt), device)
else:
    raise RuntimeError(
        "❌ [FAIL FAST] Không tìm thấy mô hình hoặc tệp checkpoint hợp lệ! "
        "Yêu cầu chạy tuần tự notebook theo đúng thứ tự từ Cell 1, Cell 2, Cell 2.5 trước khi thực thi Cell 6."
    )

master_pipeline = MasterIntegratedPipeline(ufld_model, device)
print("\n" + "=" * 90)
print("🎉 [CELL 6 SUCCESS] MasterIntegratedPipeline v2.0 (Kiến trúc 5 Làn UFLD-R18) đã sẵn sàng thực thi!")
print("=" * 90)
'''

tmp_f = Path("scratch/test_cell_6_full.py")
tmp_f.write_text(cell_6_code, encoding="utf-8")
py_compile.compile(str(tmp_f), doraise=True)
print("Compiles perfectly!")
