"""
`adas_app/ui/panels/hud_layers_panel.py` — Tab 3 `[HUD]`: 4 Presets & Independent In-Lane / Out-of-Lane Switches
================================================================================================================
Implements Section 5.2 (Tab 3) & Section 5.4 of:
`/KLTN-ADAS/reference/DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md`
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from PySide6.QtCore import Signal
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


class HUDLayersPanel(QWidget):
    """Tab 3 `[HUD]`: Multi-preset selector + independent `[EGO]` / `[OUT]` / 8-row stack toggles."""

    hud_changed = Signal()

    def __init__(self, config_manager: ADASConfigManager, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.config_manager = config_manager
        self._syncing = False
        self._checkboxes: Dict[str, QCheckBox] = {}

        root = QVBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(8)

        # 1. 4 Quick Preset Buttons
        grp_pre = QGroupBox("4 CHẾ ĐỘ HIỂN THỊ NHANH (PHÍM 1..4)")
        grid_p = QGridLayout(grp_pre)
        self._preset_btns: Dict[str, QPushButton] = {}
        presets = [
            ("DRIVER_MINIMAL", "1. Tối giản"),
            ("ADAS_STANDARD", "2. Tiêu chuẩn"),
            ("ENGINEERING_FULL", "3. Kỹ thuật đầy đủ"),
            ("CUSTOM", "4. Tùy chỉnh"),
        ]
        for idx, (p_key, label) in enumerate(presets):
            btn = QPushButton(label)
            btn.setCheckable(True)
            btn.clicked.connect(lambda _c=False, k=p_key: self.apply_preset(k))
            self._preset_btns[p_key] = btn
            grid_p.addWidget(btn, idx // 2, idx % 2)
        root.addWidget(grp_pre)

        # 2. Independent In-Lane [EGO] vs Out-of-Lane [OUT] & 8-Row Stack Group
        grp_obj = QGroupBox("KHOẢNG CÁCH 3D & CỘT MỤC TIÊU (E / O / T)")
        obj_lay = QVBoxLayout(grp_obj)
        self._add_toggle(obj_lay, "show_in_lane_objects_dist", "Object Trong làn [EGO] + TTC màu ISO (Phím E)")
        self._add_toggle(obj_lay, "show_out_of_lane_objects_dist", "Object Ngoài làn [OUT] cảnh giới sườn (Phím O)")
        self._add_toggle(obj_lay, "show_right_target_stack", "Cột danh sách mục tiêu động <= 8 dòng (Phím T)")

        sort_row = QHBoxLayout()
        sort_row.addWidget(QLabel("Thứ tự cột:"))
        self.cmb_sort = QComboBox()
        self.cmb_sort.addItem("Ghim Lead EGO + Gần -> Xa", "PIN_LEAD_THEN_NEAR_TO_FAR")
        self.cmb_sort.addItem("Gần -> Xa", "NEAR_TO_FAR")
        self.cmb_sort.addItem("Xa -> Gần", "FAR_TO_NEAR")
        self.cmb_sort.currentIndexChanged.connect(self._on_sort_changed)
        sort_row.addWidget(self.cmb_sort, 1)
        obj_lay.addLayout(sort_row)
        root.addWidget(grp_obj)

        # 3. Lane & Corridor Layers
        grp_lane = QGroupBox("VẠCH LÀN & THẢM HÀNH LANG CLOTHOID")
        lane_lay = QVBoxLayout(grp_lane)
        self._add_toggle(lane_lay, "show_physical_lane_1", "Vạch vật lý trái (Lane 1)")
        self._add_toggle(lane_lay, "show_physical_lane_2", "Vạch vật lý phải (Lane 2)")
        self._add_toggle(lane_lay, "show_virtual_lane_2", "Biên ảo độ sâu (Virtual Lane 2)")
        self._add_toggle(lane_lay, "show_ego_corridor_fill", "Tô nền thảm hành lang an toàn")
        self._add_toggle(lane_lay, "show_ego_corridor_borders", "Đường biên an toàn L / R")
        self._add_toggle(lane_lay, "show_clothoid_centerline", "Đường tâm quỹ đạo Clothoid")
        root.addWidget(grp_lane)

        # 4. Telemetry & Audio Warnings
        grp_info = QGroupBox("THÔNG TIN & CẢNH BÁO ISO")
        info_lay = QVBoxLayout(grp_info)
        self._add_toggle(info_lay, "show_top_telemetry_banner", "Banner kỹ thuật 2 tầng trên đỉnh")
        self._add_toggle(info_lay, "show_kinematics_overlay", "Hộp tốc độ & bán kính cua gọn")
        self._add_toggle(info_lay, "show_iso_warning_badges", "Huy hiệu cảnh báo [FCW | LDW]")
        self._add_toggle(info_lay, "enable_audio_alerts", "Âm thanh cảnh báo khẩn cấp (Phím M)")
        root.addWidget(grp_info)

        root.addStretch(1)
        self.sync_from_yaml(self.config_manager.get_snapshot().yaml_dict)

    def _add_toggle(self, layout: QVBoxLayout, key: str, label: str) -> None:
        chk = QCheckBox(label)
        chk.toggled.connect(lambda val, k=key: self._on_layer_toggled(k, val))
        self._checkboxes[key] = chk
        layout.addWidget(chk)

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
