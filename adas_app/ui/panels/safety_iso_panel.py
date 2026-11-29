"""
`adas_app/ui/panels/safety_iso_panel.py` — Tab 4 `[An toàn]`: ISO 15623 (FCW) & ISO 17361 (LDW) Thresholds
==========================================================================================================
Implements Section 5.2 (Tab 4) of `/KLTN-ADAS/reference/DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md`.
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QDoubleSpinBox,
    QFormLayout,
    QGroupBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from adas_app.core.adas_config_hud import DEFAULT_ADAS_YAML
from adas_app.core.config_manager import ADASConfigManager


class SafetyISOPanel(QWidget):
    """Tab 4 `[An toàn]`: Clamped safety thresholds enforcing `fcw_ttc_critical_s < fcw_ttc_caution_s`."""

    thresholds_changed = Signal()

    def __init__(self, config_manager: ADASConfigManager, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.config_manager = config_manager
        self._syncing = False

        root = QVBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(10)

        grp_fcw = QGroupBox("NGƯỠNG CẢNH BÁO VA CHẠM (ISO 15623)")
        f_fcw = QFormLayout(grp_fcw)
        self.spn_crit = QDoubleSpinBox()
        self.spn_crit.setRange(0.80, 2.20)
        self.spn_crit.setSingleStep(0.05)
        self.spn_crit.setDecimals(2)
        self.spn_crit.valueChanged.connect(self._on_edited)
        f_fcw.addRow("TTC Phanh khẩn cấp (s):", self.spn_crit)

        self.spn_caut = QDoubleSpinBox()
        self.spn_caut.setRange(1.80, 4.00)
        self.spn_caut.setSingleStep(0.05)
        self.spn_caut.setDecimals(2)
        self.spn_caut.valueChanged.connect(self._on_edited)
        f_fcw.addRow("TTC Cảnh báo sớm (s):", self.spn_caut)
        root.addWidget(grp_fcw)

        grp_ldw = QGroupBox("NGƯỠNG CHỆCH LÀN & ĐƯỜNG BỘ (ISO 17361)")
        f_ldw = QFormLayout(grp_ldw)
        self.spn_ldw = QDoubleSpinBox()
        self.spn_ldw.setRange(0.35, 1.20)
        self.spn_ldw.setSingleStep(0.05)
        self.spn_ldw.setDecimals(2)
        self.spn_ldw.valueChanged.connect(self._on_edited)
        f_ldw.addRow("Ngưỡng lệch làn LDW (m):", self.spn_ldw)

        self.spn_persist = QDoubleSpinBox()
        self.spn_persist.setRange(0.10, 1.50)
        self.spn_persist.setSingleStep(0.05)
        self.spn_persist.setDecimals(2)
        self.spn_persist.valueChanged.connect(self._on_edited)
        f_ldw.addRow("Thời gian xác nhận (s):", self.spn_persist)

        self.spn_curb = QDoubleSpinBox()
        self.spn_curb.setRange(0.08, 0.40)
        self.spn_curb.setSingleStep(0.01)
        self.spn_curb.setDecimals(2)
        self.spn_curb.valueChanged.connect(self._on_edited)
        f_ldw.addRow("Cao độ bó vỉa 3D (m):", self.spn_curb)
        root.addWidget(grp_ldw)

        self.btn_restore = QPushButton("↺ Khôi phục chuẩn ISO gốc")
        self.btn_restore.clicked.connect(self._on_restore_iso)
        root.addWidget(self.btn_restore)
        root.addStretch(1)

        self.sync_from_yaml(self.config_manager.get_snapshot().yaml_dict)

    def sync_from_yaml(self, ycfg: Dict[str, Any]) -> None:
        self._syncing = True
        try:
            saf = ycfg["safety_iso_thresholds"]
            self.spn_caut.setValue(float(saf["fcw_ttc_caution_s"]))
            self.spn_crit.setValue(float(saf["fcw_ttc_critical_s"]))
            self.spn_ldw.setValue(float(saf["ldw_offset_thresh_m"]))
            self.spn_persist.setValue(float(saf.get("ldw_persist_time_s", 0.40)))
            self.spn_curb.setValue(float(saf.get("curb_elevation_thresh_m", 0.14)))
        finally:
            self._syncing = False

    def _on_edited(self) -> None:
        if self._syncing:
            return
        self.config_manager.update_values(
            {
                "safety_iso_thresholds": {
                    "fcw_ttc_caution_s": float(self.spn_caut.value()),
                    "fcw_ttc_critical_s": float(self.spn_crit.value()),
                    "ldw_offset_thresh_m": float(self.spn_ldw.value()),
                    "ldw_persist_time_s": float(self.spn_persist.value()),
                    "curb_elevation_thresh_m": float(self.spn_curb.value()),
                }
            }
        )
        # Re-sync in case schema validator clamped critical < caution - 0.20s
        self.sync_from_yaml(self.config_manager.get_snapshot().yaml_dict)
        self.thresholds_changed.emit()

    def _on_restore_iso(self) -> None:
        self.config_manager.update_values(
            {"safety_iso_thresholds": dict(DEFAULT_ADAS_YAML["safety_iso_thresholds"])}
        )
        self.sync_from_yaml(self.config_manager.get_snapshot().yaml_dict)
        self.thresholds_changed.emit()


__all__ = ["SafetyISOPanel"]
