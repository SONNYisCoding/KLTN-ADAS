"""
`adas_app/core/contracts.py` — Data Input/Output Contracts & Application Lifecycle FSM
======================================================================================
Implements Section 3.2 and Section 4 of:
`/KLTN-ADAS/reference/DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md`

Guarantees bidirectional compatibility (`FrameRecord v1.0.0`) with:
- `ConfigurableHUDRenderer` (`/KLTN-ADAS/scripts/adas_config_hud.py`)
- `offline_replay_benchmark.py` (`/KLTN-ADAS/scripts/offline_replay_benchmark.py`)
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple

import numpy as np


VALID_SOURCE_TYPES: Tuple[str, ...] = ("USB_CAMERA", "CSI_CAMERA", "VIDEO_FILE", "IMAGE_SEQUENCE")
VALID_CAPTURE_BACKENDS: Tuple[str, ...] = ("AUTO", "DSHOW", "MSMF", "GSTREAMER", "FFMPEG")


class AppLifecycleState(str, Enum):
    """Application Lifecycle Finite State Machine (Specification Section 3.2)."""

    BOOT_CHECK = "BOOT_CHECK"
    ENGINE_BUILD_WARMUP = "ENGINE_BUILD_WARMUP"
    IDLE_READY = "IDLE_READY"
    RUNNING_LIVE = "RUNNING_LIVE"
    RUNNING_REPLAY = "RUNNING_REPLAY"
    CALIBRATING_FOE = "CALIBRATING_FOE"
    CAMERA_RECONNECTING = "CAMERA_RECONNECTING"
    PAUSED = "PAUSED"
    GRACEFUL_SHUTDOWN = "GRACEFUL_SHUTDOWN"


ALLOWED_LIFECYCLE_TRANSITIONS: Dict[AppLifecycleState, Set[AppLifecycleState]] = {
    AppLifecycleState.BOOT_CHECK: {
        AppLifecycleState.ENGINE_BUILD_WARMUP,
        AppLifecycleState.IDLE_READY,
        AppLifecycleState.GRACEFUL_SHUTDOWN,
    },
    AppLifecycleState.ENGINE_BUILD_WARMUP: {
        AppLifecycleState.IDLE_READY,
        AppLifecycleState.GRACEFUL_SHUTDOWN,
    },
    AppLifecycleState.IDLE_READY: {
        AppLifecycleState.RUNNING_LIVE,
        AppLifecycleState.RUNNING_REPLAY,
        AppLifecycleState.ENGINE_BUILD_WARMUP,
        AppLifecycleState.GRACEFUL_SHUTDOWN,
    },
    AppLifecycleState.RUNNING_LIVE: {
        AppLifecycleState.CALIBRATING_FOE,
        AppLifecycleState.CAMERA_RECONNECTING,
        AppLifecycleState.IDLE_READY,
        AppLifecycleState.GRACEFUL_SHUTDOWN,
    },
    AppLifecycleState.CALIBRATING_FOE: {
        AppLifecycleState.RUNNING_LIVE,
        AppLifecycleState.CAMERA_RECONNECTING,
        AppLifecycleState.IDLE_READY,
        AppLifecycleState.GRACEFUL_SHUTDOWN,
    },
    AppLifecycleState.CAMERA_RECONNECTING: {
        AppLifecycleState.RUNNING_LIVE,
        AppLifecycleState.IDLE_READY,
        AppLifecycleState.GRACEFUL_SHUTDOWN,
    },
    AppLifecycleState.RUNNING_REPLAY: {
        AppLifecycleState.PAUSED,
        AppLifecycleState.IDLE_READY,
        AppLifecycleState.GRACEFUL_SHUTDOWN,
    },
    AppLifecycleState.PAUSED: {
        AppLifecycleState.RUNNING_REPLAY,
        AppLifecycleState.IDLE_READY,
        AppLifecycleState.GRACEFUL_SHUTDOWN,
    },
    AppLifecycleState.GRACEFUL_SHUTDOWN: set(),
}


def is_valid_lifecycle_transition(src: AppLifecycleState, dst: AppLifecycleState) -> bool:
    """Return True if transitioning from `src` to `dst` is permitted by Section 3.2 FSM."""
    if src == dst:
        return True
    return dst in ALLOWED_LIFECYCLE_TRANSITIONS.get(src, set())


@dataclass(frozen=True)
class SourceConfig:
    """Input image/video stream configuration (Specification Section 4.1.1)."""

    source_type: str = "USB_CAMERA"
    uri_or_index: str = "0"
    capture_backend: str = "AUTO"
    req_width: int = 1280
    req_height: int = 720
    req_fps: float = 30.0
    realtime_playback: bool = True
    loop_playback: bool = False
    flip_method: int = 0

    def __post_init__(self) -> None:
        if self.source_type not in VALID_SOURCE_TYPES:
            raise ValueError(f"Unsupported source_type '{self.source_type}'. Expected one of {VALID_SOURCE_TYPES}.")
        if self.capture_backend not in VALID_CAPTURE_BACKENDS:
            raise ValueError(
                f"Unsupported capture_backend '{self.capture_backend}'. Expected one of {VALID_CAPTURE_BACKENDS}."
            )
        if int(self.req_width) < 160 or int(self.req_height) < 120:
            raise ValueError(f"Invalid capture dimensions ({self.req_width}x{self.req_height}); minimum is 160x120.")
        if float(self.req_fps) <= 0.0:
            raise ValueError(f"req_fps must be positive, got {self.req_fps}.")
        if int(self.flip_method) not in range(8):
            raise ValueError(f"flip_method must be in 0..7, got {self.flip_method}.")

    def build_jetson_csi_gstreamer_pipeline(self) -> str:
        """Standard hardware-accelerated NVMM GStreamer pipeline for CSI MIPI cameras on NVIDIA Jetson."""
        idx = int(str(self.uri_or_index).strip() or "0")
        fps_i = max(1, int(round(float(self.req_fps))))
        return (
            f"nvarguscamerasrc sensor-id={idx} ! "
            f"video/x-raw(memory:NVMM), width={int(self.req_width)}, height={int(self.req_height)}, "
            f"format=NV12, framerate={fps_i}/1 ! "
            f"nvvidconv flip-method={int(self.flip_method)} ! "
            f"video/x-raw, width={int(self.req_width)}, height={int(self.req_height)}, format=BGRx ! "
            f"videoconvert ! video/x-raw, format=BGR ! appsink drop=1 max-buffers=1 sync=false"
        )

    def build_jetson_usb_mjpeg_gstreamer_pipeline(self) -> str:
        """Standard hardware-decoded MJPEG GStreamer pipeline for USB UVC cameras on NVIDIA Jetson."""
        raw = str(self.uri_or_index).strip()
        dev = raw if raw.startswith("/dev/video") else f"/dev/video{int(raw or '0')}"
        fps_i = max(1, int(round(float(self.req_fps))))
        return (
            f"v4l2src device={dev} ! "
            f"image/jpeg, width={int(self.req_width)}, height={int(self.req_height)}, framerate={fps_i}/1 ! "
            f"nvv4l2decoder mjpeg=1 ! nvvidconv ! "
            f"video/x-raw, format=BGRx ! videoconvert ! video/x-raw, format=BGR ! "
            f"appsink drop=1 max-buffers=1 sync=false"
        )


@dataclass
class RawFramePacket:
    """Raw frame envelope passed atomically from Thread 1 to Thread 2 (Specification Section 4.1.2)."""

    frame_id: int
    sequence_name: str
    timestamp_s: float
    frame_bgr: np.ndarray
    source_fps_est: float = 30.0
    is_eof: bool = False

    def __post_init__(self) -> None:
        if self.frame_id < 0:
            raise ValueError(f"frame_id must be non-negative, got {self.frame_id}.")
        if not isinstance(self.frame_bgr, np.ndarray):
            raise TypeError("frame_bgr must be a numpy.ndarray.")
        if self.frame_bgr.ndim != 3 or self.frame_bgr.shape[2] != 3 or self.frame_bgr.dtype != np.uint8:
            raise ValueError(
                f"frame_bgr must have shape (H, W, 3) and dtype uint8, got shape={self.frame_bgr.shape}, dtype={self.frame_bgr.dtype}."
            )
        if not self.frame_bgr.flags["C_CONTIGUOUS"]:
            self.frame_bgr = np.ascontiguousarray(self.frame_bgr)


@dataclass
class Object3DRecord:
    """3D tracked obstacle with calibrated distance, Kalman speed, TTC, and ISO 15623 risk level."""

    track_id: int
    class_id: int
    class_name: str
    bbox: List[float]
    confidence: float
    distance_m: float
    lateral_x_m: float = 0.0
    relative_speed_mps: float = 0.0
    ttc_s: Optional[float] = None
    looming_ttc_s: Optional[float] = None
    is_coasting: bool = False
    in_ego_lane: bool = False
    is_vehicle: bool = True
    is_collision_target: bool = True
    risk_level: str = "SAFE"
    alert_code: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "track_id": int(self.track_id),
            "class_id": int(self.class_id),
            "class": str(self.class_name),
            "bbox": [round(float(v), 2) for v in self.bbox],
            "confidence": round(float(self.confidence), 4),
            "distance_m": round(float(self.distance_m), 2),
            "lateral_x_m": round(float(self.lateral_x_m), 2),
            "relative_speed_mps": round(float(self.relative_speed_mps), 2),
            "ttc_s": round(float(self.ttc_s), 2) if self.ttc_s is not None else None,
            "looming_ttc_s": round(float(self.looming_ttc_s), 2) if self.looming_ttc_s is not None else None,
            "is_coasting": bool(self.is_coasting),
            "in_ego_lane": bool(self.in_ego_lane),
            "is_vehicle": bool(self.is_vehicle),
            "is_collision_target": bool(self.is_collision_target),
            "risk_level": str(self.risk_level),
            "alert_code": self.alert_code,
        }

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "Object3DRecord":
        return cls(
            track_id=int(d["track_id"]),
            class_id=int(d.get("class_id", 2)),
            class_name=str(d.get("class", d.get("class_name", "car"))),
            bbox=[float(v) for v in d["bbox"]],
            confidence=float(d.get("confidence", 1.0)),
            distance_m=float(d.get("distance_m", 25.0)),
            lateral_x_m=float(d.get("lateral_x_m", 0.0)),
            relative_speed_mps=float(d.get("relative_speed_mps", 0.0)),
            ttc_s=float(d["ttc_s"]) if d.get("ttc_s") is not None else None,
            looming_ttc_s=float(d["looming_ttc_s"]) if d.get("looming_ttc_s") is not None else None,
            is_coasting=bool(d.get("is_coasting", False)),
            in_ego_lane=bool(d.get("in_ego_lane", False)),
            is_vehicle=bool(d.get("is_vehicle", True)),
            is_collision_target=bool(d.get("is_collision_target", True)),
            risk_level=str(d.get("risk_level", "SAFE")),
            alert_code=d.get("alert_code"),
        )


@dataclass
class CorridorParamsRecord:
    c0_m: float = 0.0
    c1_rad: float = 0.0
    kappa_m_inv: float = 0.0
    gamma_m_inv: float = 0.0
    r_min_m: float = 6.0


@dataclass
class LDWStatusRecord:
    lateral_offset_meters: float = 0.0
    alert: bool = False
    status: str = "SAFE"


@dataclass
class FCWStatusRecord:
    alert: bool = False
    risk_level: str = "SAFE"
    alert_code: Optional[str] = None
    lead_track_id: Optional[int] = None
    lead_distance_m: Optional[float] = None
    lead_ttc_s: Optional[float] = None
    lead_looming_ttc_s: Optional[float] = None


@dataclass
class FiveLaneRecord:
    lane1_px: List[List[float]] = field(default_factory=list)
    lane2_px: List[List[float]] = field(default_factory=list)
    virtual_lane2_px: List[List[float]] = field(default_factory=list)
    vl2_encroachment: bool = False
    lane_l_px: List[List[float]] = field(default_factory=list)
    lane_c_px: List[List[float]] = field(default_factory=list)
    lane_r_px: List[List[float]] = field(default_factory=list)
    center_bev_m: List[List[float]] = field(default_factory=list)
    kinematic_bev_m: List[List[float]] = field(default_factory=list)
    is_narrow_street: bool = False
    is_intersection_open: bool = False
    w_road_m: float = 3.50
    lane_span_max: float = 0.0
    corridor_params: CorridorParamsRecord = field(default_factory=CorridorParamsRecord)
    ldw: LDWStatusRecord = field(default_factory=LDWStatusRecord)


@dataclass
class RoadContextRecord:
    free_space_width_m: float = 7.0
    is_intersection_open: bool = False
    is_narrow_street: bool = False
    ego_motion_state: str = "MOVING"
    is_ego_stationary: bool = False
    static_flow_px: Optional[float] = None
    static_depth_delta_m: Optional[float] = None
    v_ego_mps: float = 0.0
    omega_rad_s: float = 0.0
    alpha_yaw_rad_s2: float = 0.0
    kappa_ego: float = 0.0
    curve_radius_m: float = 2000.0
    curve_turn_dir: str = "STRAIGHT"
    kin_turn_dir: str = "STRAIGHT"
    steering_phase: str = "STRAIGHT"
    s_exit_m: Optional[float] = None
    horizon_y_px: float = 172.854
    foe_x_px: float = 609.559
    calib_confidence_pct: float = 100.0
    clearance_ratio: float = 1.0
    valid_corridor_slices: int = 0


@dataclass
class TimingBreakdownRecord:
    det: float = 0.0
    byt: float = 0.0
    dep: float = 0.0
    ttc: float = 0.0
    lan: float = 0.0
    fus: float = 0.0
    vo_cpu: float = 0.0
    total_ai: float = 0.0
    ui: float = 0.0


@dataclass
class HardwareTelemetryRecord:
    gpu_vram_mb: float = 0.0
    gpu_vram_total_mb: float = 0.0
    gpu_temp_c: float = 0.0
    source_fps: float = 30.0


@dataclass
class FramePerceptionResult:
    """Per-frame unified perception result compatible 100% with FrameRecord v1.0.0 (Section 4.2.1)."""

    sequence: str
    frame_idx: int
    frame_id: str
    timestamp_s: float
    dt_s: float = 0.1
    active_backend: str = "onnx_cuda"
    schema_version: str = "1.0.0"
    image_path: Optional[str] = None
    frame_bgr: Optional[np.ndarray] = field(default=None, repr=False)
    tracks: List[Dict[str, Any]] = field(default_factory=list)
    objects_3d: List[Object3DRecord] = field(default_factory=list)
    raw_lanes_dict: Dict[int, List[List[float]]] = field(default_factory=dict)
    five_lane: FiveLaneRecord = field(default_factory=FiveLaneRecord)
    fcw: FCWStatusRecord = field(default_factory=FCWStatusRecord)
    ldw: LDWStatusRecord = field(default_factory=LDWStatusRecord)
    road_context: RoadContextRecord = field(default_factory=RoadContextRecord)
    timing_ms: TimingBreakdownRecord = field(default_factory=TimingBreakdownRecord)
    hardware_telemetry: HardwareTelemetryRecord = field(default_factory=HardwareTelemetryRecord)

    def to_json_dict(self, include_raw_lanes: bool = True) -> Dict[str, Any]:
        """Serialize to canonical FrameRecord v1.0.0 dictionary for HUD rendering & JSONL auditing."""
        objs = [o.to_dict() if isinstance(o, Object3DRecord) else dict(o) for o in self.objects_3d]
        fl_dict = asdict(self.five_lane) if isinstance(self.five_lane, FiveLaneRecord) else dict(self.five_lane)
        for px_key in ("lane1_px", "lane2_px", "virtual_lane2_px", "lane_l_px", "lane_c_px", "lane_r_px"):
            if px_key in fl_dict and isinstance(fl_dict[px_key], list):
                fl_dict[px_key] = [[int(round(p[0])), int(round(p[1]))] for p in fl_dict[px_key] if len(p) >= 2]
        out = {
            "schema_version": self.schema_version,
            "sequence": str(self.sequence),
            "frame_idx": int(self.frame_idx),
            "frame_id": str(self.frame_id),
            "timestamp_s": round(float(self.timestamp_s), 4),
            "dt_s": round(float(self.dt_s), 4),
            "active_backend": str(self.active_backend),
            "image_path": self.image_path,
            "tracks": list(self.tracks),
            "objects_3d": objs,
            "raw_lanes_dict": {str(k): v for k, v in (self.raw_lanes_dict or {}).items()} if include_raw_lanes else {},
            "five_lane": fl_dict,
            "fcw": asdict(self.fcw) if isinstance(self.fcw, FCWStatusRecord) else dict(self.fcw),
            "ldw": asdict(self.ldw) if isinstance(self.ldw, LDWStatusRecord) else dict(self.ldw),
            "road_context": (
                asdict(self.road_context) if isinstance(self.road_context, RoadContextRecord) else dict(self.road_context)
            ),
            "timing_ms": (
                asdict(self.timing_ms) if isinstance(self.timing_ms, TimingBreakdownRecord) else dict(self.timing_ms)
            ),
            "hardware_telemetry": (
                asdict(self.hardware_telemetry)
                if isinstance(self.hardware_telemetry, HardwareTelemetryRecord)
                else dict(self.hardware_telemetry)
            ),
        }
        return out

    @classmethod
    def from_json_dict(cls, d: Dict[str, Any]) -> "FramePerceptionResult":
        """Reconstruct a FramePerceptionResult from a FrameRecord v1.0.0 JSONL dictionary."""
        fl_raw = dict(d.get("five_lane") or {})
        cp_raw = fl_raw.pop("corridor_params", None) or {}
        fl_ldw_raw = fl_raw.pop("ldw", None) or {}
        five_lane = FiveLaneRecord(
            **{k: v for k, v in fl_raw.items() if k in FiveLaneRecord.__dataclass_fields__},
            corridor_params=CorridorParamsRecord(
                **{k: v for k, v in cp_raw.items() if k in CorridorParamsRecord.__dataclass_fields__}
            ),
            ldw=LDWStatusRecord(**{k: v for k, v in fl_ldw_raw.items() if k in LDWStatusRecord.__dataclass_fields__}),
        )
        fcw_raw = d.get("fcw") or {}
        ldw_raw = d.get("ldw") or {}
        rc_raw = d.get("road_context") or {}
        tm_raw = d.get("timing_ms") or {}
        hw_raw = d.get("hardware_telemetry") or {}
        raw_lanes = {int(k): v for k, v in (d.get("raw_lanes_dict") or {}).items()}
        return cls(
            schema_version=str(d.get("schema_version", "1.0.0")),
            sequence=str(d.get("sequence", "live_cam0")),
            frame_idx=int(d.get("frame_idx", 0)),
            frame_id=str(d["frame_id"]),
            timestamp_s=float(d.get("timestamp_s", 0.0)),
            dt_s=float(d.get("dt_s", 0.1)),
            active_backend=str(d.get("active_backend", "onnx_cuda")),
            image_path=d.get("image_path"),
            tracks=list(d.get("tracks") or []),
            objects_3d=[Object3DRecord.from_dict(o) for o in (d.get("objects_3d") or [])],
            raw_lanes_dict=raw_lanes,
            five_lane=five_lane,
            fcw=FCWStatusRecord(**{k: v for k, v in fcw_raw.items() if k in FCWStatusRecord.__dataclass_fields__}),
            ldw=LDWStatusRecord(**{k: v for k, v in ldw_raw.items() if k in LDWStatusRecord.__dataclass_fields__}),
            road_context=RoadContextRecord(
                **{k: v for k, v in rc_raw.items() if k in RoadContextRecord.__dataclass_fields__}
            ),
            timing_ms=TimingBreakdownRecord(
                **{k: v for k, v in tm_raw.items() if k in TimingBreakdownRecord.__dataclass_fields__}
            ),
            hardware_telemetry=HardwareTelemetryRecord(
                **{k: v for k, v in hw_raw.items() if k in HardwareTelemetryRecord.__dataclass_fields__}
            ),
        )
