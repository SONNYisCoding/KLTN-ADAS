# ==============================================================================
# KAGGLE 1-CELL STANDALONE: MULTI-ARCHITECTURE & MULTI-SEED (17/29/43) 2-CLASS KITTI MOT
# ==============================================================================
# Chay doc lap (~60-90 giay tren Tesla T4), KHONG can chay lai Cell 1..8!
# Danh gia 9 mo hinh tren 3 chuoi chuan KITTI (0000, 0001, 0002 = 834 frames, nap RAM):
#   - YOLOv10s COCO Pretrained (yolov10s.pt)
#   - YOLOv10n (BDD100K, seed 17)
#   - YOLO11s  (BDD100K, seed 17)
#   - YOLOv8s  (BDD100K, seeds 17, 29, 43) -> 3-Seed Mean ± Std
#   - YOLOv10s (BDD100K, seeds 17, 29, 43) -> 3-Seed Mean ± Std
# Xuat tep: /kaggle/working/multiseed_mot_benchmark_t4.json
# ==============================================================================
import gc
import importlib.util
import json
import logging
import math
import subprocess
import sys
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np
import torch

print("=" * 92)
print("🚀 [MULTI-SEED MOT T4] DANH GIA 9 MO HINH & DA SEED (17/29/43) CHUAN 2 LOP KITTI")
print("=" * 92)

