"""
`adas_app/ui/panels/hud_layers_panel.py` — Tab 3 `[HUD]`: 4 Presets & Independent In-Lane / Out-of-Lane Switches
================================================================================================================
Implements Section 5.2 (Tab 3) & Section 5.4 with hot-swappable `I18nManager` localization (`retranslate_ui`).
"""

from __future__ import annotations

from typing import Any, Dict, Optional, Tuple

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from adas_app.core.adas_config_hud import HUD_PRESET_TABLE, _deep_merge
from adas_app.core.config_manager import ADASConfigManager
from adas_app.ui.i18n import I18nManager, get_i18n


class HUDLayersPanel(QWidget):
    """Tab 3 `[HUD]`: Multi-preset selector + independent `[EGO]` / `[OUT]` / 8-row stack toggles."""

    hud_changed = Signal()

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
        self._checkboxes: Dict[str, QCheckBox] = {}
        self._chk_i18n_keys: Dict[str, Tuple[str, Optional[str]]] = {}

        root = QVBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(8)

        # 1. 4 Quick Preset Buttons
        self.grp_pre = QGroupBox()
        grid_p = QGridLayout(self.grp_pre)
        grid_p.setSpacing(6)
        self._preset_btns: Dict[str, QPushButton] = {}
        presets = [
            ("DRIVER_MINIMAL", "hud_panel.btn_p1"),
            ("ADAS_STANDARD", "hud_panel.btn_p2"),
            ("ENGINEERING_FULL", "hud_panel.btn_p3"),
            ("CUSTOM", "hud_panel.btn_p4"),
        ]
        self._preset_i18n_keys: Dict[str, str] = {}
        for idx, (p_key, i18n_k) in enumerate(presets):
            btn = QPushButton()
            btn.setCheckable(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _c=False, k=p_key: self.apply_preset(k))
            self._preset_btns[p_key] = btn
            self._preset_i18n_keys[p_key] = i18n_k
            grid_p.addWidget(btn, idx // 2, idx % 2)
        root.addWidget(self.grp_pre)

        # 2. Independent In-Lane [EGO] vs Out-of-Lane [OUT] & 8-Row Stack Group
        self.grp_obj = QGroupBox()
        obj_lay = QVBoxLayout(self.grp_obj)
        obj_lay.setSpacing(6)
        self._add_toggle(obj_lay, "show_in_lane_objects_dist", "hud_panel.chk_ego", "hud_panel.chk_ego_tip")
        self._add_toggle(obj_lay, "show_out_of_lane_objects_dist", "hud_panel.chk_out", "hud_panel.chk_out_tip")
        self._add_toggle(obj_lay, "show_right_target_stack", "hud_panel.chk_stack", "hud_panel.chk_stack_tip")

        sort_row = QHBoxLayout()
        sort_row.setSpacing(6)
        self.lbl_sort = QLabel()
        sort_row.addWidget(self.lbl_sort)
        self.cmb_sort = QComboBox()
        self.cmb_sort.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.cmb_sort.setMinimumContentsLength(10)
        self.cmb_sort.setCursor(Qt.CursorShape.PointingHandCursor)
        for scode in ("PIN_LEAD_THEN_NEAR_TO_FAR", "NEAR_TO_FAR", "FAR_TO_NEAR"):
            self.cmb_sort.addItem(scode, scode)
        self.cmb_sort.currentIndexChanged.connect(self._on_sort_changed)
        sort_row.addWidget(self.cmb_sort, 1)
        obj_lay.addLayout(sort_row)
        root.addWidget(self.grp_obj)

        # 3. Lane & Corridor Layers
        self.grp_lane = QGroupBox()
        lane_lay = QVBoxLayout(self.grp_lane)
        lane_lay.setSpacing(6)
        self._add_toggle(lane_lay, "show_physical_lane_1", "hud_panel.chk_l1")
        self._add_toggle(lane_lay, "show_physical_lane_2", "hud_panel.chk_l2")
        self._add_toggle(lane_lay, "show_virtual_lane_2", "hud_panel.chk_vl2")
        self._add_toggle(lane_lay, "show_ego_corridor_fill", "hud_panel.chk_fill")
        self._add_toggle(lane_lay, "show_ego_corridor_borders", "hud_panel.chk_borders")
        self._add_toggle(lane_lay, "show_clothoid_centerline", "hud_panel.chk_center")
        root.addWidget(self.grp_lane)

        # 4. Telemetry & Audio Warnings
        self.grp_info = QGroupBox()
        info_lay = QVBoxLayout(self.grp_info)
        info_lay.setSpacing(6)
        self._add_toggle(info_lay, "show_top_telemetry_banner", "hud_panel.chk_banner")
        self._add_toggle(info_lay, "show_kinematics_overlay", "hud_panel.chk_kin")
        self._add_toggle(info_lay, "show_iso_warning_badges", "hud_panel.chk_badges")
        self._add_toggle(info_lay, "enable_audio_alerts", "hud_panel.chk_audio")
        root.addWidget(self.grp_info)

        root.addStretch(1)
        self.retranslate_ui()
        self.sync_from_yaml(self.config_manager.get_snapshot().yaml_dict)

    def _add_toggle(self, layout: QVBoxLayout, key: str, label_i18n: str, tip_i18n: Optional[str] = None) -> None:
        chk = QCheckBox()
        chk.setCursor(Qt.CursorShape.PointingHandCursor)
        chk.toggled.connect(lambda val, k=key: self._on_layer_toggled(k, val))
        self._checkboxes[key] = chk
        self._chk_i18n_keys[key] = (label_i18n, tip_i18n)
        layout.addWidget(chk)

    def retranslate_ui(self) -> None:
        tr = self.i18n.tr
        self.grp_pre.setTitle(tr("hud_panel.grp_presets"))
        for p_key, btn in self._preset_btns.items():
            btn.setText(tr(self._preset_i18n_keys[p_key]))

        self.grp_obj.setTitle(tr("hud_panel.grp_objects"))
        self.grp_lane.setTitle(tr("hud_panel.grp_lanes"))
        self.grp_info.setTitle(tr("hud_panel.grp_info"))

        for key, chk in self._checkboxes.items():
            lbl_k, tip_k = self._chk_i18n_keys[key]
            chk.setText(tr(lbl_k))
            if tip_k:
                chk.setToolTip(tr(tip_k))

        self.lbl_sort.setText(tr("hud_panel.lbl_sort"))
        sort_labels = {
            "PIN_LEAD_THEN_NEAR_TO_FAR": tr("hud_panel.sort_pin"),
            "NEAR_TO_FAR": tr("hud_panel.sort_near"),
            "FAR_TO_NEAR": tr("hud_panel.sort_far"),
        }
        for i in range(self.cmb_sort.count()):
            scode = str(self.cmb_sort.itemData(i))
            if scode in sort_labels:
                self.cmb_sort.setItemText(i, sort_labels[scode])

    def apply_preset(self, preset_mode: str) -> None:
        if preset_mode == "CUSTOM":
            self.config_manager.set_key("hud_display.preset_mode", "CUSTOM")
        else:
            self.config_manager.apply_hud_preset(preset_mode)
        self.sync_from_yaml(self.config_manager.get_snapshot().yaml_dict)
        self.hud_changed.emit()

    def _on_layer_toggled(self, key: str, value: bool) -> None:
        if self._syncing:
            return
        snap = self.config_manager.get_snapshot()
        cur_mode = str(snap.yaml_dict["hud_display"].get("preset_mode", "ENGINEERING_FULL")).upper()
        base_layers = (
            dict(HUD_PRESET_TABLE[cur_mode])
            if cur_mode in HUD_PRESET_TABLE
            else dict(snap.yaml_dict["hud_display"].get("layers", {}))
        )
        base_layers[key] = bool(value)
        self.config_manager.update_values(
            {"hud_display": {"preset_mode": "CUSTOM", "layers": base_layers}}
        )
        self.sync_from_yaml(self.config_manager.get_snapshot().yaml_dict)
        self.hud_changed.emit()

    def _on_sort_changed(self) -> None:
        if self._syncing:
            return
        smode = str(self.cmb_sort.currentData())
        self.config_manager.update_values(
            {"hud_display": {"layers": {"target_stack_sort_mode": smode}}}
        )
        self.hud_changed.emit()

    def sync_from_yaml(self, ycfg: Dict[str, Any]) -> None:
        self._syncing = True
        try:
            hud = ycfg["hud_display"]
            pmode = str(hud.get("preset_mode", "ENGINEERING_FULL")).upper()
            eff_layers = (
                _deep_merge(hud.get("layers", {}), HUD_PRESET_TABLE[pmode])
                if pmode in HUD_PRESET_TABLE
                else hud.get("layers", {})
            )
            for k, btn in self._preset_btns.items():
                btn.setChecked(k == pmode)
            for k, chk in self._checkboxes.items():
                chk.setChecked(bool(eff_layers.get(k, True)))
            smode = str(hud.get("layers", {}).get("target_stack_sort_mode", "PIN_LEAD_THEN_NEAR_TO_FAR"))
            idx = self.cmb_sort.findData(smode)
            if idx >= 0:
                self.cmb_sort.setCurrentIndex(idx)
        finally:
            self._syncing = False


__all__ = ["HUDLayersPanel"]
