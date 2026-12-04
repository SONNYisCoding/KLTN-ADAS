"""
`adas_app/core/perception_pipeline.py` — Unified Real-Time ADAS Perception & Kinodynamic Pipeline
================================================================================================
Implements Stage M3 of `/KLTN-ADAS/reference/DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md`:
  - `DepthTTCExtractor`: 4-sided ROI inset `(20%, 10%, 25%)`, LiDAR linear calibration `(alpha, beta)`,
    `2x2` Adaptive Kalman Filter (3 LiDAR `R(z)` zones + `|a| <= max_accel_mps2` + inertial coasting),
    Optical Looming TTC, `TTL = 3.0 s` state pruning, and `Active Driving ROI Band` vertical remapping
    for `16:9` dashcams / Jetson CSI cameras.
  - `ADASPerceptionPipeline`:
    * Connects `UnifiedInferenceBackend` (`TensorRT` / `ORT-CUDA` / `ORT-DirectML` / `ORT-CPU`) with
      CPU-GPU overlap (`StandaloneByteTracker` runs on CPU concurrently with `Depth + Lane` inference).
    * Lock-free `ConfigSnapshot` hot-reload (`< 0.01 ms` per frame, zero pipeline restart when adjusting
      `horizon_y_px`, `hood_cutoff_y_px`, `h_cam_m`, `vehicle_width_m`, or ISO thresholds).
    * Online Focus-of-Expansion (`OnlineCameraCalibrator`) auto-calibration integration.
    * Full-pipeline 10-iteration `warmup()` eliminating Frame-0 latency spikes.
    * 100% mathematical parity with `MasterIntegratedPipeline v5.4` (`UNIFIED MASTER ALL_PASS == True`).
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import gc
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

import cv2
import numpy as np

import adas_app
from adas_app.core.adas_config_hud import OnlineCameraCalibrator, yaml_to_adas_config_bridge
from adas_app.core.clothoid_depth_vo import CameraIntrinsics, ClothoidDepthVOEngine, ClothoidVOConfig
from adas_app.core.config_manager import ADASConfigManager, ConfigSnapshot
from adas_app.core.contracts import (
    CorridorParamsRecord,
    FCWStatusRecord,
    FiveLaneRecord,
    FramePerceptionResult,
    HardwareTelemetryRecord,
    LDWStatusRecord,
    Object3DRecord,
    RawFramePacket,
    RoadContextRecord,
    TimingBreakdownRecord,
)
from adas_app.core.corridor_geometry import (
    AdaptiveLaneWidthEstimator,
    ObjectMaskedRoadGeometryAnalyzer,
    PhaseAwareCorridorSmoother,
    build_clothoid_five_lane_system,
    build_virtual_lane2_from_depth,
    check_strict_ego_corridor_gating,
    clean_and_filter_physical_lane,
    decode_ufld_predictions_dict,
    select_best_ego_lanes_from_dict,
)
from adas_app.inference import (
    StandaloneByteTracker,
    UnifiedInferenceBackend,
    decode_yolov10_one2one_output,
    get_cuda_vram_usage_mb,
    preprocess_imagenet_nchw,
    preprocess_yolo_letterbox_nchw,
)


def remap_cropped_depth_to_full_frame(
    d_band: np.ndarray,
    orig_h: int,
    orig_w: int,
    y_top: int,
    y_bottom: int,
    sky_fill_m: float = 80.0,
) -> np.ndarray:
    """Embed a cropped `[y_top:y_bottom]` depth prediction back into a full-frame-aligned `(dh_full, dw)`
    depth map so downstream pinhole / normal equations preserve exact `sy = dh_full / orig_h` scaling.
    When `y_top == 0` and `y_bottom >= orig_h` (e.g. KITTI `1242x375`), returns `d_band` with zero copy."""
    yt = max(0, int(y_top))
    yb = min(int(orig_h), int(y_bottom))
    if yt == 0 and yb >= int(orig_h):
        return np.asarray(d_band, dtype=np.float32)

    bh, dw = d_band.shape[:2]
    dh_full = max(32, int(round(float(orig_h) * float(dw) / max(1.0, float(orig_w)))))
    r_top = max(0, min(dh_full - 4, int(round(float(yt) * float(dh_full) / float(orig_h)))))
    r_bot = max(r_top + 4, min(dh_full, int(round(float(yb) * float(dh_full) / float(orig_h)))))
    target_bh = r_bot - r_top

    band_resized = (
        np.asarray(d_band, dtype=np.float32)
        if target_bh == bh
        else cv2.resize(np.asarray(d_band, dtype=np.float32), (dw, target_bh), interpolation=cv2.INTER_LINEAR)
    )
    full_map = np.empty((dh_full, dw), dtype=np.float32)
    if r_top > 0:
        full_map[:r_top, :] = float(sky_fill_m)
    full_map[r_top:r_bot, :] = band_resized
    if r_bot < dh_full:
        full_map[r_bot:, :] = band_resized[-1:, :]
    return full_map


class DepthTTCExtractor:
    """Subsystem 3 post-processor: 4-sided ROI inset `(20%, 10%, 25%)`, LiDAR linear calibration,
    `2x2` Adaptive Kalman Filter, Optical Looming TTC, and ISO 15623 preliminary classification."""

    def __init__(self) -> None:
        self.kalman_trackers: Dict[int, Dict[str, Any]] = {}
        self.area_ema: Dict[int, float] = {}
        self.area_history: Dict[int, List[Tuple[float, float]]] = {}

    def reset(self) -> None:
        self.kalman_trackers.clear()
        self.area_ema.clear()
        self.area_history.clear()

    def _update_kalman_cv_2x2(
        self, tid: int, z_meas: float, timestamp_s: float, max_accel_mps2: float
    ) -> Tuple[float, float, Optional[float], bool]:
        if tid not in self.kalman_trackers:
            self.kalman_trackers[tid] = {
                "x": np.array([float(z_meas), 0.0], dtype=np.float64),
                "P": np.diag([1.0, 4.0]),
                "last_ts": float(timestamp_s),
                "last_valid_ttc": None,
                "coast_count": 0,
            }
            return round(float(z_meas), 2), 0.0, None, False

        trk = self.kalman_trackers[tid]
        dt = max(0.01, min(0.5, float(timestamp_s) - float(trk["last_ts"])))
        trk["last_ts"] = float(timestamp_s)
        prev_v = float(trk["x"][1])

        F = np.array([[1.0, dt], [0.0, 1.0]], dtype=np.float64)
        q_a = 1.5
        G = np.array([0.5 * dt * dt, dt], dtype=np.float64)
        Q = np.outer(G, G) * (q_a**2)

        trk["x"] = F @ trk["x"]
        trk["P"] = F @ trk["P"] @ F.T + Q

        z_prior = max(1.0, float(trk["x"][0]))
        if z_prior < 15.0:
            R = 0.053
        elif z_prior <= 40.0:
            R = 0.271
        else:
            R = 3.388

        H = np.array([1.0, 0.0], dtype=np.float64)
        y_res = float(z_meas) - float(H @ trk["x"])
        S = float(H @ trk["P"] @ H.T) + R
        K = (trk["P"] @ H.T) / max(1e-6, S)

        trk["x"] = trk["x"] + K * y_res
        trk["P"] = (np.eye(2) - np.outer(K, H)) @ trk["P"]

        max_dv = float(max_accel_mps2) * dt
        v_clamped = float(np.clip(trk["x"][1], prev_v - max_dv, prev_v + max_dv))
        trk["x"][1] = v_clamped

        z_est = max(0.5, float(trk["x"][0]))
        v_closing = -v_clamped
        is_coasting = False

        if v_closing > 0.30:
            ttc_val = max(0.1, round(z_est / v_closing, 2))
            trk["last_valid_ttc"] = ttc_val
            trk["coast_count"] = 0
        elif -0.50 <= v_closing <= 0.30:
            if trk["last_valid_ttc"] is not None and trk["coast_count"] < 4:
                ttc_val = trk["last_valid_ttc"]
                trk["coast_count"] += 1
                is_coasting = True
            else:
                ttc_val = None
        else:
            ttc_val = None
            trk["last_valid_ttc"] = None
            trk["coast_count"] = 0

        return round(z_est, 2), round(v_clamped, 2), ttc_val, is_coasting

    def _compute_optical_looming_ttc(self, tid: int, bbox: Sequence[float], timestamp_s: float) -> Optional[float]:
        raw_area = max(1.0, float((bbox[2] - bbox[0]) * (bbox[3] - bbox[1])))
        cur_ema = 0.70 * raw_area + 0.30 * self.area_ema.get(tid, raw_area)
        self.area_ema[tid] = cur_ema
        hist = self.area_history.setdefault(tid, [])
        hist.append((float(timestamp_s), cur_ema))
        if len(hist) > 8:
            hist.pop(0)
        if len(hist) >= 2:
            dt_a = hist[-1][0] - hist[0][0]
            d_a = hist[-1][1] - hist[0][1]
            if dt_a > 1e-4 and d_a > 1.0:
                # Perspective area scaling: A ~ 1/Z^2 => TTC = 2 * A / (dA/dt)
                return round(float((2.0 * cur_ema) / max(1.0, d_a / dt_a)), 1)
        return None

    def extract_objects_3d(
        self,
        d_compact: np.ndarray,
        tracks: Sequence[Dict[str, Any]],
        img_w: int,
        img_h: int,
        timestamp_s: float,
        adas_cfg: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
        dh, dw = d_compact.shape[:2]
        sx, sy = dw / float(img_w), dh / float(img_h)
        cal = adas_cfg["depth_calibration"]
        cam = adas_cfg["camera"]
        fcw_cfg = adas_cfg["fcw"]
        fcw_crit_thr = float(fcw_cfg["critical_ttc_s"])
        fcw_caut_thr = float(fcw_cfg["alert_ttc_s"])

        f_scale = float(cam["f_u_px"]) / max(1.0, float(cam.get("depth_focal_ref_px", cam["f_u_px"])))
        alpha_cal = float(cal["lidar_alpha"]) * f_scale
        beta_cal = float(cal["lidar_beta"]) * f_scale
        rx, rt, rb = float(cal["roi_inset_x"]), float(cal["roi_inset_top"]), float(cal["roi_inset_bottom"])
        max_accel = float(cal.get("max_accel_mps2", 6.0))
        ttl_s = float(cal.get("track_ttl_seconds", 3.0))

        if len(self.kalman_trackers) > 24:
            stale_tids = [
                k_t
                for k_t, v_t in self.kalman_trackers.items()
                if (float(timestamp_s) - float(v_t.get("last_ts", timestamp_s))) > ttl_s
            ]
            for st_id in stale_tids:
                self.kalman_trackers.pop(st_id, None)
                self.area_ema.pop(st_id, None)
                self.area_history.pop(st_id, None)

        objects_3d: List[Dict[str, Any]] = []
        for trk in tracks:
            if not trk.get("is_collision_target", True):
                continue
            tid = int(trk["track_id"])
            x1, y1, x2, y2 = [max(0, int(v)) for v in trk["bbox"]]
            x2, y2 = min(img_w, x2), min(img_h, y2)
            bw, bh = max(1, x2 - x1), max(1, y2 - y1)

            ix1 = max(0, min(dw - 1, int((x1 + rx * bw) * sx)))
            ix2 = max(ix1 + 1, min(dw, int((x2 - rx * bw) * sx)))
            iy1 = max(0, min(dh - 1, int((y1 + rt * bh) * sy)))
            iy2 = max(iy1 + 1, min(dh, int((y2 - rb * bh) * sy)))
            roi_np = d_compact[iy1:iy2, ix1:ix2]
            raw_z = float(np.median(roi_np)) if roi_np.size > 0 else 25.0
            calib_z = max(1.0, alpha_cal * raw_z + beta_cal)
            lat_x_m = round((((x1 + x2) / 2.0 - float(cam["c_u_px"])) * calib_z) / max(1.0, float(cam["f_u_px"])), 2)

            z_est, v_rel, ttc_val, is_coast = self._update_kalman_cv_2x2(tid, calib_z, timestamp_s, max_accel)
            looming_ttc = self._compute_optical_looming_ttc(tid, trk["bbox"], timestamp_s)

            if (ttc_val is not None and ttc_val <= fcw_crit_thr and z_est <= 35.0) or z_est <= 3.5:
                risk, code = "CRITICAL_BRAKE", "FCW_L2_URGENT"
            elif (ttc_val is not None and ttc_val <= fcw_caut_thr and z_est <= 40.0) or z_est <= 10.0:
                risk, code = "CAUTION", "FCW_L1"
            else:
                risk, code = "SAFE", None

            objects_3d.append(
                {
                    **trk,
                    "distance_m": z_est,
                    "lateral_x_m": lat_x_m,
                    "relative_speed_mps": v_rel,
                    "ttc_s": ttc_val,
                    "looming_ttc_s": looming_ttc,
                    "is_coasting": is_coast,
                    "risk_level": risk,
                    "alert_code": code,
                }
            )
        return objects_3d


class ADASPerceptionPipeline:
    """End-to-end real-time perception & kinodynamic fusion pipeline for Windows x64 and NVIDIA Jetson."""

    def __init__(
        self,
        config_manager: Optional[ADASConfigManager] = None,
        onnx_dir: Optional[Path] = None,
        engine_cache_dir: Optional[Path] = None,
        fusion_only: bool = False,
        on_build_progress: Optional[Callable[[str], None]] = None,
    ) -> None:
        self.config_manager = config_manager or ADASConfigManager()
        self._owns_cfg_mgr = config_manager is None
        self.onnx_dir = Path(onnx_dir) if onnx_dir is not None else adas_app.ONNX_DIR
        self.engine_cache_dir = Path(engine_cache_dir) if engine_cache_dir is not None else adas_app.ENGINE_CACHE_DIR
        self.fusion_only = bool(fusion_only)
        self.notes: List[str] = []

        snap = self.config_manager.get_snapshot()
        self._applied_cfg_version: int = snap.version
        self._active_ycfg: Dict[str, Any] = snap.yaml_dict
        self._active_adas_cfg: Dict[str, Any] = snap.adas_config

        cam_intr = CameraIntrinsics.from_yaml_dict(self._active_ycfg, apply_lidar_calib=True)
        veh_cfg = self._active_adas_cfg["vehicle"]
        inf_cfg = self._active_adas_cfg["infrastructure"]
        vo_cfg = ClothoidVOConfig(
            min_radius_m=float(veh_cfg.get("min_turn_radius_m", 6.0)),
            lane_width_m=float(veh_cfg.get("vehicle_width_m", 1.82)) + 2.0 * float(veh_cfg.get("min_side_margin_m", 0.19)),
            max_dx18_step_m=float(veh_cfg.get("max_dx18_rate_mps", 11.80)) * 0.10,
            extend_horizon_tail=True,
            auto_calibrate_horizon=bool(self._active_ycfg["mounting_extrinsics"].get("auto_calibrate_horizon", False)),
        )
        self.clothoid_engine = ClothoidDepthVOEngine(cam=cam_intr, cfg=vo_cfg)
        self.foe_calibrator = OnlineCameraCalibrator(
            init_foe_x_px=float(self._active_ycfg["mounting_extrinsics"].get("calibrated_foe_x_px", cam_intr.c_u_px)),
            init_horizon_y_px=cam_intr.c_v_effective_px,
            img_w=cam_intr.img_w,
            img_h=cam_intr.img_h,
        )
        self._foe_interactive_active = False
        self.road_analyzer = ObjectMaskedRoadGeometryAnalyzer()
        self.width_estimator = AdaptiveLaneWidthEstimator(
            default_w_m=inf_cfg["standard_lane_width_m"],
            w_min_m=inf_cfg["min_valid_lane_width_m"],
            w_max_m=inf_cfg["max_valid_lane_width_m"],
        )
        self.corridor_smoother = PhaseAwareCorridorSmoother()
        self.tracker = StandaloneByteTracker(
            track_high_thresh=0.50,
            track_low_thresh=float(self._active_adas_cfg["tracking"].get("bytetrack_low_thresh", 0.30)),
            new_track_thresh=0.60,
            track_buffer=30,
        )
        self.depth_ttc = DepthTTCExtractor()
        self._cpu_pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="adas_bytetrack")

        self.det_runner: Any = None
        self.dep_runner: Any = None
        self.lan_runner: Any = None
        self.active_backends: Dict[str, str] = {"det": "none", "depth": "none", "lane": "none"}
        self._det_input_hw: Tuple[int, int] = (640, 640)
        self._dep_input_hw: Tuple[int, int] = (154, 518)
        self._lan_input_hw: Tuple[int, int] = (320, 1600)

        if not self.fusion_only:
            self._init_inference_runners(on_build_progress=on_build_progress)

        self._cur_sequence: Optional[str] = None
        self.prev_lane1_norm: Optional[List[List[float]]] = None
        self.prev_lane2_norm: Optional[List[List[float]]] = None
        self.ldw_history_queue: List[float] = []
        self._ldw_persist_s: float = 0.0
        self._prev_d_stable: float = 0.0
        self._prev_timestamp: Optional[float] = None
        self._prev_obj_lat_map: Dict[Any, float] = {}
        self._vl2_state: Optional[Dict[str, Any]] = None
        self._locked_five_lane: Optional[Dict[str, Any]] = None
        self._prev_road_geom: Optional[Dict[str, Any]] = None
        self._corridor_state: Optional[Dict[str, Any]] = None

    def _resolve_onnx_model(self, candidates: Sequence[str]) -> Path:
        for fname in candidates:
            p = self.onnx_dir / fname
            if p.is_file():
                return p
        matches = sorted(self.onnx_dir.glob(candidates[0].split("_")[0] + "*.onnx"))
        if matches:
            return matches[0]
        raise FileNotFoundError(
            f"[ADASPerceptionPipeline FAIL-FAST] Could not find ONNX model {candidates} inside {self.onnx_dir}"
        )

    def _init_inference_runners(self, on_build_progress: Optional[Callable[[str], None]] = None) -> None:
        accel_cfg = self._active_ycfg.get("inference_acceleration", {})
        yolo_onnx = self._resolve_onnx_model(("yolov10s_custom_640.onnx", "yolov10s_bdd10.onnx"))
        depth_onnx = self._resolve_onnx_model(("depth_anything_v2_vits_154x518.onnx", "depth_anything_v2_vits.onnx"))
        lane_onnx = self._resolve_onnx_model(("ufldv2_culane_r18_320x1600.onnx", "ufldv2_culane_r18.onnx"))

        self.det_runner, b_det = UnifiedInferenceBackend.build_app_runner(
            "yolov10s_custom",
            yolo_onnx,
            (640, 640),
            accel_cfg=accel_cfg,
            cache_dir=self.engine_cache_dir,
            notes=self.notes,
            on_build_progress=on_build_progress,
        )
        self.dep_runner, b_dep = UnifiedInferenceBackend.build_app_runner(
            "depth_anything_v2_vits",
            depth_onnx,
            (154, 518),
            accel_cfg=accel_cfg,
            cache_dir=self.engine_cache_dir,
            notes=self.notes,
            on_build_progress=on_build_progress,
        )
        self.lan_runner, b_lan = UnifiedInferenceBackend.build_app_runner(
            "ufldv2_culane_r18",
            lane_onnx,
            (320, 1600),
            accel_cfg=accel_cfg,
            cache_dir=self.engine_cache_dir,
            notes=self.notes,
            on_build_progress=on_build_progress,
        )
        self.active_backends = {"det": b_det, "depth": b_dep, "lane": b_lan}

        if hasattr(self.det_runner, "in_shape") and len(self.det_runner.in_shape) == 4:
            dh, dw = self.det_runner.in_shape[2], self.det_runner.in_shape[3]
            if isinstance(dh, int) and isinstance(dw, int) and dh > 0 and dw > 0:
                self._det_input_hw = (dh, dw)
        if hasattr(self.dep_runner, "in_shape") and len(self.dep_runner.in_shape) == 4:
            dh, dw = self.dep_runner.in_shape[2], self.dep_runner.in_shape[3]
            if isinstance(dh, int) and isinstance(dw, int) and dh > 0 and dw > 0:
                self._dep_input_hw = (dh, dw)
        if hasattr(self.lan_runner, "in_shape") and len(self.lan_runner.in_shape) == 4:
            dh, dw = self.lan_runner.in_shape[2], self.lan_runner.in_shape[3]
            if isinstance(dh, int) and isinstance(dw, int) and dh > 0 and dw > 0:
                self._lan_input_hw = (dh, dw)

    def close(self) -> None:
        self._cpu_pool.shutdown(wait=False)
        for r in (self.det_runner, self.dep_runner, self.lan_runner):
            if r is not None and hasattr(r, "close"):
                r.close()
        if self._owns_cfg_mgr:
            self.config_manager.close()

    def _sync_hot_reload_snapshot(self) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        """Lock-free (< 0.01 ms) hot-reload check at the start of every frame."""
        snap: ConfigSnapshot = self.config_manager.get_snapshot()
        if snap.version != self._applied_cfg_version:
            self._applied_cfg_version = snap.version
            self._active_ycfg = snap.yaml_dict
            self._active_adas_cfg = snap.adas_config

            new_cam = CameraIntrinsics.from_yaml_dict(self._active_ycfg, apply_lidar_calib=True)
            self.clothoid_engine.cam = new_cam
            self.clothoid_engine.vo.cam = new_cam
            self.clothoid_engine.planner.cam = new_cam

            veh_cfg = self._active_adas_cfg["vehicle"]
            self.clothoid_engine.cfg.min_radius_m = float(veh_cfg.get("min_turn_radius_m", 6.0))
            self.clothoid_engine.cfg.lane_width_m = float(veh_cfg.get("vehicle_width_m", 1.82)) + 2.0 * float(
                veh_cfg.get("min_side_margin_m", 0.19)
            )
            self.clothoid_engine.cfg.max_dx18_step_m = float(veh_cfg.get("max_dx18_rate_mps", 11.80)) * 0.10
            self.clothoid_engine.cfg.auto_calibrate_horizon = bool(
                self._active_ycfg["mounting_extrinsics"].get("auto_calibrate_horizon", False)
            )

            inf_cfg = self._active_adas_cfg["infrastructure"]
            self.width_estimator.default_w_m = float(inf_cfg["standard_lane_width_m"])
            self.width_estimator.w_min_m = float(inf_cfg["min_valid_lane_width_m"])
            self.width_estimator.w_max_m = float(inf_cfg["max_valid_lane_width_m"])
            self.width_estimator.active_width_m = float(
                np.clip(self.width_estimator.active_width_m, self.width_estimator.w_min_m, self.width_estimator.w_max_m)
            )
        return self._active_ycfg, self._active_adas_cfg

    def start_foe_calibration(self, target_samples: int = 45) -> None:
        """Start interactive Online Focus-of-Expansion (`Auto-FOE`) horizon/yaw calibration."""
        cam = self.clothoid_engine.cam
        self.foe_calibrator = OnlineCameraCalibrator(
            init_foe_x_px=cam.c_u_px,
            init_horizon_y_px=cam.c_v_effective_px,
            img_w=cam.img_w,
            img_h=cam.img_h,
            target_samples=target_samples,
        )
        self._foe_interactive_active = True

    def reset_sequence_state(self) -> None:
        """Reset all temporal filters cleanly across video/sequence boundaries."""
        self.tracker.reset()
        self.depth_ttc.reset()
        self.clothoid_engine.reset()
        self.foe_calibrator.reset()
        self.road_analyzer.reset()
        self.width_estimator.reset()
        self.corridor_smoother.reset()
        self.prev_lane1_norm = None
        self.prev_lane2_norm = None
        self.ldw_history_queue.clear()
        self._ldw_persist_s = 0.0
        self._prev_d_stable = 0.0
        self._prev_timestamp = None
        self._prev_obj_lat_map.clear()
        self._vl2_state = None
        self._locked_five_lane = None
        self._prev_road_geom = None
        self._corridor_state = None

    def warmup(self, num_iterations: Optional[int] = None) -> None:
        """Full-pipeline warmup eliminating Frame-0 CUDA / DirectML / NumPy / LAP allocation spikes."""
        ycfg, _ = self._sync_hot_reload_snapshot()
        n_warm = int(
            num_iterations
            if num_iterations is not None
            else ycfg.get("inference_acceleration", {}).get("warmup_iterations", 10)
        )
        n_warm = max(1, n_warm)
        self.tracker.warmup_tracker(num_steps=4)
        img_w = int(ycfg["camera_hardware"]["img_w"])
        img_h = int(ycfg["camera_hardware"]["img_h"])
        rng = np.random.default_rng(17)
        dummy = rng.integers(30, 180, size=(img_h, img_w, 3), dtype=np.uint8)
        for i in range(n_warm):
            pkt = RawFramePacket(
                frame_id=i,
                sequence_name="_warmup_",
                timestamp_s=float(i) * 0.1,
                frame_bgr=dummy,
            )
            if self.fusion_only:
                d_dummy = np.full((154, 518), 18.0, dtype=np.float32)
                self.fuse_perception_step(
                    frame_bgr=dummy,
                    sequence_name="_warmup_",
                    frame_idx=i,
                    timestamp_s=float(i) * 0.1,
                    depth_map=d_dummy,
                    objects_3d=[],
                    raw_lanes_dict={},
                    ai_timings_ms={"det": 0.0, "byt": 0.0, "dep": 0.0, "ttc": 0.0, "lan": 0.0},
                )
            else:
                self.process_frame(pkt)
        self.reset_sequence_state()
        self._cur_sequence = None
        gc.collect()

    def process_frame(self, packet: RawFramePacket) -> FramePerceptionResult:
        """Run full live AI perception (`Det + ByteTrack + Depth/TTC + Lane`) + Kinodynamic Fusion."""
        if self.fusion_only:
            raise RuntimeError("ADASPerceptionPipeline was initialized with fusion_only=True; cannot run live ONNX models.")

        ycfg, adas_cfg = self._sync_hot_reload_snapshot()
        frame_bgr = packet.frame_bgr
        h, w = frame_bgr.shape[:2]

        if packet.sequence_name != self._cur_sequence:
            self.reset_sequence_state()
            self._cur_sequence = packet.sequence_name

        accel = ycfg.get("inference_acceleration", {})
        use_overlap = bool(accel.get("enable_cpu_gpu_overlap", True))

        # 1. YOLOv10s `one2one` Zero-NMS Detection
        t_det0 = time.perf_counter()
        det_h, det_w = self._det_input_hw
        in_yolo, scale, pad_l, pad_t = preprocess_yolo_letterbox_nchw(frame_bgr, target_w=det_w, target_h=det_h)
        out_yolo = self.det_runner.infer(in_yolo)
        min_conf = min(float(adas_cfg["tracking"].get("conf", 0.25)), float(self.tracker.track_low_thresh))
        raw_dets = decode_yolov10_one2one_output(out_yolo, h, w, scale, pad_l, pad_t, conf_thresh=min_conf)
        dt_det = (time.perf_counter() - t_det0) * 1000.0

        # 2. CPU-GPU Overlap: run `StandaloneByteTracker` on CPU concurrently with `Depth + Lane`
        def _run_bytetrack() -> Tuple[List[Dict[str, Any]], float]:
            tb0 = time.perf_counter()
            trks = self.tracker.update(raw_dets)
            return trks, (time.perf_counter() - tb0) * 1000.0

        fut_byt = self._cpu_pool.submit(_run_bytetrack) if use_overlap else None

        # 3a. DepthAnythingV2 ViT-S (`Active Driving ROI Band` `[y_top_crop:y_bot_crop]`)
        t_dep0 = time.perf_counter()
        y_top_crop = max(0, int(accel.get("depth_top_crop_y_px", 0)))
        y_bot_crop = min(h, int(adas_cfg["image"].get("hood_cutoff_y_px", h)))
        in_dep = preprocess_imagenet_nchw(frame_bgr, self._dep_input_hw, y_top=y_top_crop, y_bottom=y_bot_crop)
        raw_dep = self.dep_runner.infer(in_dep)
        if raw_dep.ndim == 4:
            d_band = raw_dep[0, 0]
        elif raw_dep.ndim == 3:
            d_band = raw_dep[0]
        else:
            d_band = raw_dep
        d_compact = remap_cropped_depth_to_full_frame(d_band, h, w, y_top_crop, y_bot_crop)
        dt_dep = (time.perf_counter() - t_dep0) * 1000.0

        # 3b. StandaloneUFLDv2 ResNet-18 (`[crop_top:hood_y]` -> `320x1600` -> `91,224` logits)
        t_lan0 = time.perf_counter()
        crop_top_lan = int(adas_cfg["image"].get("crop_top_y_px", int(h * 0.4)))
        in_lan = preprocess_imagenet_nchw(frame_bgr, self._lan_input_hw, y_top=crop_top_lan, y_bottom=y_bot_crop)
        out_lan = self.lan_runner.infer(in_lan)
        y_cutoff = float(adas_cfg["image"].get("ground_horizon_cutoff_y_px", 215.0))
        raw_lanes_dict = decode_ufld_predictions_dict(out_lan, W_orig=w, H_orig=h, exist_thresh=0.50, y_cutoff=y_cutoff)
        dt_lan = (time.perf_counter() - t_lan0) * 1000.0

        # Join ByteTrack result + extract 3D Kalman TTC
        tracks, dt_byt = fut_byt.result() if fut_byt is not None else _run_bytetrack()
        t_ttc0 = time.perf_counter()
        objects_3d = self.depth_ttc.extract_objects_3d(d_compact, tracks, w, h, packet.timestamp_s, adas_cfg)
        dt_ttc = (time.perf_counter() - t_ttc0) * 1000.0

        return self.fuse_perception_step(
            frame_bgr=frame_bgr,
            sequence_name=packet.sequence_name,
            frame_idx=packet.frame_id,
            timestamp_s=packet.timestamp_s,
            depth_map=d_compact,
            objects_3d=objects_3d,
            raw_lanes_dict=raw_lanes_dict,
            ai_timings_ms={
                "det": round(dt_det, 3),
                "byt": round(dt_byt, 3),
                "dep": round(dt_dep, 3),
                "ttc": round(dt_ttc, 3),
                "lan": round(dt_lan, 3),
            },
        )

    def fuse_perception_step(
        self,
        frame_bgr: np.ndarray,
        sequence_name: str,
        frame_idx: int,
        timestamp_s: float,
        depth_map: np.ndarray,
        objects_3d: List[Dict[str, Any]],
        raw_lanes_dict: Dict[int, List[List[float]]],
        ai_timings_ms: Optional[Dict[str, float]] = None,
        frame_id_str: Optional[str] = None,
    ) -> FramePerceptionResult:
        """Execute Stage-3/4 Unified Kinodynamic Clothoid VO + 3D Road Geometry + 5-Lane Corridor + Strict Gating."""
        ycfg, adas_cfg = self._sync_hot_reload_snapshot()
        if sequence_name != self._cur_sequence:
            self.reset_sequence_state()
            self._cur_sequence = sequence_name

        h, w = frame_bgr.shape[:2]
        t_fus0 = time.perf_counter()
        dt_frame = 0.1 if self._prev_timestamp is None else max(0.02, min(0.5, float(timestamp_s) - float(self._prev_timestamp)))
        self._prev_timestamp = float(timestamp_s)

        # Make shallow per-object copies so caller dicts are not unexpectedly mutated
        objs_work = [dict(o) for o in objects_3d]

        clothoid_out = self.clothoid_engine.update(
            frame_bgr, depth_map, objects_3d=objs_work, dt=dt_frame, depth_already_calibrated=False
        )
        kin = clothoid_out.kinematics
        is_stat = bool(kin.is_stationary)

        # Online Auto-FOE Camera Calibrator (`auto_calibrate_horizon` or interactive calibration session)
        foe_x_cur = float(adas_cfg["camera"]["c_u_px"])
        horizon_y_cur = float(adas_cfg["camera"]["c_v_effective_px"])
        calib_conf = float(ycfg["mounting_extrinsics"].get("calibration_confidence_pct", 100.0))
        if self._foe_interactive_active or self.clothoid_engine.cfg.auto_calibrate_horizon:
            foe_x_cur, horizon_y_cur, calib_conf = self.foe_calibrator.update_from_flow(
                self.clothoid_engine.vo.last_bg_pts0,
                self.clothoid_engine.vo.last_bg_pts1,
                v_ego_mps=kin.v_ego_mps,
                omega_rad_s=kin.omega_rad_s,
            )
            adas_cfg["camera"]["c_v_effective_px"] = horizon_y_cur
            if self._foe_interactive_active and calib_conf >= 100.0:
                self._foe_interactive_active = False
                self.config_manager.update_values(
                    {
                        "mounting_extrinsics": {
                            "horizon_y_px": round(horizon_y_cur, 2),
                            "calibrated_foe_x_px": round(foe_x_cur, 2),
                            "calibration_confidence_pct": 100.0,
                        }
                    }
                )

        ego_motion = {
            "state": "STATIONARY" if is_stat else "MOVING",
            "is_stationary": is_stat,
            "static_flow_px": getattr(kin, "flow_med_px", None),
            "static_depth_delta_m": getattr(kin, "depth_delta_m", None),
            "omega_rad_s": kin.omega_rad_s,
            "alpha_yaw_rad_s2": kin.alpha_yaw_rad_s2,
            "v_ego_mps": kin.v_ego_mps,
            "kappa_ego": kin.kappa_0,
            "tracked_bg_pts": kin.n_inliers,
        }

        if is_stat and self._prev_road_geom is not None:
            road_geom = self._prev_road_geom
        else:
            road_geom = self.road_analyzer.analyze(
                depth_map, objs_work, adas_cfg, img_w=w, img_h=h, omega_rad_s=kin.omega_rad_s, dt=dt_frame
            )
            self._prev_road_geom = road_geom
        filtered_dict = self.road_analyzer.filter_raw_lanes_with_3d(raw_lanes_dict, road_geom)

        if is_stat and (self.prev_lane1_norm is not None or self.prev_lane2_norm is not None):
            v_l1, v_l2 = self.prev_lane1_norm, self.prev_lane2_norm
            w_road_m = self.width_estimator.active_width_m
        else:
            raw_l1, raw_l2 = select_best_ego_lanes_from_dict(filtered_dict, adas_cfg, img_w=w, img_h=h)
            c_l1, _ = clean_and_filter_physical_lane(raw_l1, img_w=w, img_h=h, prev_pts=self.prev_lane1_norm, alpha_temporal=0.45)
            c_l2, _ = clean_and_filter_physical_lane(raw_l2, img_w=w, img_h=h, prev_pts=self.prev_lane2_norm, alpha_temporal=0.45)
            v_l1, v_l2, w_road_m = self.width_estimator.update(c_l1, c_l2, adas_cfg, img_w=w, img_h=h)
            self.prev_lane1_norm, self.prev_lane2_norm = v_l1, v_l2

        is_inter = road_geom["is_intersection_open"] and (v_l1 is None or v_l2 is None)
        st_d = self._corridor_state if isinstance(self._corridor_state, dict) else {}
        has_any_l = bool(st_d.get("has_valid_lane", False))
        k_vl2_prior = float(st_d.get("k_lanes", 0.0)) if has_any_l else (kin.kappa_0 if abs(kin.omega_rad_s) >= 0.22 else 0.0)
        c1_vl2_prior = float(st_d.get("c1_lanes", 0.0)) if has_any_l else float(st_d.get("c1_ema", 0.0))
        curve_for_vl2 = {
            "kappa_ema": k_vl2_prior,
            "heading_ema": c1_vl2_prior,
            "radius_m": min(2000.0, 1.0 / max(abs(k_vl2_prior), 1e-4)),
            "turn_dir": "LEFT" if k_vl2_prior < -0.006 else ("RIGHT" if k_vl2_prior > 0.006 else "STRAIGHT"),
        }
        right_parked_cnt = sum(
            1
            for o in objs_work
            if (bool(o.get("is_vehicle", False)) or str(o.get("class", o.get("class_name", ""))).lower() in {"car", "truck", "bus", "van"})
            and 1.05 <= float(o.get("lateral_x_m", 0.0)) <= 4.30
            and 4.5 <= float(o.get("distance_m", 99.0)) <= 26.0
        )
        is_inter_for_vl2 = is_inter and not (
            float(road_geom.get("free_space_width_m", 0.0)) < 13.8 and abs(kin.omega_rad_s) < 0.08 and right_parked_cnt >= 2
        )
        vl2_info, self._vl2_state = build_virtual_lane2_from_depth(
            v_l2,
            road_geom,
            adas_cfg,
            objects_3d=objs_work,
            curvature_info=curve_for_vl2,
            prev_vl2_state=self._vl2_state,
            is_intersection_open=is_inter_for_vl2,
            is_stationary=is_stat,
            img_w=w,
            img_h=h,
            min_clear_pts=35,
            omega_rad_s=kin.omega_rad_s,
        )

        five_lane, self._corridor_state = build_clothoid_five_lane_system(
            v_l1,
            v_l2,
            w_road_m,
            self.ldw_history_queue,
            clothoid_out=clothoid_out,
            planner_engine=self.clothoid_engine.planner,
            depth_map=depth_map,
            adas_cfg=adas_cfg,
            road_geom=road_geom,
            objects_3d=objs_work,
            vl2_info=vl2_info,
            is_intersection_open=is_inter,
            depth_already_calibrated=False,
            prev_locked_five_lane=self._locked_five_lane,
            prev_c1_lane_ema=self._corridor_state,
            corridor_smoother=self.corridor_smoother,
            dt=dt_frame,
            img_w=w,
            img_h=h,
        )
        if not is_stat:
            self._locked_five_lane = dict(five_lane)

        cp = five_lane.get("corridor_params", {})
        eff_k = float(cp.get("kappa_m_inv", kin.kappa_0))
        eff_r = min(2000.0, 1.0 / max(abs(eff_k), 1e-4)) if abs(eff_k) >= 0.004 else 2000.0
        eff_dir = "LEFT" if eff_k < -0.004 else ("RIGHT" if eff_k > 0.004 else "STRAIGHT")
        curve_info = {
            "kappa_ema": round(eff_k, 6),
            "heading_ema": round(float(cp.get("c1_rad", 0.0)), 4),
            "radius_m": round(eff_r, 1),
            "turn_dir": eff_dir,
            "steering_phase": kin.steering_phase if eff_dir != "STRAIGHT" else "STRAIGHT",
            "s_exit_m": kin.s_exit_m if eff_dir != "STRAIGHT" else None,
        }

        # ISO 17361 FPS-invariant LDW persistence & VL2 synchronization
        ldw_dict = five_lane["ldw"]
        d_curr = float(ldw_dict["lateral_offset_meters"])
        if (self._prev_d_stable * d_curr < 0.0) and abs(d_curr - self._prev_d_stable) > 1.0:
            self.ldw_history_queue.clear()
            self._ldw_persist_s = 0.0
            ldw_dict["alert"] = False
            ldw_dict["status"] = "SAFE"
        self._prev_d_stable = d_curr

        has_both_phys = (v_l1 is not None) and (v_l2 is not None and len(v_l2) >= 35)
        has_vl2_active = len(five_lane.get("virtual_lane2_px", [])) >= 2
        vl2_enc = bool(five_lane.get("vl2_encroachment", False))
        is_sharp_turn_maneuver = (not vl2_enc) and (abs(kin.omega_rad_s) >= 0.28)
        is_unmonitored_narrow = (
            (not has_both_phys)
            and (not has_vl2_active)
            and (five_lane.get("is_narrow_street", False) or float(road_geom.get("free_space_width_m", 3.5)) < 4.5)
        )
        if is_stat or is_sharp_turn_maneuver or is_unmonitored_narrow or ldw_dict["status"] == "STANDBY":
            self._ldw_persist_s = 0.0
            ldw_dict["alert"] = False
            ldw_dict["status"] = "STANDBY"
            five_lane["vl2_encroachment"] = False
        elif ldw_dict["alert"] and (vl2_enc or float(five_lane.get("lane_span_max", 0.0)) >= 0.14):
            self._ldw_persist_s += dt_frame
            req_s = (
                float(adas_cfg["ldw"].get("vl2_persist_time_s", 0.30))
                if vl2_enc
                else float(adas_cfg["ldw"].get("persist_time_s", 0.40))
            )
            if self._ldw_persist_s < (req_s - 1e-6):
                ldw_dict["alert"] = False
                ldw_dict["status"] = "SAFE"
                five_lane["vl2_encroachment"] = False
        else:
            self._ldw_persist_s = 0.0
            five_lane["vl2_encroachment"] = False
            if ldw_dict["alert"]:
                ldw_dict["alert"] = False
                ldw_dict["status"] = "SAFE"

        # Strict Ego-Corridor Gating & ISO 15623 FCW Lead Selection
        lane_l_px = five_lane["lane_l_px"]
        lane_r_px = five_lane["lane_r_px"]
        ego_objects: List[Dict[str, Any]] = []
        new_lat: Dict[Any, float] = {}
        for obj in objs_work:
            in_ego = check_strict_ego_corridor_gating(
                obj,
                lane_l_px,
                lane_r_px,
                adas_cfg,
                five_lane=five_lane,
                curve_info=curve_info,
                ego_motion=ego_motion,
                prev_obj_lat_map=self._prev_obj_lat_map,
                dt=dt_frame,
            )
            obj["in_ego_lane"] = bool(in_ego)
            if obj.get("track_id") is not None and obj.get("lateral_x_m") is not None:
                new_lat[obj["track_id"]] = float(obj["lateral_x_m"])
            if in_ego:
                ego_objects.append(obj)
        self._prev_obj_lat_map = new_lat

        lead_ego = min(ego_objects, key=lambda o: float(o["distance_m"])) if ego_objects else None
        fcw_rec = FCWStatusRecord(
            alert=bool(lead_ego is not None and lead_ego["risk_level"] in {"CAUTION", "CRITICAL_BRAKE"}),
            risk_level=str(lead_ego["risk_level"]) if lead_ego is not None else "SAFE",
            lead_track_id=int(lead_ego["track_id"]) if lead_ego is not None else None,
            lead_distance_m=float(lead_ego["distance_m"]) if lead_ego is not None else None,
            lead_ttc_s=float(lead_ego["ttc_s"]) if (lead_ego is not None and lead_ego.get("ttc_s") is not None) else None,
        )

        dt_fus = (time.perf_counter() - t_fus0) * 1000.0
        tm_in = ai_timings_ms or {}
        det_ms = float(tm_in.get("det", 0.0))
        byt_ms = float(tm_in.get("byt", 0.0))
        dep_ms = float(tm_in.get("dep", 0.0))
        ttc_ms = float(tm_in.get("ttc", 0.0))
        lan_ms = float(tm_in.get("lan", 0.0))
        tot_ai_ms = det_ms + byt_ms + dep_ms + ttc_ms + lan_ms + dt_fus
        vram_used, vram_tot = get_cuda_vram_usage_mb()

        obj_records = [
            Object3DRecord(
                track_id=int(o.get("track_id", 0)),
                class_id=int(o.get("class_id", -1)),
                class_name=str(o.get("class", "unknown")),
                bbox=[float(v) for v in o["bbox"]],
                confidence=float(o.get("confidence", 1.0)),
                distance_m=float(o.get("distance_m", 99.0)),
                lateral_x_m=float(o.get("lateral_x_m", 0.0)),
                relative_speed_mps=float(o.get("relative_speed_mps", 0.0)),
                ttc_s=float(o["ttc_s"]) if o.get("ttc_s") is not None else None,
                looming_ttc_s=float(o["looming_ttc_s"]) if o.get("looming_ttc_s") is not None else None,
                is_coasting=bool(o.get("is_coasting", False)),
                in_ego_lane=bool(o.get("in_ego_lane", False)),
                is_vehicle=bool(o.get("is_vehicle", False)),
                is_collision_target=bool(o.get("is_collision_target", True)),
                risk_level=str(o.get("risk_level", "SAFE")),
                alert_code=o.get("alert_code"),
            )
            for o in objs_work
        ]

        five_lane_rec = FiveLaneRecord(
            lane1_px=five_lane["lane1_px"],
            lane2_px=five_lane["lane2_px"],
            virtual_lane2_px=five_lane["virtual_lane2_px"],
            vl2_encroachment=bool(five_lane["vl2_encroachment"]),
            lane_c_px=five_lane["lane_c_px"],
            lane_l_px=five_lane["lane_l_px"],
            lane_r_px=five_lane["lane_r_px"],
            center_bev_m=five_lane["center_bev_m"],
            kinematic_bev_m=five_lane["kinematic_bev_m"],
            is_narrow_street=bool(five_lane["is_narrow_street"]),
            is_intersection_open=bool(five_lane["is_intersection_open"]),
            w_road_m=float(five_lane["w_road_m"]),
            lane_span_max=float(five_lane["lane_span_max"]),
            corridor_params=CorridorParamsRecord(
                c0_m=float(cp.get("c0_m", 0.0)),
                c1_rad=float(cp.get("c1_rad", 0.0)),
                kappa_m_inv=float(cp.get("kappa_m_inv", 0.0)),
                gamma_m_inv=float(cp.get("gamma_m_inv", 0.0)),
                r_min_m=float(cp.get("r_min_m", 6.0)),
            ),
            ldw=LDWStatusRecord(
                lateral_offset_meters=float(ldw_dict["lateral_offset_meters"]),
                alert=bool(ldw_dict["alert"]),
                status=str(ldw_dict["status"]),
            ),
        )

        road_ctx_rec = RoadContextRecord(
            free_space_width_m=float(road_geom["free_space_width_m"]),
            is_intersection_open=bool(five_lane["is_intersection_open"]),
            is_narrow_street=bool(five_lane["is_narrow_street"]),
            ego_motion_state=ego_motion["state"],
            is_ego_stationary=is_stat,
            static_flow_px=ego_motion["static_flow_px"],
            static_depth_delta_m=ego_motion["static_depth_delta_m"],
            omega_rad_s=float(kin.omega_rad_s),
            alpha_yaw_rad_s2=float(kin.alpha_yaw_rad_s2),
            v_ego_mps=float(kin.v_ego_mps),
            kappa_ego=float(kin.kappa_0),
            curve_radius_m=float(curve_info["radius_m"]),
            curve_turn_dir=str(curve_info["turn_dir"]),
            kin_turn_dir=str(kin.turn_dir),
            steering_phase=str(curve_info["steering_phase"]),
            s_exit_m=curve_info["s_exit_m"],
            horizon_y_px=float(horizon_y_cur),
            foe_x_px=float(foe_x_cur),
            calib_confidence_pct=float(calib_conf),
            clearance_ratio=float(clothoid_out.corridor_check.clearance_ratio),
            valid_corridor_slices=int(clothoid_out.corridor_check.valid_slices),
        )

        active_be_str = f"{self.active_backends['det']}|{self.active_backends['depth']}|{self.active_backends['lane']}"
        fps_nom = float(adas_cfg["image"].get("fps_nominal", 10.0))
        return FramePerceptionResult(
            sequence=str(sequence_name),
            frame_idx=int(frame_idx),
            frame_id=frame_id_str or f"{sequence_name}_{int(frame_idx):06d}",
            timestamp_s=float(timestamp_s),
            dt_s=round(float(dt_frame), 4),
            active_backend=active_be_str,
            frame_bgr=frame_bgr,
            objects_3d=obj_records,
            raw_lanes_dict=raw_lanes_dict,
            five_lane=five_lane_rec,
            fcw=fcw_rec,
            ldw=five_lane_rec.ldw,
            road_context=road_ctx_rec,
            timing_ms=TimingBreakdownRecord(
                det=round(det_ms, 3),
                byt=round(byt_ms, 3),
                dep=round(dep_ms, 3),
                ttc=round(ttc_ms, 3),
                lan=round(lan_ms, 3),
                fus=round(dt_fus, 3),
                vo_cpu=round(float(clothoid_out.cpu_time_ms), 3),
                total_ai=round(tot_ai_ms, 3),
            ),
            hardware_telemetry=HardwareTelemetryRecord(
                gpu_vram_mb=vram_used,
                gpu_vram_total_mb=vram_tot,
                source_fps=fps_nom,
            ),
        )


__all__ = [
    "ADASPerceptionPipeline",
    "DepthTTCExtractor",
    "remap_cropped_depth_to_full_frame",
]
