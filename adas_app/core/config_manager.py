"""
`adas_app/core/config_manager.py` — 6-Block YAML Schema Validator, Lock-Free Snapshot & 300ms Debounced Save
============================================================================================================
Implements Invariant 1, Invariant 3, Section 4.1.4, and Section 6 of:
`/KLTN-ADAS/reference/DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md`

Directly reuses `DEFAULT_ADAS_YAML`, `HUD_PRESET_TABLE`, `load_adas_yaml`, `save_adas_yaml`,
and `yaml_to_adas_config_bridge` from `adas_app/core/adas_config_hud.py`.
"""

from __future__ import annotations

import copy
import math
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

import adas_app
from adas_app.core.adas_config_hud import (
    DEFAULT_ADAS_YAML,
    HUD_PRESET_TABLE,
    _deep_merge,
    load_adas_yaml,
    save_adas_yaml,
    yaml_to_adas_config_bridge,
)

VALID_HUD_PRESETS = ("DRIVER_MINIMAL", "ADAS_STANDARD", "ENGINEERING_FULL", "CUSTOM")
VALID_BBOX_MODES = ("OFF", "IN_PATH_ONLY", "ALL_OBJECTS")
VALID_STACK_SORT_MODES = ("PIN_LEAD_THEN_NEAR_TO_FAR", "NEAR_TO_FAR", "FAR_TO_NEAR")
VALID_PRECISION_MODES = ("fp16_mixed", "fp32")
VALID_BACKENDS = ("tensorrt", "onnx_cuda", "onnx_directml", "pytorch_fp16")


def estimate_focal_px_from_hfov(img_w: int, hfov_deg: float = 78.0) -> float:
    """Estimate pinhole horizontal focal length `f_u_px` from horizontal FOV (Section 4.1.4)."""
    w = max(320.0, float(img_w))
    hfov_clamped = max(30.0, min(150.0, float(hfov_deg)))
    half_rad = math.radians(hfov_clamped * 0.5)
    return round((w * 0.5) / max(1e-4, math.tan(half_rad)), 4)


def _clamp_float(val: Any, lo: float, hi: float, key_path: str, notes: List[str], default: float) -> float:
    try:
        fv = float(val)
        if not math.isfinite(fv):
            raise ValueError("non-finite")
    except Exception:
        notes.append(f"{key_path}: invalid value {val!r} -> reset to {default}")
        fv = float(default)
    if fv < lo:
        notes.append(f"{key_path}: {fv} < {lo} -> clamped to {lo}")
        return float(lo)
    if fv > hi:
        notes.append(f"{key_path}: {fv} > {hi} -> clamped to {hi}")
        return float(hi)
    return fv


def _clamp_int(val: Any, lo: int, hi: int, key_path: str, notes: List[str], default: int) -> int:
    try:
        iv = int(round(float(val)))
    except Exception:
        notes.append(f"{key_path}: invalid value {val!r} -> reset to {default}")
        iv = int(default)
    if iv < lo:
        notes.append(f"{key_path}: {iv} < {lo} -> clamped to {lo}")
        return int(lo)
    if iv > hi:
        notes.append(f"{key_path}: {iv} > {hi} -> clamped to {hi}")
        return int(hi)
    return iv


def compute_depth_engine_height(ycfg: Dict[str, Any]) -> int:
    """Compute static multiple-of-14 input height `H_d` for DepthAnythingV2 (`[1, 3, H_d, 518]`)."""
    chw = ycfg["camera_hardware"]
    ext = ycfg["mounting_extrinsics"]
    acc = ycfg["inference_acceleration"]
    img_w = int(chw["img_w"])
    img_h = int(chw["img_h"])
    y_top = max(0, int(acc.get("depth_top_crop_y_px", 0)))
    y_bot = min(img_h, int(ext.get("hood_cutoff_y_px", img_h)))
    h_eff = max(14, y_bot - y_top)
    scale = 518.0 / float(max(h_eff, img_w))
    return max(14, int(round((h_eff * scale) / 14.0)) * 14)