if importlib.util.find_spec("ultralytics") is None or importlib.util.find_spec("lap") is None:
    print("⏳ Dang cai dat ultralytics & lap>=0.5.12...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "ultralytics", "lap>=0.5.12"])

from ultralytics import YOLO
logging.getLogger("ultralytics").setLevel(logging.ERROR)

try:
    import lap as _bt_lap_mod
except Exception:
    _bt_lap_mod = None
try:
    from scipy.optimize import linear_sum_assignment as _bt_scipy_lsa
except Exception:
    _bt_scipy_lsa = None

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
print(f"  • Hardware Device : {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'}")

# 1. Dinh tuyen 3 dataset dau vao O(1)
_int_root = next(
    (
        p for p in (
            Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-integration-data"),
            Path("/kaggle/input/kltn-adas-integration-data"),
            Path("./Data/00_SHARED_INTEGRATION"),
        )
        if p.is_dir()
    ),
    None,
)
_tr_root = next(
    (
        p for p in (
            Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-trained-artifacts"),
            Path("/kaggle/input/kltn-adas-trained-artifacts"),
            Path("./kltn-adas-trained-artifacts"),
        )
        if p.is_dir()
    ),
    None,
)
_base_pt = next(
    (
        p for p in (
            Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-baseline-models/kltn-adas-baseline-models/yolov10s.pt"),
            Path("/kaggle/input/kltn-adas-baseline-models/kltn-adas-baseline-models/yolov10s.pt"),
            Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-baseline-models/yolov10s.pt"),
            Path("/kaggle/input/kltn-adas-baseline-models/yolov10s.pt"),
        )
        if p.is_file()
    ),
    None,
)

if _int_root is None or _tr_root is None:
    raise FileNotFoundError(f"Thieu dataset dau vao! integration={_int_root}, trained={_tr_root}")

IMG_ROOT = _int_root / "canonical/KITTI/Tracking/training/image_02"
LBL_ROOT = _int_root / "canonical/KITTI/Tracking/training/label_02"
EVAL_SEQS = ["0000", "0001", "0002"]


# 2. StandaloneByteTracker (dong nhat 100% voi Cell 3 Master Pipeline)
def _bt_xyxy_to_xyah(b):
    w, h = max(1.0, float(b[2] - b[0])), max(1.0, float(b[3] - b[1]))
    return np.array([b[0] + 0.5 * w, b[1] + 0.5 * h, w / h, h], dtype=np.float64)


def _bt_xyah_to_xyxy(s):
    h = max(1.0, float(s[3]))
    w = max(1.0, float(s[2]) * h)
    return np.array([s[0] - 0.5 * w, s[1] - 0.5 * h, s[0] + 0.5 * w, s[1] + 0.5 * h], dtype=np.float64)


def _bt_iou_matrix(a, b):
    if len(a) == 0 or len(b) == 0:
        return np.zeros((len(a), len(b)), dtype=np.float64)
    inter = np.maximum(0.0, np.minimum(a[:, None, 2], b[None, :, 2]) - np.maximum(a[:, None, 0], b[None, :, 0])) * np.maximum(
        0.0, np.minimum(a[:, None, 3], b[None, :, 3]) - np.maximum(a[:, None, 1], b[None, :, 1])
    )
    ua = np.maximum(0.0, a[:, 2] - a[:, 0]) * np.maximum(0.0, a[:, 3] - a[:, 1])
    ub = np.maximum(0.0, b[:, 2] - b[:, 0]) * np.maximum(0.0, b[:, 3] - b[:, 1])
    return inter / np.maximum(1e-6, ua[:, None] + ub[None, :] - inter)


def _bt_linear_assignment(cost, thresh):
    nr, nc = cost.shape
    if nr == 0 or nc == 0:
        return [], list(range(nr)), list(range(nc))
    matches = []
    if _bt_lap_mod is not None:
        _, x, _ = _bt_lap_mod.lapjv(cost, extend_cost=True, cost_limit=float(thresh))
        for r, c in enumerate(x):
            if c >= 0:
                matches.append((r, int(c)))
    elif _bt_scipy_lsa is not None:
        rs, cs = _bt_scipy_lsa(cost)
        for r, c in zip(rs.tolist(), cs.tolist()):
            if cost[r, c] <= thresh:
                matches.append((r, c))
    else:
        pairs = sorted(((float(cost[r, c]), r, c) for r in range(nr) for c in range(nc) if cost[r, c] <= thresh))
        ur, uc = set(), set()
        for _, r, c in pairs:
            if r not in ur and c not in uc:
                matches.append((r, c))
                ur.add(r)
                uc.add(c)
    mr, mc = {r for r, _ in matches}, {c for _, c in matches}
    return matches, [r for r in range(nr) if r not in mr], [c for c in range(nc) if c not in mc]


class _ByteKalman8D:
    def __init__(self):
        self._F = np.eye(8, dtype=np.float64)
        for i in range(4):
            self._F[i, i + 4] = 1.0
        self._std_pos, self._std_vel = 1.0 / 20.0, 1.0 / 160.0

    def initiate(self, xyah):
        mean = np.r_[xyah, np.zeros(4, dtype=np.float64)]
        h = max(1.0, float(xyah[3]))
        std = np.array([2 * self._std_pos * h, 2 * self._std_pos * h, 1e-2, 2 * self._std_pos * h, 10 * self._std_vel * h, 10 * self._std_vel * h, 1e-5, 10 * self._std_vel * h], dtype=np.float64)
        return mean, np.diag(std * std)

    def predict(self, mean, cov):
        h = max(1.0, float(mean[3]))
        std = np.array([self._std_pos * h, self._std_pos * h, 1e-2, self._std_pos * h, self._std_vel * h, self._std_vel * h, 1e-5, self._std_vel * h], dtype=np.float64)
        return self._F @ mean, self._F @ cov @ self._F.T + np.diag(std * std)

    def update(self, mean, cov, xyah):
        h = max(1.0, float(mean[3]))
        r_std = np.array([self._std_pos * h, self._std_pos * h, 1e-1, self._std_pos * h], dtype=np.float64)
        S = cov[:4, :4] + np.diag(r_std * r_std)
        K = np.linalg.solve(S, cov[:4, :]).T
        return mean + K @ (xyah - mean[:4]), cov - K @ S @ K.T


class _ByteSTrack:
    def __init__(self, det, kf):
        self.track_id = 0
        self.mean, self.cov = kf.initiate(_bt_xyxy_to_xyah(np.asarray(det["bbox"], dtype=np.float64)))
        self.score, self.class_id, self.class_name = float(det["confidence"]), int(det["class_id"]), str(det["class"])
        self.state, self.is_activated, self.frame_id, self.tracklet_len = "NEW", False, 0, 0

    @property
    def xyxy(self):
        return _bt_xyah_to_xyxy(self.mean[:4])

    def predict(self, kf):
        if self.state != "TRACKED":
            self.mean[7] = 0.0
        self.mean, self.cov = kf.predict(self.mean, self.cov)

    def activate(self, track_id, frame_id):
        self.track_id, self.state, self.is_activated, self.frame_id, self.tracklet_len = int(track_id), "TRACKED", (frame_id == 1), frame_id, 0

    def _apply_det(self, det, kf, frame_id, inc_len):
        self.mean, self.cov = kf.update(self.mean, self.cov, _bt_xyxy_to_xyah(np.asarray(det["bbox"], dtype=np.float64)))
        self.score, self.class_id, self.class_name = float(det["confidence"]), int(det["class_id"]), str(det["class"])
        self.state, self.is_activated, self.frame_id = "TRACKED", True, frame_id
        self.tracklet_len = (self.tracklet_len + 1) if inc_len else 0


class StandaloneByteTracker:
    def __init__(self, track_high_thresh=0.50, track_low_thresh=0.30, new_track_thresh=0.60, track_buffer=30, match_thresh=0.80, fuse_score=True):
        self.track_high_thresh, self.track_low_thresh, self.new_track_thresh = float(track_high_thresh), float(track_low_thresh), float(new_track_thresh)
        self.max_time_lost, self.match_thresh, self.fuse_score = max(1, int(track_buffer)), float(match_thresh), bool(fuse_score)
        self._kf = _ByteKalman8D()
        self.reset()

    def reset(self):
        self.tracked_stracks, self.lost_stracks, self.removed_stracks = [], [], []
        self.frame_id, self._next_id = 0, 1

    def _alloc_id(self):
        tid = self._next_id
        self._next_id += 1
        return tid

    def update(self, detections):
        self.frame_id += 1
        dets_high = [d for d in detections if float(d["confidence"]) >= self.track_high_thresh]
        dets_low = [d for d in detections if self.track_low_thresh <= float(d["confidence"]) < self.track_high_thresh]
        unconfirmed = [t for t in self.tracked_stracks if not t.is_activated]
        tracked = [t for t in self.tracked_stracks if t.is_activated]
        seen, strack_pool = set(), []
        for t in tracked + self.lost_stracks:
            if t.track_id not in seen:
                seen.add(t.track_id)
                strack_pool.append(t)
        for t in strack_pool + unconfirmed:
            t.predict(self._kf)
        activated, refind, lost, removed = [], [], [], []
        if strack_pool and dets_high:
            ious = _bt_iou_matrix(np.asarray([t.xyxy for t in strack_pool], dtype=np.float64), np.asarray([d["bbox"] for d in dets_high], dtype=np.float64))
            if self.fuse_score:
                ious = ious * np.asarray([float(d["confidence"]) for d in dets_high], dtype=np.float64)[None, :]
            m1, ut1, ud1 = _bt_linear_assignment(1.0 - ious, self.match_thresh)
        else:
            m1, ut1, ud1 = [], list(range(len(strack_pool))), list(range(len(dets_high)))
        for it, idet in m1:
            trk = strack_pool[it]
            if trk.state == "TRACKED":
                trk._apply_det(dets_high[idet], self._kf, self.frame_id, True)
                activated.append(trk)
            else:
                trk._apply_det(dets_high[idet], self._kf, self.frame_id, False)
                refind.append(trk)
        r_tracked = [strack_pool[i] for i in ut1 if strack_pool[i].state == "TRACKED"]
        if r_tracked and dets_low:
            m2, ut2, _ = _bt_linear_assignment(1.0 - _bt_iou_matrix(np.asarray([t.xyxy for t in r_tracked], dtype=np.float64), np.asarray([d["bbox"] for d in dets_low], dtype=np.float64)), 0.5)
        else:
            m2, ut2 = [], list(range(len(r_tracked)))
        for it, idet in m2:
            r_tracked[it]._apply_det(dets_low[idet], self._kf, self.frame_id, True)
            activated.append(r_tracked[it])
        for it in ut2:
            if r_tracked[it].state != "LOST":
                r_tracked[it].state = "LOST"
                lost.append(r_tracked[it])
        rem_high = [dets_high[i] for i in ud1]
        if unconfirmed and rem_high:
            ious3 = _bt_iou_matrix(np.asarray([t.xyxy for t in unconfirmed], dtype=np.float64), np.asarray([d["bbox"] for d in rem_high], dtype=np.float64))
            if self.fuse_score:
                ious3 = ious3 * np.asarray([float(d["confidence"]) for d in rem_high], dtype=np.float64)[None, :]
            m3, uuc, ud3 = _bt_linear_assignment(1.0 - ious3, 0.7)
        else:
            m3, uuc, ud3 = [], list(range(len(unconfirmed))), list(range(len(rem_high)))
        for it, idet in m3:
            unconfirmed[it]._apply_det(rem_high[idet], self._kf, self.frame_id, True)
            activated.append(unconfirmed[it])
        for it in uuc:
            unconfirmed[it].state = "REMOVED"
            removed.append(unconfirmed[it])
        for idet in ud3:
            det = rem_high[idet]
            if float(det["confidence"]) >= self.new_track_thresh:
                nt = _ByteSTrack(det, self._kf)
                nt.activate(self._alloc_id(), self.frame_id)
                activated.append(nt)
        for trk in self.lost_stracks:
            if (self.frame_id - trk.frame_id) > self.max_time_lost:
                trk.state = "REMOVED"
                removed.append(trk)
        active_map = {t.track_id: t for t in [t for t in self.tracked_stracks if t.state == "TRACKED"] + activated + refind}
        self.tracked_stracks = list(active_map.values())
        rem_ids = {t.track_id for t in removed}
        self.lost_stracks = list({t.track_id: t for t in self.lost_stracks + lost if t.track_id not in active_map and t.track_id not in rem_ids}.values())
        return [{"track_id": int(t.track_id), "class": t.class_name, "bbox": np.rint(t.xyxy).astype(int).tolist()} for t in self.tracked_stracks if t.is_activated]


# 3. Ham cham MOT 2 lop chuan KITTI (Car + Pedestrian)
BDD10_SET = {"pedestrian", "person", "rider", "car", "truck", "bus", "train", "motorcycle", "bicycle", "traffic light", "traffic sign"}


def _iou(a, b):
    iw = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    ih = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = iw * ih
    if inter <= 0.0:
        return 0.0
    return inter / max(1e-6, (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter)


def _map_cls(c):
    s = str(c).strip().lower()
    if s in ("car", "van"):
        return "Car"
    if s in ("person", "pedestrian"):
        return "Pedestrian"
    return None


def _parse_gt(lbl_path: Path):
    by_f, dc_f = defaultdict(list), defaultdict(list)
    for ln in lbl_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        ps = ln.strip().split()
        if len(ps) < 17:
            continue
        fi, tid, ct = int(ps[0]), int(ps[1]), ps[2]
        bx = [float(ps[6]), float(ps[7]), float(ps[8]), float(ps[9])]
        if ct == "DontCare":
            dc_f[fi].append(bx)
        elif ct in ("Car", "Van"):
            by_f[fi].append({"track_id": tid, "kitti_class": "Car", "bbox": bx})
        elif ct == "Pedestrian":
            by_f[fi].append({"track_id": tid, "kitti_class": "Pedestrian", "bbox": bx})
    return by_f, dc_f


def _fin_mot(st):
    gt = max(1, st["gt_total"])
    tp, fp, fn, sw = st["tp"], st["fp"], st["fn"], st["id_sw"]
    deta = tp / max(1.0, float(tp + fp + fn))
    assa = st["idtp"] / max(1.0, float(tp + fp + fn))
    return {
        "GT": st["gt_total"], "TP": tp, "FP": fp, "FN": fn, "ID_Sw": sw,
        "MOTA_pct": round(100.0 * (1.0 - (fp + fn + sw) / float(gt)), 2),
        "IDF1_pct": round(100.0 * (2.0 * st["idtp"]) / max(1.0, float(2 * tp + fp + fn)), 2),
        "HOTA_pct": round(100.0 * math.sqrt(max(0.0, deta * assa)), 2),
        "Precision_pct": round(100.0 * tp / max(1, tp + fp), 2),
        "Recall_pct": round(100.0 * tp / float(gt), 2),
    }


# 4. Nap truoc 834 frames vao RAM bang da luong (8 threads -> nhanh gap 5-6x tren Kaggle FUSE)
t_load0 = time.perf_counter()
gt_cache = {seq: _parse_gt(LBL_ROOT / f"{seq}.txt") for seq in EVAL_SEQS}
img_items = [(seq, int(img_p.stem), img_p) for seq in EVAL_SEQS for img_p in sorted((IMG_ROOT / seq).glob("*.png"))]


def _read_one(item):
    seq, fidx, p = item
    return seq, fidx, cv2.imread(str(p))


with ThreadPoolExecutor(max_workers=8) as _ex:
    frames_ram = [(s, fi, im) for s, fi, im in _ex.map(_read_one, img_items) if im is not None]
print(f"  • Da nap RAM {len(frames_ram)} frames ({EVAL_SEQS}) trong {time.perf_counter() - t_load0:.1f}s", flush=True)

# 5. Chay du 9 mo hinh tren Tesla T4
yolo_runs = [
    ("YOLOv10s_COCO_Pretrained", "COCO", 0, _base_pt, None),
    ("YOLOv10n_BDD100K_seed17", "YOLOv10n", 17, _tr_root / "yolov10n_confirm_seed17/weights/best.pt", _tr_root / "yolov10n_confirm_seed17/results.csv"),
    ("YOLO11s_BDD100K_seed17", "YOLO11s", 17, _tr_root / "yolo11s_confirm_seed17/weights/best.pt", _tr_root / "yolo11s_confirm_seed17/results.csv"),
    ("YOLOv8s_BDD100K_seed17", "YOLOv8s", 17, _tr_root / "yolov8s_confirm_seed17/weights/best.pt", _tr_root / "yolov8s_confirm_seed17/results.csv"),
    ("YOLOv8s_BDD100K_seed29", "YOLOv8s", 29, _tr_root / "yolov8s_confirm_seed29/weights/best.pt", _tr_root / "yolov8s_confirm_seed29/results.csv"),
    ("YOLOv8s_BDD100K_seed43", "YOLOv8s", 43, _tr_root / "yolov8s_confirm_seed43/weights/best.pt", _tr_root / "yolov8s_confirm_seed43/results.csv"),
    ("YOLOv10s_BDD100K_seed17", "YOLOv10s", 17, _tr_root / "yolov10s_confirm_seed17/weights/best.pt", _tr_root / "yolov10s_confirm_seed17/results.csv"),
    ("YOLOv10s_BDD100K_seed29", "YOLOv10s", 29, _tr_root / "yolov10s_confirm_seed29/weights/best.pt", _tr_root / "yolov10s_confirm_seed29/results.csv"),
    ("YOLOv10s_BDD100K_seed43", "YOLOv10s", 43, _tr_root / "yolov10s_confirm_seed43/weights/best.pt", _tr_root / "yolov10s_confirm_seed43/results.csv"),
]

results_rows = []
for r_label, fam, sd, pt_p, csv_p in yolo_runs:
    if pt_p is None or not Path(pt_p).is_file():
        print(f"  ⚠️ Bo qua {r_label}: khong thay {pt_p}")
        continue
    bdd_val = {}
    if csv_p is not None and Path(csv_p).is_file():
        lns = [ln.strip() for ln in Path(csv_p).read_text(encoding="utf-8").splitlines() if ln.strip()]
        hdr = [c.strip() for c in lns[0].split(",")]
        rws = [[float(v.strip()) for v in ln.split(",")] for ln in lns[1:]]
        im50, im95, ip, ir = hdr.index("metrics/mAP50(B)"), hdr.index("metrics/mAP50-95(B)"), hdr.index("metrics/precision(B)"), hdr.index("metrics/recall(B)")
        br = max(rws, key=lambda r: 0.1 * r[im50] + 0.9 * r[im95])
        bdd_val = {
            "bdd_map50_pct": round(br[im50] * 100.0, 2),
            "bdd_map50_95_pct": round(br[im95] * 100.0, 2),
            "bdd_precision_pct": round(br[ip] * 100.0, 2),
            "bdd_recall_pct": round(br[ir] * 100.0, 2),
        }

    ym = YOLO(str(pt_p))
    ym_names = dict(ym.names)
    for _ in range(5):
        _ = ym.predict(source=frames_ram[0][2], imgsz=640, conf=0.25, iou=0.45, device=DEVICE, verbose=False)

    bt = StandaloneByteTracker(track_high_thresh=0.50, track_low_thresh=0.30, new_track_thresh=0.60, track_buffer=30, match_thresh=0.80, fuse_score=True)
    st_2c = {"tp": 0, "fp": 0, "fn": 0, "id_sw": 0, "gt_total": 0, "idtp": 0}
    st_car = {"tp": 0, "fp": 0, "fn": 0, "id_sw": 0, "gt_total": 0, "idtp": 0}
    st_ped = {"tp": 0, "fp": 0, "fn": 0, "id_sw": 0, "gt_total": 0, "idtp": 0}
    cur_s, prev_m, cooc = None, {}, defaultdict(lambda: defaultdict(int))
    det_ms_l, post_ms_l = [], []

    for seq, fidx, im in frames_ram:
        if seq != cur_s:
            bt.reset()
            for (kc, _), pc in cooc.items():
                bh = max(pc.values())
                st_2c["idtp"] += bh
                (st_car if kc == "Car" else st_ped)["idtp"] += bh
            cur_s, prev_m, cooc = seq, {}, defaultdict(lambda: defaultdict(int))

        res_y = ym.predict(source=im, imgsz=640, conf=0.25, iou=0.45, device=DEVICE, verbose=False)[0]
        spd = getattr(res_y, "speed", {}) or {}
        det_ms_l.append(float(spd.get("preprocess", 0.0)) + float(spd.get("inference", 0.0)) + float(spd.get("postprocess", 0.0)))
        post_ms_l.append(float(spd.get("postprocess", 0.0)))

        raw_d = []
        if res_y.boxes is not None and len(res_y.boxes) > 0:
            b_xy = res_y.boxes.xyxy.cpu().numpy()
            b_cf = res_y.boxes.conf.cpu().numpy()
            b_cl = res_y.boxes.cls.cpu().numpy().astype(int)
            for bi in range(len(b_xy)):
                cname = ym_names.get(int(b_cl[bi]), str(b_cl[bi])).lower()
                if cname in BDD10_SET:
                    raw_d.append({"bbox": b_xy[bi].tolist(), "confidence": float(b_cf[bi]), "class_id": int(b_cl[bi]), "class": cname})

        preds = []
        for tr_o in bt.update(raw_d):
            kc = _map_cls(tr_o["class"])
            if kc is not None:
                preds.append({"track_id": tr_o["track_id"], "kitti_class": kc, "bbox": [float(v) for v in tr_o["bbox"]]})

        gts, dcs = gt_cache[seq][0].get(fidx, []), gt_cache[seq][1].get(fidx, [])
        cands = sorted([(_iou(g["bbox"], p["bbox"]), gi, pi) for gi, g in enumerate(gts) for pi, p in enumerate(preds) if g["kitti_class"] == p["kitti_class"] and _iou(g["bbox"], p["bbox"]) >= 0.50], reverse=True)
        ug, up = set(), set()
        for _, gi, pi in cands:
            if gi not in ug and pi not in up:
                ug.add(gi)
                up.add(pi)
                gid, pid, kc = gts[gi]["track_id"], preds[pi]["track_id"], gts[gi]["kitti_class"]
                for bkd in (st_2c, st_car if kc == "Car" else st_ped):
                    bkd["tp"] += 1
                    bkd["gt_total"] += 1
                    if (kc, gid) in prev_m and prev_m[(kc, gid)] != pid:
                        bkd["id_sw"] += 1
                prev_m[(kc, gid)] = pid
                cooc[(kc, gid)][pid] += 1
        for gi, g_u in enumerate(gts):
            if gi not in ug:
                for bkd in (st_2c, st_car if g_u["kitti_class"] == "Car" else st_ped):
                    bkd["fn"] += 1
                    bkd["gt_total"] += 1
        for pi, p_u in enumerate(preds):
            if pi not in up and not any(_iou(p_u["bbox"], db) >= 0.50 for db in dcs):
                for bkd in (st_2c, st_car if p_u["kitti_class"] == "Car" else st_ped):
                    bkd["fp"] += 1

    for (kc, _), pc in cooc.items():
        bh = max(pc.values())
        st_2c["idtp"] += bh
        (st_car if kc == "Car" else st_ped)["idtp"] += bh

    f2c, fcar, fped = _fin_mot(st_2c), _fin_mot(st_car), _fin_mot(st_ped)
    row = {
        "run": r_label, "family": fam, "seed": sd, **bdd_val,
        "det_total_ms": round(float(np.mean(det_ms_l)), 2),
        "postprocess_nms_ms": round(float(np.mean(post_ms_l)), 2),
        "p95_postprocess_ms": round(float(np.percentile(post_ms_l, 95)), 2),
        "mota_2class_pct": f2c["MOTA_pct"], "idf1_2class_pct": f2c["IDF1_pct"], "hota_2class_pct": f2c["HOTA_pct"],
        "id_sw_2class": f2c["ID_Sw"], "recall_2class_pct": f2c["Recall_pct"], "precision_2class_pct": f2c["Precision_pct"],
        "car_mota_pct": fcar["MOTA_pct"], "car_recall_pct": fcar["Recall_pct"],
        "ped_mota_pct": fped["MOTA_pct"], "ped_recall_pct": fped["Recall_pct"],
    }
    results_rows.append(row)
    print(f"  • {r_label:<25}: mAP50={str(bdd_val.get('bdd_map50_pct', 'N/A')):>5}% | MOTA={f2c['MOTA_pct']:5.2f}% | IDF1={f2c['IDF1_pct']:5.2f}% | HOTA={f2c['HOTA_pct']:5.2f}% | ID_Sw={f2c['ID_Sw']:2d} | Det={row['det_total_ms']:5.2f}ms (Post={row['postprocess_nms_ms']:.2f}ms)", flush=True)
    del ym
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()

# 6. Tong hop Multi-Seed Mean ± Std (Seeds 17, 29, 43)
multiseed_summary = {}
print("\n" + "=" * 92)
print("★ TONG HOP DA SEED (N=3: SEEDS 17, 29, 43) TREN CUNG TESLA T4")
print("=" * 92)
for fam_k in ("YOLOv8s", "YOLOv10s"):
    fr = [x for x in results_rows if x["family"] == fam_k and x["seed"] in (17, 29, 43)]
    if len(fr) >= 2:
        agg = {
            "n_seeds": len(fr),
            "bdd_map50_mean_std": f"{np.mean([x['bdd_map50_pct'] for x in fr]):.2f} ± {np.std([x['bdd_map50_pct'] for x in fr]):.2f}",
            "bdd_map50_95_mean_std": f"{np.mean([x['bdd_map50_95_pct'] for x in fr]):.2f} ± {np.std([x['bdd_map50_95_pct'] for x in fr]):.2f}",
            "bdd_precision_mean_std": f"{np.mean([x['bdd_precision_pct'] for x in fr]):.2f} ± {np.std([x['bdd_precision_pct'] for x in fr]):.2f}",
            "mota_2class_mean_std": f"{np.mean([x['mota_2class_pct'] for x in fr]):.2f} ± {np.std([x['mota_2class_pct'] for x in fr]):.2f}",
            "idf1_2class_mean_std": f"{np.mean([x['idf1_2class_pct'] for x in fr]):.2f} ± {np.std([x['idf1_2class_pct'] for x in fr]):.2f}",
            "hota_2class_mean_std": f"{np.mean([x['hota_2class_pct'] for x in fr]):.2f} ± {np.std([x['hota_2class_pct'] for x in fr]):.2f}",
            "id_sw_mean_std": f"{np.mean([x['id_sw_2class'] for x in fr]):.1f} ± {np.std([x['id_sw_2class'] for x in fr]):.1f}",
            "det_ms_mean_std": f"{np.mean([x['det_total_ms'] for x in fr]):.2f} ± {np.std([x['det_total_ms'] for x in fr]):.2f}",
        }
        multiseed_summary[fam_k] = agg
        print(f"  • {fam_k:<9} (N={agg['n_seeds']}): mAP50={agg['bdd_map50_mean_std']}% | MOTA={agg['mota_2class_mean_std']}% | IDF1={agg['idf1_2class_mean_std']}% | HOTA={agg['hota_2class_mean_std']}% | ID_Sw={agg['id_sw_mean_std']} | Det={agg['det_ms_mean_std']}ms")

out_payload = {
    "hardware_device": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "CPU",
    "eval_sequences": EVAL_SEQS,
    "n_frames": len(frames_ram),
    "runs": results_rows,
    "multiseed_summary": multiseed_summary,
}
out_path = Path("/kaggle/working/multiseed_mot_benchmark_t4.json") if Path("/kaggle/working").is_dir() else Path("./multiseed_mot_benchmark_t4.json")
out_path.write_text(json.dumps(out_payload, indent=2, ensure_ascii=False), encoding="utf-8")
print(f"\n🎉 [SUCCESS] Da xuat tep: {out_path.resolve()} ({out_path.stat().st_size / 1024:.1f} KB)")
