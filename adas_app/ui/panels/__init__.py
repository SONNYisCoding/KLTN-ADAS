"""
`adas_app.ui.panels` — 4 Specialized Right-Sidebar Control Tabs.
"""

from __future__ import annotations

from adas_app.ui.panels.calibration_panel import CalibrationPanel
from adas_app.ui.panels.hud_layers_panel import HUDLayersPanel
from adas_app.ui.panels.safety_iso_panel import SafetyISOPanel
from adas_app.ui.panels.source_hw_panel import LatencyBudgetBarWidget, SourceHardwarePanel

__all__ = [
    "CalibrationPanel",
    "HUDLayersPanel",
    "LatencyBudgetBarWidget",
    "SafetyISOPanel",
    "SourceHardwarePanel",
]