def validate_and_clamp_adas_yaml(raw_cfg: Dict[str, Any]) -> Tuple[Dict[str, Any], List[str]]:
    """Validate and clamp all 6 configuration blocks strictly within physical & ISO safety bounds
    specified in Section 4.1.4 of `DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md`."""
    cfg = _deep_merge(DEFAULT_ADAS_YAML, raw_cfg or {})
    notes: List[str] = []

    # 1. camera_hardware
    chw = cfg["camera_hardware"]
    def_chw = DEFAULT_ADAS_YAML["camera_hardware"]
    img_w = _clamp_int(chw.get("img_w"), 320, 3840, "camera_hardware.img_w", notes, def_chw["img_w"])
    img_h = _clamp_int(chw.get("img_h"), 240, 2160, "camera_hardware.img_h", notes, def_chw["img_h"])
    chw["img_w"] = img_w
    chw["img_h"] = img_h
    chw["fps_nominal"] = _clamp_float(chw.get("fps_nominal"), 1.0, 120.0, "camera_hardware.fps_nominal", notes, 30.0)
    chw["f_u_px"] = _clamp_float(chw.get("f_u_px"), 200.0, 4000.0, "camera_hardware.f_u_px", notes, def_chw["f_u_px"])
    chw["f_v_px"] = _clamp_float(chw.get("f_v_px"), 200.0, 4000.0, "camera_hardware.f_v_px", notes, def_chw["f_v_px"])
    chw["c_u_px"] = _clamp_float(chw.get("c_u_px"), 0.0, float(img_w), "camera_hardware.c_u_px", notes, img_w * 0.5)
    chw["c_v_px"] = _clamp_float(chw.get("c_v_px"), 0.0, float(img_h), "camera_hardware.c_v_px", notes, img_h * 0.5)
    chw["depth_focal_ref_px"] = _clamp_float(
        chw.get("depth_focal_ref_px"), 200.0, 4000.0, "camera_hardware.depth_focal_ref_px", notes, 721.5377
    )
    dc = chw.get("dist_coeffs")
    if not isinstance(dc, list) or len(dc) not in (4, 5, 8):
        chw["dist_coeffs"] = [0.0, 0.0, 0.0, 0.0, 0.0]
        notes.append("camera_hardware.dist_coeffs: reset to 5-zero vector")
    else:
        chw["dist_coeffs"] = [float(v) for v in dc]

    # 2. mounting_extrinsics
    ext = cfg["mounting_extrinsics"]
    ext["h_cam_m"] = _clamp_float(ext.get("h_cam_m"), 0.80, 3.20, "mounting_extrinsics.h_cam_m", notes, 1.65)
    ext["x_cam_to_ego_m"] = _clamp_float(
        ext.get("x_cam_to_ego_m"), -0.80, 0.80, "mounting_extrinsics.x_cam_to_ego_m", notes, 0.0
    )
    hz_lo = round(0.15 * float(img_h), 2)
    hz_hi = round(0.72 * float(img_h), 2)
    ext["horizon_y_px"] = _clamp_float(
        ext.get("horizon_y_px"), hz_lo, hz_hi, "mounting_extrinsics.horizon_y_px", notes, img_h * 0.46
    )
    hood_lo = int(round(0.60 * float(img_h)))
    ext["hood_cutoff_y_px"] = _clamp_int(
        ext.get("hood_cutoff_y_px"), hood_lo, img_h, "mounting_extrinsics.hood_cutoff_y_px", notes, img_h
    )
    sky_hi = max(0, min(int(ext["hood_cutoff_y_px"]) - 32, int(round(0.65 * float(img_h)))))
    ext["sky_cutoff_y_px"] = _clamp_int(ext.get("sky_cutoff_y_px"), 0, sky_hi, "mounting_extrinsics.sky_cutoff_y_px", notes, 0)
    gh_lo = min(float(ext["hood_cutoff_y_px"]) - 5.0, float(ext["horizon_y_px"]) + 5.0)
    gh_hi = max(gh_lo, float(ext["hood_cutoff_y_px"]) - 5.0)
    ext["ground_horizon_cutoff_y_px"] = _clamp_float(
        ext.get("ground_horizon_cutoff_y_px"), gh_lo, gh_hi, "mounting_extrinsics.ground_horizon_cutoff_y_px", notes, gh_lo
    )
    ext["auto_calibrate_horizon"] = bool(ext.get("auto_calibrate_horizon", False))
    ext["calibrated_foe_x_px"] = _clamp_float(
        ext.get("calibrated_foe_x_px"), 0.0, float(img_w), "mounting_extrinsics.calibrated_foe_x_px", notes, chw["c_u_px"]
    )
    ext["calibration_confidence_pct"] = _clamp_float(
        ext.get("calibration_confidence_pct"), 0.0, 100.0, "mounting_extrinsics.calibration_confidence_pct", notes, 100.0
    )
    ext["lidar_alpha"] = _clamp_float(ext.get("lidar_alpha"), 0.50, 1.50, "mounting_extrinsics.lidar_alpha", notes, 0.997823)
    ext["lidar_beta"] = _clamp_float(ext.get("lidar_beta"), -2.0, 2.0, "mounting_extrinsics.lidar_beta", notes, 0.059170)

    # 3. vehicle_kinematics
    veh = cfg["vehicle_kinematics"]
    veh["vehicle_width_m"] = _clamp_float(
        veh.get("vehicle_width_m"), 1.40, 2.60, "vehicle_kinematics.vehicle_width_m", notes, 1.82
    )
    veh["min_turn_radius_m"] = _clamp_float(
        veh.get("min_turn_radius_m"), 4.50, 15.0, "vehicle_kinematics.min_turn_radius_m", notes, 6.0
    )
    veh["min_side_margin_m"] = _clamp_float(
        veh.get("min_side_margin_m"), 0.05, 0.80, "vehicle_kinematics.min_side_margin_m", notes, 0.19
    )
    veh["safe_clearance_m"] = _clamp_float(
        veh.get("safe_clearance_m"), 0.10, 1.50, "vehicle_kinematics.safe_clearance_m", notes, 0.45
    )
    veh["obs_surface_buffer_m"] = _clamp_float(
        veh.get("obs_surface_buffer_m"), 0.05, 1.00, "vehicle_kinematics.obs_surface_buffer_m", notes, 0.25
    )
    veh["standard_lane_width_m"] = _clamp_float(
        veh.get("standard_lane_width_m"), 2.50, 4.50, "vehicle_kinematics.standard_lane_width_m", notes, 3.50
    )
    veh["min_valid_lane_width_m"] = _clamp_float(
        veh.get("min_valid_lane_width_m"), 1.80, 3.20, "vehicle_kinematics.min_valid_lane_width_m", notes, 2.20
    )
    veh["max_valid_lane_width_m"] = _clamp_float(
        veh.get("max_valid_lane_width_m"),
        max(3.00, veh["min_valid_lane_width_m"] + 0.30),
        5.00,
        "vehicle_kinematics.max_valid_lane_width_m",
        notes,
        3.75,
    )
    veh["max_accel_mps2"] = _clamp_float(
        veh.get("max_accel_mps2"), 2.0, 12.0, "vehicle_kinematics.max_accel_mps2", notes, 6.0
    )
    veh["max_dx18_rate_mps"] = _clamp_float(
        veh.get("max_dx18_rate_mps"), 3.0, 25.0, "vehicle_kinematics.max_dx18_rate_mps", notes, 11.80
    )

    # 4. safety_iso_thresholds (ISO 15623 invariant: fcw_ttc_critical_s < fcw_ttc_caution_s)
    saf = cfg["safety_iso_thresholds"]
    saf["fcw_ttc_caution_s"] = _clamp_float(
        saf.get("fcw_ttc_caution_s"), 1.80, 4.00, "safety_iso_thresholds.fcw_ttc_caution_s", notes, 2.70
    )
    crit_raw = _clamp_float(
        saf.get("fcw_ttc_critical_s"), 0.80, 2.20, "safety_iso_thresholds.fcw_ttc_critical_s", notes, 1.60
    )
    max_allowed_crit = round(float(saf["fcw_ttc_caution_s"]) - 0.20, 3)
    if crit_raw > max_allowed_crit:
        notes.append(
            f"safety_iso_thresholds.fcw_ttc_critical_s: {crit_raw} >= caution({saf['fcw_ttc_caution_s']}) - 0.20 -> clamped to {max_allowed_crit}"
        )
        crit_raw = max(0.80, max_allowed_crit)
    saf["fcw_ttc_critical_s"] = crit_raw
    saf["fcw_closing_speed_mps"] = _clamp_float(
        saf.get("fcw_closing_speed_mps"), -5.0, -0.10, "safety_iso_thresholds.fcw_closing_speed_mps", notes, -0.50
    )
    saf["ldw_offset_thresh_m"] = _clamp_float(
        saf.get("ldw_offset_thresh_m"), 0.35, 1.20, "safety_iso_thresholds.ldw_offset_thresh_m", notes, 0.70
    )
    saf["ldw_persist_time_s"] = _clamp_float(
        saf.get("ldw_persist_time_s"), 0.10, 2.00, "safety_iso_thresholds.ldw_persist_time_s", notes, 0.40
    )
    saf["track_ttl_seconds"] = _clamp_float(
        saf.get("track_ttl_seconds"), 0.50, 15.0, "safety_iso_thresholds.track_ttl_seconds", notes, 3.00
    )
    saf["profile_gpu_sync"] = bool(saf.get("profile_gpu_sync", False))

    # 5. hud_display
    hud = cfg["hud_display"]
    raw_lang = str(hud.get("language", "en") or "en").strip().lower()
    if not (2 <= len(raw_lang) <= 12 and all(ch.isalnum() or ch in ("-", "_") for ch in raw_lang)):
        notes.append(f"hud_display.language: invalid '{raw_lang}' -> reset to 'en'")
        raw_lang = "en"
    hud["language"] = raw_lang

    preset = str(hud.get("preset_mode", "ENGINEERING_FULL")).upper()
    if preset not in VALID_HUD_PRESETS:
        notes.append(f"hud_display.preset_mode: invalid '{preset}' -> reset to ENGINEERING_FULL")
        preset = "ENGINEERING_FULL"
    hud["preset_mode"] = preset

    layers = hud.setdefault("layers", {})
    for bool_key in (
        "show_physical_lane_1",
        "show_physical_lane_2",
        "show_virtual_lane_2",
        "show_ego_corridor_fill",
        "show_ego_corridor_borders",
        "show_clothoid_centerline",
        "show_object_distance_ttc",
        "show_in_lane_objects_dist",
        "show_out_of_lane_objects_dist",
        "show_right_target_stack",
        "show_top_telemetry_banner",
        "show_kinematics_overlay",
        "show_iso_warning_badges",
        "show_calibration_guides",
        "enable_audio_alerts",
    ):
        layers[bool_key] = bool(layers.get(bool_key, DEFAULT_ADAS_YAML["hud_display"]["layers"][bool_key]))

    bmode = str(layers.get("bbox_mode", "ALL_OBJECTS")).upper()
    if bmode not in VALID_BBOX_MODES:
        notes.append(f"hud_display.layers.bbox_mode: invalid '{bmode}' -> ALL_OBJECTS")
        bmode = "ALL_OBJECTS"
    layers["bbox_mode"] = bmode

    layers["target_stack_max_rows"] = _clamp_int(
        layers.get("target_stack_max_rows"), 3, 10, "hud_display.layers.target_stack_max_rows", notes, 8
    )
    smode = str(layers.get("target_stack_sort_mode", "PIN_LEAD_THEN_NEAR_TO_FAR")).upper()
    if smode not in VALID_STACK_SORT_MODES:
        notes.append(f"hud_display.layers.target_stack_sort_mode: invalid '{smode}' -> PIN_LEAD_THEN_NEAR_TO_FAR")
        smode = "PIN_LEAD_THEN_NEAR_TO_FAR"
    layers["target_stack_sort_mode"] = smode
    layers["target_stack_fadeout_s"] = _clamp_float(
        layers.get("target_stack_fadeout_s"), 0.20, 1.50, "hud_display.layers.target_stack_fadeout_s", notes, 0.60
    )
    layers["target_stack_swap_hysteresis_m"] = _clamp_float(
        layers.get("target_stack_swap_hysteresis_m"),
        0.20,
        1.50,
        "hud_display.layers.target_stack_swap_hysteresis_m",
        notes,
        0.50,
    )

    # 6. inference_acceleration
    acc = cfg["inference_acceleration"]
    pmode = str(acc.get("precision_mode", "fp16_mixed")).lower()
    if pmode not in VALID_PRECISION_MODES:
        notes.append(f"inference_acceleration.precision_mode: invalid '{pmode}' -> fp16_mixed")
        pmode = "fp16_mixed"
    acc["precision_mode"] = pmode
    raw_prio = acc.get("backend_priority") or list(VALID_BACKENDS)
    clean_prio = [str(b) for b in raw_prio if str(b) in VALID_BACKENDS]
    if not clean_prio:
        clean_prio = list(VALID_BACKENDS)
        notes.append("inference_acceleration.backend_priority: empty/invalid -> reset to default")
    acc["backend_priority"] = clean_prio
    acc["trt_workspace_mb"] = _clamp_int(
        acc.get("trt_workspace_mb"), 256, 8192, "inference_acceleration.trt_workspace_mb", notes, 1024
    )
    max_crop_top = max(0, int(ext["hood_cutoff_y_px"]) - 56)
    acc["depth_top_crop_y_px"] = _clamp_int(
        acc.get("depth_top_crop_y_px"), 0, max_crop_top, "inference_acceleration.depth_top_crop_y_px", notes, 0
    )

    return cfg, notes


