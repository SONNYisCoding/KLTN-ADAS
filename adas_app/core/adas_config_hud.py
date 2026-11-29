#!/usr/bin/env python3
"""
Unified ADAS YAML Configuration Manager, Online FOE Camera Calibrator & Configurable Multi-Mode HUD Renderer
=============================================================================================================
Shared production-ready module used identically across:
  1. Master Integrated Pipeline Benchmark (CASE_1..4)
  2. Offline 834-Frame Verification Harness
  3. Cross-Platform Real-Time ADAS Application (Windows x64 & NVIDIA Jetson Linux aarch64)
"""

from __future__ import annotations

import copy
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np

try:
    import yaml as _pyyaml
except ImportError:
    _pyyaml = None


DEFAULT_ADAS_YAML: Dict[str, Any] = {
    "schema_version": "1.0.0",
    "profile_name": "kitti_p2_calibrated",
    "camera_hardware": {
        "img_w": 1242,
        "img_h": 375,
        "fps_nominal": 10.0,
        "f_u_px": 721.5377,
        "f_v_px": 721.5377,
        "c_u_px": 609.5593,
        "c_v_px": 172.8540,
        "depth_focal_ref_px": 721.5377,
        "dist_coeffs": [0.0, 0.0, 0.0, 0.0, 0.0],
    },
    "mounting_extrinsics": {
        "h_cam_m": 1.65,
        "x_cam_to_ego_m": 0.0622,
        "horizon_y_px": 172.8540,
        "sky_cutoff_y_px": 150,
        "ground_horizon_cutoff_y_px": 215.0,
        "hood_cutoff_y_px": 375,
        "auto_calibrate_horizon": False,
        "calibrated_foe_x_px": 609.5593,
        "calibration_confidence_pct": 100.0,
        "lidar_alpha": 0.997823,
        "lidar_beta": 0.059170,
    },
    "vehicle_kinematics": {
        "vehicle_width_m": 1.82,
        "min_side_margin_m": 0.19,
        "safe_clearance_m": 0.45,
        "obs_surface_buffer_m": 0.25,
        "standard_lane_width_m": 3.50,
        "min_valid_lane_width_m": 2.20,
        "max_valid_lane_width_m": 3.75,
        "min_turn_radius_m": 6.0,
        "max_accel_mps2": 6.0,
        "max_dx18_rate_mps": 11.80,
    },
    "safety_iso_thresholds": {
        "fcw_ttc_caution_s": 2.70,
        "fcw_ttc_critical_s": 1.60,
        "fcw_closing_speed_mps": -0.50,
        "ldw_offset_thresh_m": 0.70,
        "ldw_persist_time_s": 0.40,
        "vl2_persist_time_s": 0.30,
        "stationary_confirm_time_s": 0.30,
        "turn_entry_persist_time_s": 0.30,
        "track_ttl_seconds": 3.00,
        "obstacle_mask_max_z_m": 35.0,
        "curb_elevation_thresh_m": 0.14,
        "intersection_width_thresh_m": 12.0,
        "lead_guide_min_z_m": 5.0,
        "lead_guide_max_z_m": 45.0,
        "profile_gpu_sync": True,
    },
    "hud_display": {
        "language": "en",
        "preset_mode": "ENGINEERING_FULL",
        "layers": {
            "show_physical_lane_1": True,
            "show_physical_lane_2": True,
            "show_virtual_lane_2": True,
            "show_ego_corridor_fill": True,
            "show_ego_corridor_borders": True,
            "show_clothoid_centerline": True,
            "bbox_mode": "ALL_OBJECTS",
            "show_object_distance_ttc": True,
            "show_in_lane_objects_dist": True,
            "show_out_of_lane_objects_dist": True,
            "show_right_target_stack": True,
            "target_stack_max_rows": 8,
            "target_stack_sort_mode": "PIN_LEAD_THEN_NEAR_TO_FAR",
            "target_stack_fadeout_s": 0.60,
            "target_stack_swap_hysteresis_m": 0.50,
            "show_top_telemetry_banner": True,
            "show_kinematics_overlay": True,
            "show_iso_warning_badges": True,
            "show_calibration_guides": False,
            "enable_audio_alerts": True,
        },
    },
    "inference_acceleration": {
        "backend_priority": ["tensorrt", "onnx_cuda", "onnx_directml", "pytorch_fp16"],
        "precision_mode": "fp16_mixed",
        "trt_workspace_mb": 1024,
        "trt_max_gemm_out_dim": 32768,
        "ort_conv_algo_search": "HEURISTIC",
        "onnx_export_dir": "exported_onnx",
        "engine_cache_dir": "engine_cache",
        "enable_single_upload_gpu": True,
        "enable_cpu_gpu_overlap": True,
        "use_standalone_bytetrack": True,
        "warmup_iterations": 10,
        "depth_top_crop_y_px": 0,
        "strict_depth_parity_check": True,
        "depth_parity_mae_thresh_m": 0.04,
        "depth_parity_p99_thresh_m": 0.15,
        "enable_speed_gate": True,
    },
}


