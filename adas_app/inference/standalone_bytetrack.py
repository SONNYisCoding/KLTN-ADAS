"""
`adas_app/inference/standalone_bytetrack.py` — Standalone ByteTrack Multi-Object Tracker
========================================================================================
Faithful pure-NumPy implementation of ByteTrack two-stage association (Zhang et al., ECCV 2022)
with KLTN-ADAS Pareto configuration:
  `track_high_thresh=0.50`, `track_low_thresh=0.30`, `new_track_thresh=0.60`,
  `match_thresh=0.80`, `track_buffer=30`, `fuse_score=True`.

Zero PyTorch / Ultralytics runtime dependency. Designed for:
  1. CPU-GPU pipelined overlap (runs on CPU while GPU executes Depth + Lane).
  2. Lightweight Windows x64 and NVIDIA Jetson Orin Nano deployment.
"""

from __future__ import annotations

from typing import Any, Dict, List, Sequence, Tuple
import numpy as np

try:
    import lap as _lap_mod
except ImportError:
    _lap_mod = None


def _hungarian_min_weight_assignment(cost_matrix: np.ndarray) -> Tuple[List[int], List[int]]:
    """Exact O(N^2 * M) Kuhn-Munkres / Jonker-Volgenant shortest-augmenting-path solver in pure Python/NumPy.
    Eliminates the 120 MB `scipy` dependency while guaranteeing 100% optimal minimum-cost assignment."""
    n_rows, n_cols = cost_matrix.shape
    if n_rows == 0 or n_cols == 0:
        return [], []
    transposed = False
    mat = np.asarray(cost_matrix, dtype=np.float64)
    if n_rows > n_cols:
        mat = mat.T
        n_rows, n_cols = mat.shape
        transposed = True

    # 1-indexed potentials u[0..n_rows], v[0..n_cols], p[0..n_cols] (matched row for col j)
    u = [0.0] * (n_rows + 1)
    v = [0.0] * (n_cols + 1)
    p = [0] * (n_cols + 1)
    way = [0] * (n_cols + 1)
    rows_l = mat.tolist()
    inf = 1e18

    for i in range(1, n_rows + 1):
        p[0] = i
        j0 = 0
        minv = [inf] * (n_cols + 1)
        used = [False] * (n_cols + 1)
        row_i = rows_l[i - 1]
        while True:
            used[j0] = True
            i0 = p[j0]
            delta = inf
            j1 = 0
            r_cur = rows_l[i0 - 1]
            u_i0 = u[i0]
            for j in range(1, n_cols + 1):
                if not used[j]:
                    cur = r_cur[j - 1] - u_i0 - v[j]
                    if cur < minv[j]:
                        minv[j] = cur
                        way[j] = j0
                    if minv[j] < delta:
                        delta = minv[j]
                        j1 = j
            for j in range(n_cols + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while True:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
            if j0 == 0:
                break

    row_ind: List[int] = []
    col_ind: List[int] = []
    for j in range(1, n_cols + 1):
        if p[j] > 0:
            r_idx = p[j] - 1
            c_idx = j - 1
            if transposed:
                row_ind.append(c_idx)
                col_ind.append(r_idx)
            else:
                row_ind.append(r_idx)
                col_ind.append(c_idx)
    return row_ind, col_ind


def _xyxy_to_xyah(box: np.ndarray) -> np.ndarray:
    w = max(1.0, float(box[2] - box[0]))
    h = max(1.0, float(box[3] - box[1]))
    cx = float(box[0]) + 0.5 * w
    cy = float(box[1]) + 0.5 * h
    return np.array([cx, cy, w / h, h], dtype=np.float64)


def _xyah_to_xyxy(xyah: np.ndarray) -> np.ndarray:
    cx, cy, a, h = float(xyah[0]), float(xyah[1]), max(0.05, float(xyah[2])), max(1.0, float(xyah[3]))
    w = a * h
    return np.array([cx - 0.5 * w, cy - 0.5 * h, cx + 0.5 * w, cy + 0.5 * h], dtype=np.float64)


def _iou_matrix(boxes_a: np.ndarray, boxes_b: np.ndarray) -> np.ndarray:
    if len(boxes_a) == 0 or len(boxes_b) == 0:
        return np.zeros((len(boxes_a), len(boxes_b)), dtype=np.float64)
    ax1, ay1, ax2, ay2 = boxes_a[:, 0:1], boxes_a[:, 1:2], boxes_a[:, 2:3], boxes_a[:, 3:4]
    bx1, by1, bx2, by2 = boxes_b[:, 0:1].T, boxes_b[:, 1:2].T, boxes_b[:, 2:3].T, boxes_b[:, 3:4].T
    ix1 = np.maximum(ax1, bx1)
    iy1 = np.maximum(ay1, by1)
    ix2 = np.minimum(ax2, bx2)
    iy2 = np.minimum(ay2, by2)
    inter = np.maximum(0.0, ix2 - ix1) * np.maximum(0.0, iy2 - iy1)
    area_a = np.maximum(0.0, ax2 - ax1) * np.maximum(0.0, ay2 - ay1)
    area_b = np.maximum(0.0, bx2 - bx1) * np.maximum(0.0, by2 - by1)
    return inter / np.maximum(area_a + area_b - inter, 1e-6)


def _linear_assignment(cost_matrix: np.ndarray, thresh: float) -> Tuple[List[Tuple[int, int]], List[int], List[int]]:
    n_rows, n_cols = cost_matrix.shape
    if n_rows == 0 or n_cols == 0:
        return [], list(range(n_rows)), list(range(n_cols))

    matches: List[Tuple[int, int]] = []
    if _lap_mod is not None:
        _, x, _ = _lap_mod.lapjv(cost_matrix, extend_cost=True, cost_limit=float(thresh))
        unmatched_a = []
        matched_b = set()
        for r_idx, c_idx in enumerate(x):
            if c_idx >= 0:
                matches.append((int(r_idx), int(c_idx)))
                matched_b.add(int(c_idx))
            else:
                unmatched_a.append(int(r_idx))
        unmatched_b = [j for j in range(n_cols) if j not in matched_b]
        return matches, unmatched_a, unmatched_b

    row_ind, col_ind = _hungarian_min_weight_assignment(cost_matrix)
    matched_a, matched_b = set(), set()
    for r_i, c_i in zip(row_ind, col_ind):
        if cost_matrix[r_i, c_i] <= thresh:
            matches.append((r_i, c_i))
            matched_a.add(r_i)
            matched_b.add(c_i)
    matches.sort(key=lambda pair: pair[0])
    return (
        matches,
        [i for i in range(n_rows) if i not in matched_a],
        [j for j in range(n_cols) if j not in matched_b],
    )


class _ByteKalman8D:
    """Standard 8-state ByteTrack Kalman Filter `[cx, cy, a, h, vx, vy, va, vh]`."""

    def __init__(self) -> None:
        self._F = np.eye(8, dtype=np.float64)
        for i in range(4):
            self._F[i, i + 4] = 1.0
        self._H = np.eye(4, 8, dtype=np.float64)
        self._std_pos = 1.0 / 20.0
        self._std_vel = 1.0 / 160.0

    def initiate(self, xyah: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        mean = np.zeros(8, dtype=np.float64)
        mean[:4] = xyah
        h = max(1.0, float(xyah[3]))
        std = np.array(
            [
                2.0 * self._std_pos * h,
                2.0 * self._std_pos * h,
                1e-2,
                2.0 * self._std_pos * h,
                10.0 * self._std_vel * h,
                10.0 * self._std_vel * h,
                1e-5,
                10.0 * self._std_vel * h,
            ],
            dtype=np.float64,
        )
        return mean, np.diag(std * std)

    def predict(self, mean: np.ndarray, cov: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        h = max(1.0, float(mean[3]))
        std = np.array(
            [
                self._std_pos * h,
                self._std_pos * h,
                1e-2,
                self._std_pos * h,
                self._std_vel * h,
                self._std_vel * h,
                1e-5,
                self._std_vel * h,
            ],
            dtype=np.float64,
        )
        mean_p = self._F @ mean
        cov_p = self._F @ cov @ self._F.T + np.diag(std * std)
        return mean_p, cov_p

    def update(self, mean: np.ndarray, cov: np.ndarray, xyah: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        h = max(1.0, float(mean[3]))
        r_std = np.array([self._std_pos * h, self._std_pos * h, 1e-1, self._std_pos * h], dtype=np.float64)
        S = cov[:4, :4] + np.diag(r_std * r_std)
        K = np.linalg.solve(S, cov[:4, :]).T
        mean_u = mean + K @ (xyah - mean[:4])
        cov_u = cov - K @ S @ K.T
        return mean_u, cov_u


class _STrack:
    __slots__ = (
        "track_id",
        "mean",
        "cov",
        "score",
        "class_id",
        "class_name",
        "is_vehicle",
        "is_collision_target",
        "state",
        "is_activated",
        "frame_id",
        "start_frame",
        "tracklet_len",
    )

    def __init__(self, det: Dict[str, Any], kf: _ByteKalman8D) -> None:
        self.track_id: int = 0
        self.mean, self.cov = kf.initiate(_xyxy_to_xyah(np.asarray(det["bbox"], dtype=np.float64)))
        self.score: float = float(det["confidence"])
        self.class_id: int = int(det["class_id"])
        self.class_name: str = str(det["class"])
        self.is_vehicle: bool = bool(det.get("is_vehicle", False))
        self.is_collision_target: bool = bool(det.get("is_collision_target", True))
        self.state: str = "NEW"
        self.is_activated: bool = False
        self.frame_id: int = 0
        self.start_frame: int = 0
        self.tracklet_len: int = 0

    @property
    def xyxy(self) -> np.ndarray:
        return _xyah_to_xyxy(self.mean[:4])

    def predict(self, kf: _ByteKalman8D) -> None:
        if self.state != "TRACKED":
            self.mean[7] = 0.0
        self.mean, self.cov = kf.predict(self.mean, self.cov)

    def activate(self, track_id: int, frame_id: int) -> None:
        self.track_id = int(track_id)
        self.state = "TRACKED"
        self.is_activated = frame_id == 1
        self.frame_id = frame_id
        self.start_frame = frame_id
        self.tracklet_len = 0

    def re_activate(self, det: Dict[str, Any], kf: _ByteKalman8D, frame_id: int) -> None:
        self.mean, self.cov = kf.update(self.mean, self.cov, _xyxy_to_xyah(np.asarray(det["bbox"], dtype=np.float64)))
        self.score = float(det["confidence"])
        self.class_id = int(det["class_id"])
        self.class_name = str(det["class"])
        self.is_vehicle = bool(det.get("is_vehicle", self.is_vehicle))
        self.is_collision_target = bool(det.get("is_collision_target", self.is_collision_target))
        self.state = "TRACKED"
        self.is_activated = True
        self.frame_id = frame_id
        self.tracklet_len = 0

    def update(self, det: Dict[str, Any], kf: _ByteKalman8D, frame_id: int) -> None:
        self.mean, self.cov = kf.update(self.mean, self.cov, _xyxy_to_xyah(np.asarray(det["bbox"], dtype=np.float64)))
        self.score = float(det["confidence"])
        self.class_id = int(det["class_id"])
        self.class_name = str(det["class"])
        self.is_vehicle = bool(det.get("is_vehicle", self.is_vehicle))
        self.is_collision_target = bool(det.get("is_collision_target", self.is_collision_target))
        self.state = "TRACKED"
        self.is_activated = True
        self.frame_id = frame_id
        self.tracklet_len += 1


class StandaloneByteTracker:
    """Two-stage ByteTrack tracker (Pareto `low_thresh=0.30`) with zero Ultralytics/PyTorch dependency."""

    def __init__(
        self,
        track_high_thresh: float = 0.50,
        track_low_thresh: float = 0.30,
        new_track_thresh: float = 0.60,
        track_buffer: int = 30,
        match_thresh: float = 0.80,
        fuse_score: bool = True,
    ) -> None:
        self.track_high_thresh = float(track_high_thresh)
        self.track_low_thresh = float(track_low_thresh)
        self.new_track_thresh = float(new_track_thresh)
        self.max_time_lost = max(1, int(track_buffer))
        self.match_thresh = float(match_thresh)
        self.fuse_score = bool(fuse_score)
        self._kf = _ByteKalman8D()
        self.reset()

    def reset(self) -> None:
        self.tracked_stracks: List[_STrack] = []
        self.lost_stracks: List[_STrack] = []
        self.removed_stracks: List[_STrack] = []
        self.frame_id: int = 0
        self._next_id: int = 1

    def warmup_tracker(self, num_steps: int = 4) -> None:
        """Pre-warm Kalman + linear assignment buffers and reset cleanly to eliminate Frame-0 latency spikes."""
        sample_high = [
            {
                "class_id": 2,
                "class": "car",
                "bbox": [300.0 + k * 4.0, 180.0, 420.0 + k * 4.0, 280.0],
                "confidence": 0.85,
                "is_vehicle": True,
                "is_collision_target": True,
            }
            for k in range(3)
        ]
        sample_low = [
            {
                "class_id": 2,
                "class": "car",
                "bbox": [302.0 + k * 4.0, 180.0, 422.0 + k * 4.0, 280.0],
                "confidence": 0.38,
                "is_vehicle": True,
                "is_collision_target": True,
            }
            for k in range(3)
        ]
        for step in range(max(2, int(num_steps))):
            self.update(sample_high if step % 2 == 0 else sample_low)
        self.reset()

    def _alloc_id(self) -> int:
        tid = self._next_id
        self._next_id += 1
        return tid

    def update(self, detections: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
        self.frame_id += 1
        dets_high = [d for d in detections if float(d["confidence"]) >= self.track_high_thresh]
        dets_low = [d for d in detections if self.track_low_thresh <= float(d["confidence"]) < self.track_high_thresh]

        unconfirmed: List[_STrack] = []
        tracked: List[_STrack] = []
        for t in self.tracked_stracks:
            if t.is_activated:
                tracked.append(t)
            else:
                unconfirmed.append(t)

        # Pool active + lost tracks and predict one step
        seen_ids = set()
        strack_pool: List[_STrack] = []
        for t in tracked + self.lost_stracks:
            if t.track_id not in seen_ids:
                seen_ids.add(t.track_id)
                strack_pool.append(t)
        for t in strack_pool:
            t.predict(self._kf)
        for t in unconfirmed:
            t.predict(self._kf)

        # Stage 1: Associate high-score detections with strack_pool
        activated_stracks: List[_STrack] = []
        refind_stracks: List[_STrack] = []
        lost_stracks: List[_STrack] = []
        removed_stracks: List[_STrack] = []

        if strack_pool and dets_high:
            pool_boxes = np.asarray([t.xyxy for t in strack_pool], dtype=np.float64)
            det_boxes = np.asarray([d["bbox"] for d in dets_high], dtype=np.float64)
            ious = _iou_matrix(pool_boxes, det_boxes)
            if self.fuse_score:
                scores = np.asarray([float(d["confidence"]) for d in dets_high], dtype=np.float64)[None, :]
                ious = ious * scores
            cost1 = 1.0 - ious
            matches1, u_track1, u_det1 = _linear_assignment(cost1, self.match_thresh)
        else:
            matches1, u_track1, u_det1 = [], list(range(len(strack_pool))), list(range(len(dets_high)))

        for it, idet in matches1:
            trk = strack_pool[it]
            det = dets_high[idet]
            if trk.state == "TRACKED":
                trk.update(det, self._kf, self.frame_id)
                activated_stracks.append(trk)
            else:
                trk.re_activate(det, self._kf, self.frame_id)
                refind_stracks.append(trk)

        # Stage 2: Associate low-score detections with unmatched tracked tracks
        r_tracked = [strack_pool[i] for i in u_track1 if strack_pool[i].state == "TRACKED"]
        if r_tracked and dets_low:
            rt_boxes = np.asarray([t.xyxy for t in r_tracked], dtype=np.float64)
            dl_boxes = np.asarray([d["bbox"] for d in dets_low], dtype=np.float64)
            cost2 = 1.0 - _iou_matrix(rt_boxes, dl_boxes)
            matches2, u_track2, _ = _linear_assignment(cost2, 0.5)
        else:
            matches2, u_track2 = [], list(range(len(r_tracked)))

        for it, idet in matches2:
            trk = r_tracked[it]
            trk.update(dets_low[idet], self._kf, self.frame_id)
            activated_stracks.append(trk)
        for it in u_track2:
            trk = r_tracked[it]
            if trk.state != "LOST":
                trk.state = "LOST"
                lost_stracks.append(trk)

        # Stage 3: Associate remaining high-score detections with unconfirmed tracks
        rem_high = [dets_high[i] for i in u_det1]
        if unconfirmed and rem_high:
            uc_boxes = np.asarray([t.xyxy for t in unconfirmed], dtype=np.float64)
            rh_boxes = np.asarray([d["bbox"] for d in rem_high], dtype=np.float64)
            ious3 = _iou_matrix(uc_boxes, rh_boxes)
            if self.fuse_score:
                scores3 = np.asarray([float(d["confidence"]) for d in rem_high], dtype=np.float64)[None, :]
                ious3 = ious3 * scores3
            matches3, u_unconf, u_det3 = _linear_assignment(1.0 - ious3, 0.7)
        else:
            matches3, u_unconf, u_det3 = [], list(range(len(unconfirmed))), list(range(len(rem_high)))

        for it, idet in matches3:
            trk = unconfirmed[it]
            trk.update(rem_high[idet], self._kf, self.frame_id)
            activated_stracks.append(trk)
        for it in u_unconf:
            unconfirmed[it].state = "REMOVED"
            removed_stracks.append(unconfirmed[it])

        # Stage 4: Initialize new tracks from remaining high-score detections >= new_track_thresh
        for idet in u_det3:
            det = rem_high[idet]
            if float(det["confidence"]) >= self.new_track_thresh:
                new_t = _STrack(det, self._kf)
                new_t.activate(self._alloc_id(), self.frame_id)
                activated_stracks.append(new_t)

        # Prune expired lost tracks
        for trk in self.lost_stracks:
            if (self.frame_id - trk.frame_id) > self.max_time_lost:
                trk.state = "REMOVED"
                removed_stracks.append(trk)

        # Merge lists cleanly by track_id
        active_map: Dict[int, _STrack] = {}
        for t in [t for t in self.tracked_stracks if t.state == "TRACKED"] + activated_stracks + refind_stracks:
            active_map[t.track_id] = t
        self.tracked_stracks = list(active_map.values())

        removed_ids = {t.track_id for t in removed_stracks}
        lost_map: Dict[int, _STrack] = {}
        for t in self.lost_stracks + lost_stracks:
            if t.track_id not in active_map and t.track_id not in removed_ids:
                lost_map[t.track_id] = t
        self.lost_stracks = list(lost_map.values())
        self.removed_stracks = removed_stracks[-64:]

        out: List[Dict[str, Any]] = []
        for t in self.tracked_stracks:
            if not t.is_activated:
                continue
            bx = np.rint(t.xyxy).astype(int).tolist()
            out.append(
                {
                    "track_id": int(t.track_id),
                    "class_id": int(t.class_id),
                    "class": t.class_name,
                    "bbox": bx,
                    "confidence": round(float(t.score), 3),
                    "is_confirmed": True,
                    "is_vehicle": bool(t.is_vehicle),
                    "is_collision_target": bool(t.is_collision_target),
                }
            )
        return out


__all__ = ["StandaloneByteTracker"]