def _build_engine_signature(ycfg: Dict[str, Any]) -> Tuple[Any, ...]:
    """Tuple capturing parameters whose modification requires Controlled Pipeline Reload (Section 6.2)."""
    chw = ycfg["camera_hardware"]
    acc = ycfg["inference_acceleration"]
    depth_h = compute_depth_engine_height(ycfg)
    return (
        int(chw["img_w"]),
        int(chw["img_h"]),
        int(depth_h),
        tuple(acc.get("backend_priority", ())),
        str(acc.get("precision_mode", "fp16_mixed")),
    )


@dataclass(frozen=True)
class ConfigSnapshot:
    """Immutable lock-free configuration snapshot read in < 0.01 ms per frame by PerceptionWorkerThread."""

    version: int
    timestamp_s: float
    yaml_dict: Dict[str, Any]
    adas_config: Dict[str, Any]
    engine_signature: Tuple[Any, ...]


class ADASConfigManager:
    """Thread-safe 6-block YAML manager with lock-free `ConfigSnapshot` reads, schema clamping,
    `HOT_RELOAD` vs `PIPELINE_RELOAD` detection, and 300 ms debounced atomic `.yaml` persistence."""

    def __init__(
        self,
        yaml_path: Optional[Path] = None,
        debounce_s: float = 0.30,
        on_reload_callback: Optional[Callable[[ConfigSnapshot, str], None]] = None,
    ) -> None:
        self._yaml_path = Path(yaml_path) if yaml_path is not None else (adas_app.CONFIGS_DIR / "adas_default_config.yaml")
        self._debounce_s = max(0.0, float(debounce_s))
        self._on_reload_callback = on_reload_callback
        self._write_lock = threading.RLock()
        self._debounce_timer: Optional[threading.Timer] = None
        self._dirty_pending: bool = False
        self._disk_write_count: int = 0
        self._closed: bool = False

        initial_raw = load_adas_yaml(self._yaml_path)
        clean_cfg, self._last_validation_notes = validate_and_clamp_adas_yaml(initial_raw)
        self._active_snapshot: ConfigSnapshot = self._make_snapshot(clean_cfg, version=1)

    @staticmethod
    def _make_snapshot(clean_cfg: Dict[str, Any], version: int) -> ConfigSnapshot:
        frozen_copy = copy.deepcopy(clean_cfg)
        bridge = yaml_to_adas_config_bridge(frozen_copy)
        bridge["acceleration"] = copy.deepcopy(frozen_copy["inference_acceleration"])
        return ConfigSnapshot(
            version=int(version),
            timestamp_s=time.monotonic(),
            yaml_dict=frozen_copy,
            adas_config=bridge,
            engine_signature=_build_engine_signature(frozen_copy),
        )

    @property
    def yaml_path(self) -> Path:
        return self._yaml_path

    @property
    def disk_write_count(self) -> int:
        with self._write_lock:
            return self._disk_write_count

    @property
    def last_validation_notes(self) -> List[str]:
        with self._write_lock:
            return list(self._last_validation_notes)

    def get_snapshot(self) -> ConfigSnapshot:
        """Lock-free O(1) atomic reference read for GPU PerceptionWorkerThread (< 0.01 ms)."""
        return self._active_snapshot

    def update_values(
        self,
        patch_dict: Dict[str, Any],
        persist: bool = True,
    ) -> Tuple[ConfigSnapshot, str, List[str]]:
        """Merge `patch_dict`, clamp to valid safety bounds, atomically swap `_active_snapshot`,
        and schedule a debounced 300 ms atomic `.yaml` write.

        Returns `(new_snapshot, reload_kind, clamping_notes)` where `reload_kind` is either
        `"HOT_RELOAD"` (Section 6.1 Zero-Restart) or `"PIPELINE_RELOAD"` (Section 6.2 Controlled Reload).
        """
        with self._write_lock:
            prev_snap = self._active_snapshot
            merged = _deep_merge(prev_snap.yaml_dict, patch_dict or {})
            clean_cfg, notes = validate_and_clamp_adas_yaml(merged)
            self._last_validation_notes = notes
            new_snap = self._make_snapshot(clean_cfg, version=prev_snap.version + 1)
            self._active_snapshot = new_snap
            reload_kind = "PIPELINE_RELOAD" if (new_snap.engine_signature != prev_snap.engine_signature) else "HOT_RELOAD"
            if persist and not self._closed:
                self._schedule_debounced_save_locked()

        if self._on_reload_callback is not None:
            self._on_reload_callback(new_snap, reload_kind)
        return new_snap, reload_kind, notes

    def set_key(self, dot_path: str, value: Any, persist: bool = True) -> Tuple[ConfigSnapshot, str, List[str]]:
        """Update a nested YAML key via dot-notation, e.g. `'mounting_extrinsics.horizon_y_px'`."""
        parts = [p for p in str(dot_path).split(".") if p]
        if not parts:
            raise ValueError("dot_path must not be empty.")
        patch: Dict[str, Any] = {}
        cur = patch
        for p in parts[:-1]:
            cur[p] = {}
            cur = cur[p]
        cur[parts[-1]] = value
        # If user manually flips an individual HUD layer toggle, switch preset_mode to CUSTOM
        if len(parts) >= 2 and parts[0] == "hud_display" and parts[1] == "layers":
            patch.setdefault("hud_display", {})["preset_mode"] = "CUSTOM"
        return self.update_values(patch, persist=persist)

    def apply_hud_preset(self, preset_name: str, persist: bool = True) -> Tuple[ConfigSnapshot, str, List[str]]:
        """Switch immediately to one of the 4 HUD presets (`DRIVER_MINIMAL`, `ADAS_STANDARD`, `ENGINEERING_FULL`, `CUSTOM`)."""
        pname = str(preset_name).upper()
        if pname not in VALID_HUD_PRESETS:
            raise ValueError(f"Unknown HUD preset '{preset_name}'. Expected one of {VALID_HUD_PRESETS}.")
        hud_patch: Dict[str, Any] = {"preset_mode": pname}
        if pname in HUD_PRESET_TABLE:
            hud_patch["layers"] = copy.deepcopy(HUD_PRESET_TABLE[pname])
        return self.update_values({"hud_display": hud_patch}, persist=persist)

    def load_profile(self, profile_path: Path, persist_to_active: bool = True) -> Tuple[ConfigSnapshot, str, List[str]]:
        """Load a vehicle/camera profile `.yaml` and apply it atomically."""
        p = Path(profile_path)
        if not p.is_file():
            raise FileNotFoundError(f"Profile YAML not found: {p}")
        loaded = load_adas_yaml(p)
        return self.update_values(loaded, persist=persist_to_active)

    def _schedule_debounced_save_locked(self) -> None:
        self._dirty_pending = True
        if self._debounce_timer is not None:
            self._debounce_timer.cancel()
            self._debounce_timer = None
        if self._debounce_s <= 0.0:
            self._write_snapshot_to_disk_locked()
            return
        timer = threading.Timer(self._debounce_s, self._on_debounce_fired)
        timer.daemon = True
        self._debounce_timer = timer
        timer.start()

    def _on_debounce_fired(self) -> None:
        with self._write_lock:
            self._debounce_timer = None
            if self._dirty_pending and not self._closed:
                self._write_snapshot_to_disk_locked()

    def _write_snapshot_to_disk_locked(self) -> None:
        snap = self._active_snapshot
        save_adas_yaml(snap.yaml_dict, self._yaml_path)
        self._dirty_pending = False
        self._disk_write_count += 1

    def flush_now(self) -> None:
        """Cancel any pending debounce timer and atomically persist `_active_snapshot` immediately."""
        with self._write_lock:
            if self._debounce_timer is not None:
                self._debounce_timer.cancel()
                self._debounce_timer = None
            if self._dirty_pending:
                self._write_snapshot_to_disk_locked()

    def close(self) -> None:
        """Flush any pending configuration changes to disk and stop background timers cleanly."""
        with self._write_lock:
            if self._debounce_timer is not None:
                self._debounce_timer.cancel()
                self._debounce_timer = None
            if self._dirty_pending:
                self._write_snapshot_to_disk_locked()
            self._closed = True