HUD_PRESET_TABLE: Dict[str, Dict[str, Any]] = {
    "DRIVER_MINIMAL": {
        "show_physical_lane_1": False,
        "show_physical_lane_2": False,
        "show_virtual_lane_2": False,
        "show_ego_corridor_fill": True,
        "show_ego_corridor_borders": True,
        "show_clothoid_centerline": True,
        "bbox_mode": "IN_PATH_ONLY",
        "show_object_distance_ttc": True,
        "show_in_lane_objects_dist": True,
        "show_out_of_lane_objects_dist": False,
        "show_right_target_stack": True,
        "show_top_telemetry_banner": False,
        "show_kinematics_overlay": False,
        "show_iso_warning_badges": True,
        "show_calibration_guides": False,
        "enable_audio_alerts": True,
    },
    "ADAS_STANDARD": {
        "show_physical_lane_1": True,
        "show_physical_lane_2": True,
        "show_virtual_lane_2": True,
        "show_ego_corridor_fill": True,
        "show_ego_corridor_borders": True,
        "show_clothoid_centerline": True,
        "bbox_mode": "IN_PATH_ONLY",
        "show_object_distance_ttc": True,
        "show_in_lane_objects_dist": True,
        "show_out_of_lane_objects_dist": False,
        "show_right_target_stack": True,
        "show_top_telemetry_banner": False,
        "show_kinematics_overlay": True,
        "show_iso_warning_badges": True,
        "show_calibration_guides": False,
        "enable_audio_alerts": True,
    },
    "ENGINEERING_FULL": {
        "show_physical_lane_1": True,
        "show_physical_lane_2": True,
        "show_virtual_lane_2": True,
        "show_ego_corridor_fill": True,
        "show_ego_corridor_borders": True,
        "show_clothoid_centerline": True,
        "bbox_mode": "ALL_OBJECTS",
        "show_object_distance_ttc": True,
        "show_in_lane_objects_dist": True,
        "show_out_of_lane_objects_dist": True,
        "show_right_target_stack": True,
        "show_top_telemetry_banner": True,
        "show_kinematics_overlay": True,
        "show_iso_warning_badges": True,
        "show_calibration_guides": False,
        "enable_audio_alerts": True,
    },
}


