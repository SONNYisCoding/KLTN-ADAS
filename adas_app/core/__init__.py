"""
`adas_app.core` — Data Contracts, Atomic Latest-Frame Slot, 6-Block YAML Hot-Reload Manager & Unified Perception Pipeline.
"""

from __future__ import annotations

from adas_app.core.config_manager import (
    ADASConfigManager,
    ConfigSnapshot,
    estimate_focal_px_from_hfov,
    validate_and_clamp_adas_yaml,
)
from adas_app.core.contracts import (
    ALLOWED_LIFECYCLE_TRANSITIONS,
    AppLifecycleState,
    CorridorParamsRecord,
    FCWStatusRecord,
    FiveLaneRecord,
    FramePerceptionResult,
    HardwareTelemetryRecord,
    LDWStatusRecord,
    Object3DRecord,
    RawFramePacket,
    RoadContextRecord,
    SourceConfig,
    TimingBreakdownRecord,
    is_valid_lifecycle_transition,
)
from adas_app.core.corridor_geometry import (
    AdaptiveLaneWidthEstimator,
    ObjectMaskedRoadGeometryAnalyzer,
    PhaseAwareCorridorSmoother,
    build_clothoid_five_lane_system,
    build_virtual_lane2_from_depth,
    check_strict_ego_corridor_gating,
    decode_ufld_predictions_dict,
)
from adas_app.core.latest_frame_slot import LatestFrameSlot, LatestResultSlot, LatestSlot
from adas_app.core.perception_pipeline import (
    ADASPerceptionPipeline,
    DepthTTCExtractor,
    remap_cropped_depth_to_full_frame,
)

__all__ = [
    "ADASConfigManager",
    "ADASPerceptionPipeline",
    "ALLOWED_LIFECYCLE_TRANSITIONS",
    "AdaptiveLaneWidthEstimator",
    "AppLifecycleState",
    "ConfigSnapshot",
    "CorridorParamsRecord",
    "DepthTTCExtractor",
    "FCWStatusRecord",
    "FiveLaneRecord",
    "FramePerceptionResult",
    "HardwareTelemetryRecord",
    "LDWStatusRecord",
    "LatestFrameSlot",
    "LatestResultSlot",
    "LatestSlot",
    "Object3DRecord",
    "ObjectMaskedRoadGeometryAnalyzer",
    "PhaseAwareCorridorSmoother",
    "RawFramePacket",
    "RoadContextRecord",
    "SourceConfig",
    "TimingBreakdownRecord",
    "build_clothoid_five_lane_system",
    "build_virtual_lane2_from_depth",
    "check_strict_ego_corridor_gating",
    "decode_ufld_predictions_dict",
    "estimate_focal_px_from_hfov",
    "is_valid_lifecycle_transition",
    "remap_cropped_depth_to_full_frame",
    "validate_and_clamp_adas_yaml",
]
