"""
`adas_app/ui/panels/safety_iso_panel.py` — Tab 4 `[Safety / An toàn]`: ISO 15623 (FCW) & ISO 17361 (LDW)
========================================================================================================
Implements Section 5.2 (Tab 4) with hot-swappable `I18nManager` localization (`retranslate_ui`).
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QDoubleSpinBox,
    QFormLayout,
    QGroupBox,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from adas_app.core.adas_config_hud import DEFAULT_ADAS_YAML
from adas_app.core.config_manager import ADASConfigManager
from adas_app.ui.i18n import I18nManager, get_i18n


class SafetyISOPanel(QWidget):
    """Tab 4 `[Safety / An toàn]`: Clamped safety thresholds enforcing `fcw_ttc_critical_s < fcw_ttc_caution_s`."""

    thresholds_changed = Signal()

    def __init__(
        self,
        config_manager: ADASConfigManager,
        i18n: Optional[I18nManager] = None,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)
        self.config_manager = config_manager
        self.i18n = i18n or get_i18n()
        self._syncing = False

        root = QVBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(10)

        self.grp_fcw = QGroupBox()
        f_fcw = QFormLayout(self.grp_fcw)
        f_fcw.setHorizontalSpacing(8)
        f_fcw.setVerticalSpacing(8)

        self.lbl_crit = QLabel()
        self.spn_crit = QDoubleSpinBox()
        self.spn_crit.setRange(0.80, 2.20)
        self.spn_crit.setSingleStep(0.05)
        self.spn_crit.setDecimals(2)
        self.spn_crit.valueChanged.connect(self._on_edited)
        f_fcw.addRow(self.lbl_crit, self.spn_crit)

        self.lbl_caut = QLabel()
        self.spn_caut = QDoubleSpinBox()
        self.spn_caut.setRange(1.80, 4.00)
        self.spn_caut.setSingleStep(0.05)
        self.spn_caut.setDecimals(2)
        self.spn_caut.valueChanged.connect(self._on_edited)
        f_fcw.addRow(self.lbl_caut, self.spn_caut)
        root.addWidget(self.grp_fcw)

        self.grp_ldw = QGroupBox()
        f_ldw = QFormLayout(self.grp_ldw)
        f_ldw.setHorizontalSpacing(8)
        f_ldw.setVerticalSpacing(8)

        self.lbl_ldw = QLabel()
        self.spn_ldw = QDoubleSpinBox()
        self.spn_ldw.setRange(0.35, 1.20)
        self.spn_ldw.setSingleStep(0.05)
        self.spn_ldw.setDecimals(2)
        self.spn_ldw.valueChanged.connect(self._on_edited)
        f_ldw.addRow(self.lbl_ldw, self.spn_ldw)

        self.lbl_persist = QLabel()
        self.spn_persist = QDoubleSpinBox()
        self.spn_persist.setRange(0.10, 1.50)
        self.spn_persist.setSingleStep(0.05)
        self.spn_persist.setDecimals(2)
        self.spn_persist.valueChanged.connect(self._on_edited)
        f_ldw.addRow(self.lbl_persist, self.spn_persist)

        self.lbl_curb = QLabel()
        self.spn_curb = QDoubleSpinBox()
        self.spn_curb.setRange(0.08, 0.40)
        self.spn_curb.setSingleStep(0.01)
        self.spn_curb.setDecimals(2)
        self.spn_curb.valueChanged.connect(self._on_edited)
        f_ldw.addRow(self.lbl_curb, self.spn_curb)
        root.addWidget(self.grp_ldw)

        self.btn_restore = QPushButton()
        self.btn_restore.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_restore.clicked.connect(self._on_restore_iso)
        root.addWidget(self.btn_restore)
        root.addStretch(1)

        self.retranslate_ui()
        self.sync_from_yaml(self.config_manager.get_snapshot().yaml_dict)

    def retranslate_ui(self) -> None:
        tr = self.i18n.tr
        self.grp_fcw.setTitle(tr("safety_panel.grp_fcw"))
        self.lbl_crit.setText(tr("safety_panel.lbl_crit"))
        self.lbl_caut.setText(tr("safety_panel.lbl_caut"))
        self.grp_ldw.setTitle(tr("safety_panel.grp_ldw"))
        self.lbl_ldw.setText(tr("safety_panel.lbl_ldw"))
        self.lbl_persist.setText(tr("safety_panel.lbl_persist"))
        self.lbl_curb.setText(tr("safety_panel.lbl_curb"))
        self.btn_restore.setText(tr("safety_panel.btn_restore"))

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
        self.sync_from_yaml(self.config_manager.get_snapshot().yaml_dict)
        self.thresholds_changed.emit()

    def _on_restore_iso(self) -> None:
        self.config_manager.update_values(
            {"safety_iso_thresholds": dict(DEFAULT_ADAS_YAML["safety_iso_thresholds"])}
        )
        self.sync_from_yaml(self.config_manager.get_snapshot().yaml_dict)
        self.thresholds_changed.emit()


__all__ = ["SafetyISOPanel"]