def _deep_merge(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    out = copy.deepcopy(base)
    for k, v in (override or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _deep_merge(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out


def load_adas_yaml(yaml_path: Optional[Path] = None) -> Dict[str, Any]:
    """Load 5-block ADAS YAML configuration merged safely over defaults."""
    if yaml_path is None or not Path(yaml_path).is_file():
        return copy.deepcopy(DEFAULT_ADAS_YAML)
    raw_text = Path(yaml_path).read_text(encoding="utf-8")
    if _pyyaml is not None:
        loaded = _pyyaml.safe_load(raw_text) or {}
        return _deep_merge(DEFAULT_ADAS_YAML, loaded)
    return copy.deepcopy(DEFAULT_ADAS_YAML)


def save_adas_yaml(cfg_dict: Dict[str, Any], yaml_path: Path) -> None:
    """Atomically save 5-block ADAS configuration back to .yaml (for Calibration & Display Dashboards)."""
    target = Path(yaml_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = target.with_suffix(".yaml.tmp")
    if _pyyaml is not None:
        text = _pyyaml.safe_dump(cfg_dict, sort_keys=False, allow_unicode=True, default_flow_style=False)
    else:
        import json
        text = json.dumps(cfg_dict, indent=2, ensure_ascii=False)
    tmp_path.write_text(text, encoding="utf-8")
    tmp_path.replace(target)


def yaml_to_adas_config_bridge(ycfg: Dict[str, Any]) -> Dict[str, Any]:
    """Map 5-block YAML schema to legacy ADAS_CONFIG dictionary with unified P2 horizon_y_px."""
    chw = ycfg["camera_hardware"]
    ext = ycfg["mounting_extrinsics"]
    veh = ycfg["vehicle_kinematics"]
    saf = ycfg["safety_iso_thresholds"]
    horizon_y = float(ext.get("horizon_y_px", chw["c_v_px"]))
    return {
        "camera": {
            "f_u_px": float(chw["f_u_px"]),
            "f_v_px": float(chw["f_v_px"]),
            "c_u_px": float(chw["c_u_px"]),
            "c_v_px": float(chw["c_v_px"]),
            "c_v_effective_px": horizon_y,
            "h_cam_m": float(ext["h_cam_m"]),
            "x_cam_to_ego_m": float(ext.get("x_cam_to_ego_m", 0.0622)),
            "depth_focal_ref_px": float(chw.get("depth_focal_ref_px", chw["f_u_px"])),
            "dist_coeffs": list(chw.get("dist_coeffs", [0.0, 0.0, 0.0, 0.0, 0.0])),
        },
        "image": {
            "raw_width": int(chw["img_w"]),
            "raw_height": int(chw["img_h"]),
            "fps_nominal": float(chw.get("fps_nominal", 10.0)),
            "crop_top_y_px": int(ext.get("sky_cutoff_y_px", 150)),
            "ground_horizon_cutoff_y_px": float(ext.get("ground_horizon_cutoff_y_px", 215.0)),
            "hood_cutoff_y_px": int(ext.get("hood_cutoff_y_px", chw["img_h"])),
        },
        "vehicle": {
            "vehicle_width_m": float(veh["vehicle_width_m"]),
            "safe_clearance_m": float(veh["safe_clearance_m"]),
            "min_side_margin_m": float(veh["min_side_margin_m"]),
            "obs_surface_buffer_m": float(veh["obs_surface_buffer_m"]),
            "min_turn_radius_m": float(veh.get("min_turn_radius_m", 6.0)),
            "max_dx18_rate_mps": float(veh.get("max_dx18_rate_mps", 11.80)),
        },
        "infrastructure": {
            "standard_lane_width_m": float(veh["standard_lane_width_m"]),
            "min_valid_lane_width_m": float(veh["min_valid_lane_width_m"]),
            "max_valid_lane_width_m": float(veh["max_valid_lane_width_m"]),
        },
        "tracking": {
            "imgsz": 640,
            "conf": 0.25,
            "iou": 0.45,
            "bytetrack_low_thresh": 0.30,
        },
        "depth_calibration": {
            "lidar_alpha": float(ext["lidar_alpha"]),
            "lidar_beta": float(ext["lidar_beta"]),
            "roi_inset_x": 0.20,
            "roi_inset_top": 0.10,
            "roi_inset_bottom": 0.25,
            "max_accel_mps2": float(veh["max_accel_mps2"]),
            "max_coast_frames": 3,
            "closing_speed_thresh_mps": float(saf["fcw_closing_speed_mps"]),
            "track_ttl_seconds": float(saf.get("track_ttl_seconds", 3.0)),
        },
        "synergy": {
            "obstacle_mask_max_z_m": float(saf["obstacle_mask_max_z_m"]),
            "curb_elevation_thresh_m": float(saf["curb_elevation_thresh_m"]),
            "intersection_width_thresh_m": float(saf["intersection_width_thresh_m"]),
            "lead_guide_min_z_m": float(saf.get("lead_guide_min_z_m", 5.0)),
            "lead_guide_max_z_m": float(saf.get("lead_guide_max_z_m", 45.0)),
            "profile_gpu_sync": bool(saf.get("profile_gpu_sync", True)),
        },
        "ldw": {
            "alert_offset_m": float(saf["ldw_offset_thresh_m"]),
            "persist_time_s": float(saf.get("ldw_persist_time_s", 0.40)),
            "vl2_persist_time_s": float(saf.get("vl2_persist_time_s", 0.30)),
            "tlc_alert_s": 1.20,
        },
        "fcw": {
            "alert_ttc_s": float(saf.get("fcw_ttc_caution_s", 2.70)),
            "critical_ttc_s": float(saf.get("fcw_ttc_critical_s", 1.60)),
        },
        "acceleration": copy.deepcopy(ycfg.get("inference_acceleration", {})),
        "hud_display": copy.deepcopy(ycfg["hud_display"]),
    }


class OnlineCameraCalibrator:
    """Online Focus-of-Expansion (FOE) Camera Horizon & Yaw Auto-Calibrator (inspired by openpilot calibrationd).
    Passively estimates true optical vanishing point (foe_x_px, horizon_y_px) from static optical flow rays
    during straight-ahead driving (|omega| <= 0.025 rad/s, v_ego >= 3.5 m/s) in < 0.02ms/frame.
    """

    def __init__(
        self,
        init_foe_x_px: float = 609.5593,
        init_horizon_y_px: float = 172.8540,
        img_w: int = 1242,
        img_h: int = 375,
        target_samples: int = 45,
    ):
        self.init_foe_x_px = float(init_foe_x_px)
        self.init_horizon_y_px = float(init_horizon_y_px)
        self.foe_x_px = float(init_foe_x_px)
        self.horizon_y_px = float(init_horizon_y_px)
        self.img_w = int(img_w)
        self.img_h = int(img_h)
        self.target_samples = max(10, int(target_samples))
        self._buf_u: List[float] = []
        self._buf_v: List[float] = []

    def reset(self) -> None:
        self._buf_u.clear()
        self._buf_v.clear()
        self.foe_x_px = self.init_foe_x_px
        self.horizon_y_px = self.init_horizon_y_px

    @property
    def confidence_pct(self) -> float:
        return round(min(100.0, 100.0 * len(self._buf_v) / float(self.target_samples)), 1)

    def update_from_flow(
        self,
        pts0: np.ndarray,
        pts1: np.ndarray,
        v_ego_mps: float,
        omega_rad_s: float,
    ) -> Tuple[float, float, float]:
        """Update FOE estimate from full-resolution static feature pairs (N, 2) when driving straight."""
        if v_ego_mps < 3.5 or abs(omega_rad_s) > 0.025 or len(pts0) < 12:
            return self.foe_x_px, self.horizon_y_px, self.confidence_pct

        du = pts1[:, 0] - pts0[:, 0]
        dv = pts1[:, 1] - pts0[:, 1]
        mag = np.hypot(du, dv)
        # Keep well-conditioned radial expansion rays away from degenerate horizontal/vertical axes
        valid = (mag >= 2.2) & (np.abs(du) >= 0.4) & (np.abs(dv) >= 0.25)
        if int(np.count_nonzero(valid)) < 10:
            return self.foe_x_px, self.horizon_y_px, self.confidence_pct

        um = 0.5 * (pts0[valid, 0] + pts1[valid, 0])
        vm = 0.5 * (pts0[valid, 1] + pts1[valid, 1])
        du_v = du[valid]
        dv_v = dv[valid]
        w_r = np.clip(mag[valid], 2.0, 25.0)

        # Exact radial FOE constraint: dv_i * u_0 - du_i * v_0 = dv_i * um_i - du_i * vm_i
        A = np.column_stack([dv_v, -du_v])
        b = dv_v * um - du_v * vm
        try:
            sol = np.linalg.solve((A * w_r[:, None]).T @ A + np.eye(2) * 1e-3, (A * w_r[:, None]).T @ b)
            for _ in range(2):
                res = np.abs(b - A @ sol)
                dlt = max(2.0, 1.4 * float(np.median(res)))
                w_h = w_r * np.where(res <= dlt, 1.0, dlt / np.maximum(res, 1e-6))
                sol = np.linalg.solve((A * w_h[:, None]).T @ A + np.eye(2) * 1e-3, (A * w_h[:, None]).T @ b)
            u_est, v_est = float(sol[0]), float(sol[1])
            if (0.20 * self.img_w) <= u_est <= (0.80 * self.img_w) and (0.15 * self.img_h) <= v_est <= (0.72 * self.img_h):
                self._buf_u.append(u_est)
                self._buf_v.append(v_est)
                if len(self._buf_u) > 120:
                    self._buf_u.pop(0)
                    self._buf_v.pop(0)
                if len(self._buf_v) >= 5:
                    self.foe_x_px = float(np.median(self._buf_u))
                    self.horizon_y_px = float(np.median(self._buf_v))
        except np.linalg.LinAlgError:
            pass

        return self.foe_x_px, self.horizon_y_px, self.confidence_pct

    def commit_to_yaml(self, ycfg: Dict[str, Any], yaml_path: Optional[Path] = None) -> Dict[str, Any]:
        """Persist calibrated FOE & horizon_y_px into the YAML config dictionary (and disk if path given)."""
        ycfg["mounting_extrinsics"]["horizon_y_px"] = round(self.horizon_y_px, 2)
        ycfg["mounting_extrinsics"]["calibrated_foe_x_px"] = round(self.foe_x_px, 2)
        ycfg["mounting_extrinsics"]["calibration_confidence_pct"] = self.confidence_pct
        if yaml_path is not None:
            save_adas_yaml(ycfg, yaml_path)
        return ycfg


class ConfigurableHUDRenderer:
    """Decoupled Multi-Preset & Custom Layer ADAS HUD Renderer.
    Supports 4 presets (DRIVER_MINIMAL, ADAS_STANDARD, ENGINEERING_FULL, CUSTOM)
    and real-time individual layer toggles controlled by Dashboard / adas_config.yaml.
    """

    def __init__(self, hud_cfg: Optional[Dict[str, Any]] = None, ext_cfg: Optional[Dict[str, Any]] = None):
        from adas_app.ui.target_stack_tracker import TargetStackTracker

        self.hud_cfg = copy.deepcopy(hud_cfg or DEFAULT_ADAS_YAML["hud_display"])
        self.ext_cfg = copy.deepcopy(ext_cfg or DEFAULT_ADAS_YAML["mounting_extrinsics"])
        self.target_stack = TargetStackTracker()
        self.last_stack_cards: List[Any] = []
        self.last_render_ms: float = 0.0

    def reset_state(self) -> None:
        self.target_stack.reset()
        self.last_stack_cards = []

    def update_configs(self, hud_cfg: Optional[Dict[str, Any]] = None, ext_cfg: Optional[Dict[str, Any]] = None) -> None:
        if hud_cfg is not None:
            self.hud_cfg = copy.deepcopy(hud_cfg)
        if ext_cfg is not None:
            self.ext_cfg = copy.deepcopy(ext_cfg)

    def set_preset(self, preset_mode: str) -> None:
        mode = str(preset_mode).upper()
        self.hud_cfg["preset_mode"] = mode
        if mode in HUD_PRESET_TABLE:
            self.hud_cfg["layers"] = copy.deepcopy(HUD_PRESET_TABLE[mode])

    def set_layer_toggle(self, layer_key: str, value: Any) -> None:
        self.hud_cfg["preset_mode"] = "CUSTOM"
        self.hud_cfg.setdefault("layers", {})[layer_key] = value

    def resolve_layers(self) -> Dict[str, Any]:
        mode = str(self.hud_cfg.get("preset_mode", "ENGINEERING_FULL")).upper()
        if mode in HUD_PRESET_TABLE:
            return HUD_PRESET_TABLE[mode]
        return _deep_merge(HUD_PRESET_TABLE["ENGINEERING_FULL"], self.hud_cfg.get("layers", {}))

    def render(
        self,
        frame_bgr: np.ndarray,
        rec: Dict[str, Any],
        active_case: str = "CASE_4",
        camera_reconnecting: bool = False,
    ) -> np.ndarray:
        from adas_app.ui.target_stack_tracker import classify_object_iso_style

        t_ui0 = time.perf_counter()
        canvas = frame_bgr.copy()
        h, w = canvas.shape[:2]
        layers = self.resolve_layers()

        fl = rec.get("five_lane", {})
        fcw = rec.get("fcw", {"alert": False, "risk_level": "SAFE", "lead_distance_m": None, "lead_ttc_s": None})
        ldw = rec.get("ldw", fl.get("ldw", {"alert": False, "status": "SAFE", "lateral_offset_meters": 0.0}))
        rctx = rec.get("road_context", {})
        tm = rec.get("timing_ms", {"det": 0.0, "byt": 0.0, "dep": 0.0, "ttc": 0.0, "lan": 0.0, "fus": 0.0, "total_ai": 10.0})
        vl2_enc_flag = bool(fl.get("vl2_encroachment", False))

        # 1. Ego Safety Corridor Fill & Borders
        pts_l = fl.get("lane_l_px", [])
        pts_r = fl.get("lane_r_px", [])
        if len(pts_l) >= 2 and len(pts_r) >= 2:
            if layers.get("show_ego_corridor_fill", True):
                overlay = canvas.copy()
                poly_pts = np.array(pts_l + pts_r[::-1], dtype=np.int32)
                fill_col = (0, 110, 220) if vl2_enc_flag else (0, 180, 100)
                cv2.fillPoly(overlay, [poly_pts], fill_col)
                cv2.addWeighted(overlay, 0.22, canvas, 0.78, 0, canvas)
            if layers.get("show_ego_corridor_borders", True):
                cv2.polylines(canvas, [np.array(pts_l, dtype=np.int32)], False, (255, 220, 0), 2, cv2.LINE_AA)
                col_lane_r = (0, 70, 255) if vl2_enc_flag else (255, 220, 0)
                cv2.polylines(canvas, [np.array(pts_r, dtype=np.int32)], False, col_lane_r, 3 if vl2_enc_flag else 2, cv2.LINE_AA)

        # 2. Physical Lanes (Lane 1 & Lane 2) + Virtual_Lane_2 + Clothoid Centerline
        if layers.get("show_physical_lane_1", True) and len(fl.get("lane1_px", [])) >= 2:
            cv2.polylines(canvas, [np.array(fl["lane1_px"], dtype=np.int32)], False, (0, 255, 0), 3, cv2.LINE_AA)
        if layers.get("show_physical_lane_2", True) and len(fl.get("lane2_px", [])) >= 2:
            cv2.polylines(canvas, [np.array(fl["lane2_px"], dtype=np.int32)], False, (0, 255, 255), 3, cv2.LINE_AA)
        if layers.get("show_virtual_lane_2", True) and len(fl.get("virtual_lane2_px", [])) >= 2:
            vl2_pts = np.array(fl["virtual_lane2_px"], dtype=np.int32)
            col_vl2 = (0, 50, 255) if vl2_enc_flag else (255, 0, 255)
            cv2.polylines(canvas, [vl2_pts], False, col_vl2, 3, cv2.LINE_AA)
            p_lbl = vl2_pts[min(len(vl2_pts) - 1, max(0, len(vl2_pts) // 2))]
            lx = int(np.clip(p_lbl[0] + 6, 8, w - 85))
            ly = int(np.clip(p_lbl[1], 72, h - 10))
            cv2.rectangle(canvas, (lx - 2, ly - 13), (lx + 68, ly + 3), (18, 22, 30), -1)
            cv2.putText(canvas, "VL2-WARN" if vl2_enc_flag else "VL2", (lx, ly - 1), cv2.FONT_HERSHEY_SIMPLEX, 0.40, col_vl2, 1, cv2.LINE_AA)
        if layers.get("show_clothoid_centerline", True) and len(fl.get("lane_c_px", [])) >= 2:
            lc_pts = fl["lane_c_px"]
            for k_c in range(0, len(lc_pts) - 1, 2):
                p1 = (int(round(lc_pts[k_c][0])), int(round(lc_pts[k_c][1])))
                p2 = (int(round(lc_pts[k_c + 1][0])), int(round(lc_pts[k_c + 1][1])))
                cv2.line(canvas, p1, p2, (255, 255, 255), 1, cv2.LINE_AA)

        # 3. 3D Object Bounding Boxes & Synchronized ISO Full-Card Pills (Section 5.4.1 & 5.4.2)
        bbox_mode = str(layers.get("bbox_mode", "ALL_OBJECTS")).upper()
        show_dist_ttc = bool(layers.get("show_object_distance_ttc", True))
        show_in_lane = bool(layers.get("show_in_lane_objects_dist", True))
        show_out_lane = bool(layers.get("show_out_of_lane_objects_dist", True))
        if bbox_mode != "OFF" and (show_in_lane or show_out_lane):
            label_queue: List[Tuple[int, int, str, Tuple[int, int, int], Tuple[int, int, int], float]] = []
            for obj in rec.get("objects_3d", []):
                in_ego = bool(obj.get("in_ego_lane", False))
                if in_ego and not show_in_lane:
                    continue
                if (not in_ego) and (not show_out_lane or bbox_mode == "IN_PATH_ONLY"):
                    continue
                x1, y1, x2, y2 = [int(v) for v in obj["bbox"]]
                r_lvl = str(obj.get("risk_level", "SAFE"))
                dist_m = float(obj.get("distance_m", 99.0))
                s_key, _, bg_bgr, _, fg_bgr, pill_alpha = classify_object_iso_style(in_ego, r_lvl, dist_m)
                box_bgr = (128, 222, 74) if s_key == "OUT_MID_FAR" else bg_bgr
                thickness = 3 if (in_ego and r_lvl == "CRITICAL_BRAKE") else (2 if in_ego else 1)
                cv2.rectangle(canvas, (x1, y1), (x2, y2), box_bgr, thickness)
                if show_dist_ttc:
                    if in_ego:
                        ttc_str = f" TTC:{obj['ttc_s']:.1f}s" if obj.get("ttc_s") is not None else ""
                        lbl = f"ID:{obj['track_id']} {obj.get('class', 'obj')} {dist_m:.1f}m{ttc_str} [EGO]"
                    else:
                        lbl = f"OUT #{obj['track_id']} {dist_m:.1f}m"
                    label_queue.append((x1, y1, lbl, bg_bgr, fg_bgr, pill_alpha))
            min_lbl_y = 64 if layers.get("show_top_telemetry_banner", True) else 24
            for x1, y1, lbl, bg_bgr, fg_bgr, pill_alpha in label_queue:
                (tw, th), _ = cv2.getTextSize(lbl, cv2.FONT_HERSHEY_SIMPLEX, 0.44, 1)
                ty = max(min_lbl_y, y1 - 4)
                px0 = max(0, x1)
                py0 = max(0, ty - th - 6)
                px1 = min(w - 1, x1 + tw + 8)
                py1 = min(h - 1, ty + 3)
                if px1 > px0 and py1 > py0:
                    # Pure borderless fill (alpha = 0.90 for dark [OUT] pills, >= 0.92 for ISO pills)
                    if pill_alpha < 0.98:
                        sub = canvas[py0:py1, px0:px1]
                        rect_fill = np.full_like(sub, bg_bgr)
                        cv2.addWeighted(rect_fill, pill_alpha, sub, 1.0 - pill_alpha, 0, sub)
                    else:
                        cv2.rectangle(canvas, (px0, py0), (px1, py1), bg_bgr, -1)
                cv2.putText(canvas, lbl, (px0 + 5, ty - 1), cv2.FONT_HERSHEY_SIMPLEX, 0.44, (10, 14, 20), 2, cv2.LINE_AA)
                cv2.putText(canvas, lbl, (px0 + 4, ty - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.44, fg_bgr, 1, cv2.LINE_AA)

        # 4. Calibration Overlay Guides (Horizon FOE line + Hood cutoff line)
        if layers.get("show_calibration_guides", False):
            hy = int(round(float(rctx.get("horizon_y_px", self.ext_cfg.get("horizon_y_px", 172.85)))))
            fx = int(round(float(rctx.get("foe_x_px", self.ext_cfg.get("calibrated_foe_x_px", w * 0.5)))))
            hood_y = int(round(float(self.ext_cfg.get("hood_cutoff_y_px", h))))
            conf_p = float(rctx.get("calib_confidence_pct", self.ext_cfg.get("calibration_confidence_pct", 100.0)))
            cv2.line(canvas, (0, hy), (w - 1, hy), (255, 255, 0), 1, cv2.LINE_AA)
            cv2.drawMarker(canvas, (fx, hy), (0, 255, 255), cv2.MARKER_CROSS, 18, 2)
            foe_lbl = f"FOE Horizon y={hy}px ({conf_p:.0f}%)"
            (ftw, fth), _ = cv2.getTextSize(foe_lbl, cv2.FONT_HERSHEY_SIMPLEX, 0.44, 1)
            fty = max(22, hy - 6)
            cv2.rectangle(canvas, (10, fty - fth - 4), (16 + ftw, fty + 3), (18, 22, 30), -1)
            cv2.putText(canvas, foe_lbl, (13, fty - 1), cv2.FONT_HERSHEY_SIMPLEX, 0.44, (0, 255, 255), 1, cv2.LINE_AA)
            if hood_y < h - 2:
                cv2.line(canvas, (0, hood_y), (w - 1, hood_y), (0, 140, 255), 1, cv2.LINE_AA)
                cv2.putText(canvas, f"Hood Mask y={hood_y}px", (12, hood_y - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 140, 255), 1, cv2.LINE_AA)

        # 5. Top Engineering Telemetry Banner vs Compact ADAS Kinematics Pill
        dt_ui_ms = (time.perf_counter() - t_ui0) * 1000.0
        v_kmh = float(rctx.get("v_ego_mps", 0.0) or 0.0) * 3.6
        r_m = float(rctx.get("curve_radius_m", 2000.0) or 2000.0)
        ph_str = str(rctx.get("steering_phase", rctx.get("curve_turn_dir", "STRAIGHT")))
        lead_d = fcw.get("lead_distance_m")
        lead_ttc = fcw.get("lead_ttc_s")
        lead_txt = f"{lead_d:.1f}m" if lead_d is not None else "N/A"
        ttc_txt = f"{lead_ttc:.1f}s" if lead_ttc is not None else "SAFE"

        if layers.get("show_top_telemetry_banner", True):
            total_ai = max(0.1, float(tm.get("total_ai", 10.0)))
            fps_cur = 1000.0 / total_ai
            cv2.rectangle(canvas, (0, 0), (w, 52), (18, 22, 30), -1)
            line1 = (
                f"MASTER ADAS [{active_case}] | Seq:{rec.get('sequence', '00')} | Frame:{int(rec.get('frame_idx', 0)):04d} | "
                f"AI E2E: {total_ai:.1f}ms ({fps_cur:.1f} FPS) | v:{v_kmh:.0f}km/h R:{r_m:.0f}m ({ph_str}) | FS:{float(rctx.get('free_space_width_m', 3.5)):.1f}m"
            )
            line2 = (
                f"Det:{tm.get('det', 0.0):.1f} | ByT:{tm.get('byt', 0.0):.1f} | Dep:{tm.get('dep', 0.0):.1f} | "
                f"TTC:{tm.get('ttc', 0.0):.2f} | Lan:{tm.get('lan', 0.0):.1f} | Fus:{tm.get('fus', 0.0):.2f}ms | UI:{dt_ui_ms:.1f}ms | "
                f"Lead:{lead_txt} TTC:{ttc_txt} | Offset:{float(ldw.get('lateral_offset_meters', 0.0)):+.2f}m"
            )
            cv2.putText(canvas, line1, (12, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.49, (255, 255, 255), 1, cv2.LINE_AA)
            cv2.putText(canvas, line2, (12, 42), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (180, 235, 255), 1, cv2.LINE_AA)
        elif layers.get("show_kinematics_overlay", False):
            cv2.rectangle(canvas, (10, 8), (535, 36), (18, 22, 30), -1)
            pill = f"v:{v_kmh:4.0f} km/h | Lead:{lead_txt} (TTC:{ttc_txt}) | R:{r_m:.0f}m {ph_str} | Off:{float(ldw.get('lateral_offset_meters', 0.0)):+.2f}m"
            cv2.putText(canvas, pill, (18, 27), cv2.FONT_HERSHEY_SIMPLEX, 0.46, (220, 245, 255), 1, cv2.LINE_AA)

        # 6. Unified Right-Side Column: Row 1 [FCW | LDW] + Rows 2..8 Target Distance Stack
        # All cards share identical width (rx0..rx1), height (28 px), vertical gap (3 px), and font scale (0.45).
        by0 = 56 if layers.get("show_top_telemetry_banner", True) else 8
        card_w = min(372, max(290, int(round(w * 0.295))))
        rx0 = max(8, w - card_w - 10)
        rx1 = w - 10
        card_h = 28
        card_gap = 3
        card_font_scale = 0.45
        card_text_y = 19
        card_pad_x = 9
        cur_y = by0

        if layers.get("show_iso_warning_badges", True):
            is_driver_min = str(self.hud_cfg.get("preset_mode", "")).upper() == "DRIVER_MINIMAL"
            has_any_alert = bool(fcw.get("alert", False) or ldw.get("alert", False) or fcw.get("risk_level") == "CRITICAL_BRAKE")
            if (not is_driver_min) or has_any_alert:
                badge_color = (
                    (38, 38, 220) if fcw.get("risk_level") == "CRITICAL_BRAKE"
                    else ((6, 119, 217) if has_any_alert else (61, 128, 21))
                )
                ctx_tag = " | INTER" if rctx.get("is_intersection_open") else (" | NARROW" if rctx.get("is_narrow_street") else "")
                vl2_tag = " | VL2" if (layers.get("show_virtual_lane_2", True) and len(fl.get("virtual_lane2_px", [])) >= 2) else ""
                fcw_lbl = str(fcw.get("risk_level", "SAFE"))
                ldw_lbl = str(ldw.get("status", "SAFE"))
                badge_text = f"FCW:{fcw_lbl} | LDW:{ldw_lbl}{ctx_tag}{vl2_tag}"
                (btw, _), _ = cv2.getTextSize(badge_text, cv2.FONT_HERSHEY_SIMPLEX, card_font_scale, 1)
                if btw > (rx1 - rx0 - 2 * card_pad_x):
                    fcw_short = fcw_lbl.replace("CRITICAL_BRAKE", "CRIT").replace("CAUTION", "CAUT")
                    ldw_short = ldw_lbl.replace("WARNING_LEFT", "WARN_L").replace("WARNING_RIGHT", "WARN_R")
                    badge_text = f"FCW:{fcw_short} | LDW:{ldw_short}{ctx_tag}{vl2_tag}"

                sub_b1 = canvas[cur_y : cur_y + card_h, rx0:rx1]
                if sub_b1.size > 0:
                    overlay_b1 = sub_b1.copy()
                    overlay_b1[:, :] = badge_color
                    cv2.putText(
                        overlay_b1,
                        badge_text,
                        (card_pad_x + 1, card_text_y + 1),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        card_font_scale,
                        (10, 14, 20),
                        2,
                        cv2.LINE_AA,
                    )
                    cv2.putText(
                        overlay_b1,
                        badge_text,
                        (card_pad_x, card_text_y),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        card_font_scale,
                        (255, 255, 255),
                        1,
                        cv2.LINE_AA,
                    )
                    cv2.addWeighted(overlay_b1, 0.93, sub_b1, 0.07, 0, sub_b1)
                cur_y += card_h + card_gap

        ts_val = float(rec.get("timestamp_s", time.perf_counter()))
        stack_cards = self.target_stack.update(rec.get("objects_3d", []), timestamp_s=ts_val, layers_cfg=layers)
        self.last_stack_cards = stack_cards
        for card in stack_cards:
            if cur_y + card_h > h - 6:
                break
            sub = canvas[cur_y : cur_y + card_h, rx0:rx1]
            if sub.size == 0:
                break
            alpha = max(0.20, min(1.0, float(card.alpha)))
            overlay_card = sub.copy()
            # Borderless high-opacity dark/ISO fill aligned flush with Row 1 [FCW | LDW]
            overlay_card[:, :] = card.bg_bgr
            tx_rel = card_pad_x
            if card.is_overflow_summary:
                (tw_o, _), _ = cv2.getTextSize(card.text_ascii, cv2.FONT_HERSHEY_SIMPLEX, card_font_scale, 1)
                tx_rel = max(card_pad_x, ((rx1 - rx0) - tw_o) // 2)
            cv2.putText(
                overlay_card,
                card.text_ascii,
                (tx_rel + 1, card_text_y + 1),
                cv2.FONT_HERSHEY_SIMPLEX,
                card_font_scale,
                (10, 14, 20),
                2,
                cv2.LINE_AA,
            )
            cv2.putText(
                overlay_card,
                card.text_ascii,
                (tx_rel, card_text_y),
                cv2.FONT_HERSHEY_SIMPLEX,
                card_font_scale,
                card.fg_bgr,
                1,
                cv2.LINE_AA,
            )
            cv2.addWeighted(overlay_card, alpha, sub, 1.0 - alpha, 0, sub)
            cur_y += card_h + card_gap

        # 7. Camera Reconnecting Amber Banner (Section 3.2)
        if camera_reconnecting:
            cy = h // 2 - 22
            sub_b = canvas[max(0, cy) : min(h, cy + 44), :]
            amber = np.full_like(sub_b, (6, 119, 217))
            cv2.addWeighted(amber, 0.88, sub_b, 0.12, 0, sub_b)
            msg = "CAMERA SIGNAL LOST - RECONNECTING..."
            (mw, _), _ = cv2.getTextSize(msg, cv2.FONT_HERSHEY_SIMPLEX, 0.72, 2)
            cv2.putText(canvas, msg, (max(12, (w - mw) // 2), cy + 30), cv2.FONT_HERSHEY_SIMPLEX, 0.72, (255, 255, 255), 2, cv2.LINE_AA)

        self.last_render_ms = round((time.perf_counter() - t_ui0) * 1000.0, 3)
        return canvas
