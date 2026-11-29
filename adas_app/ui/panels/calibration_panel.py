"""
`adas_app/ui/panels/calibration_panel.py` — Tab 2 `[Calib]`: Auto-FOE & Extrinsic/Vehicle Calibration
=====================================================================================================
Implements Section 5.2 (Tab 2) of `/KLTN-ADAS/reference/DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md`.
"""

from __future__ import annotations

from typing import Dict, Any, Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QDoubleSpinBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QSlider,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from adas_app.core.adas_config_hud import DEFAULT_ADAS_YAML
from adas_app.core.config_manager import ADASConfigManager, estimate_focal_px_from_hfov


class CalibrationPanel(QWidget):
    """Tab 2 `[Calib]`: Interactive FOE/Horizon/Hood calibration & vehicle dimensions."""

    start_foe_requested = Signal()
    visual_changed = Signal()

    def __init__(self, config_manager: ADASConfigManager, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.config_manager = config_manager
        self._syncing = False

        root = QVBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(8)

        # Group 1: Auto-FOE Online Calibrator
        grp_foe = QGroupBox("CÂN CHỈNH ĐIỂM TỤ AUTO-FOE")
        foe_lay = QVBoxLayout(grp_foe)
        self.chk_guides = QCheckBox("Hiện đường dẫn hướng cân chỉnh (Phím C)")
        self.chk_guides.toggled.connect(self._on_guides_toggled)
        foe_lay.addWidget(self.chk_guides)

        self.btn_auto_foe = QPushButton("🎯 Bắt đầu Auto-FOE")
        self.btn_auto_foe.clicked.connect(self.start_foe_requested.emit)
        foe_lay.addWidget(self.btn_auto_foe)

        self.prg_foe = QProgressBar()
        self.prg_foe.setRange(0, 100)
        self.prg_foe.setValue(100)
        foe_lay.addWidget(self.prg_foe)
        lbl_hint = QLabel("(Chạy thẳng >= 13 km/h để hội tụ tự động)")
        lbl_hint.setStyleSheet("color: #94A3B8; font-size: 11px;")
        foe_lay.addWidget(lbl_hint)
        root.addWidget(grp_foe)

        # Group 2: Extrinsics & Vehicle Sliders
        grp_ext = QGroupBox("TINH CHỈNH TRỰC QUAN & XE")
        form = QFormLayout(grp_ext)

        self.sld_horizon = QSlider(Qt.Orientation.Horizontal)
        self.spn_horizon = QDoubleSpinBox()
        self.spn_horizon.setDecimals(1)
        form.addRow("Chân trời Y (px):", self._pair_slider_spin_float(self.sld_horizon, self.spn_horizon, 40.0, 1500.0, 1.0, self._on_extrinsics_edited))

        self.sld_foe_x = QSlider(Qt.Orientation.Horizontal)
        self.spn_foe_x = QDoubleSpinBox()
        self.spn_foe_x.setDecimals(1)
        form.addRow("Tâm ngang FOE X:", self._pair_slider_spin_float(self.sld_foe_x, self.spn_foe_x, 100.0, 3200.0, 1.0, self._on_extrinsics_edited))

        self.sld_hood = QSlider(Qt.Orientation.Horizontal)
        self.spn_hood = QSpinBox()
        self.sld_hood.setRange(144, 2160)
        self.spn_hood.setRange(144, 2160)
        self.sld_hood.valueChanged.connect(lambda v: self.spn_hood.setValue(v))
        self.spn_hood.valueChanged.connect(lambda v: (self.sld_hood.setValue(v), self._on_extrinsics_edited()))
        hood_row = QHBoxLayout()
        hood_row.addWidget(self.sld_hood, 1)
        hood_row.addWidget(self.spn_hood)
        form.addRow("Cắt nắp capo Y:", hood_row)

        self.spn_h_cam = QDoubleSpinBox()
        self.spn_h_cam.setRange(0.80, 3.20)
        self.spn_h_cam.setSingleStep(0.02)
        self.spn_h_cam.setDecimals(2)
        self.spn_h_cam.valueChanged.connect(self._on_extrinsics_edited)
        form.addRow("Cao độ h_cam (m):", self.spn_h_cam)

        self.spn_w_ego = QDoubleSpinBox()
        self.spn_w_ego.setRange(1.40, 2.60)
        self.spn_w_ego.setSingleStep(0.02)
        self.spn_w_ego.setDecimals(2)
        self.spn_w_ego.valueChanged.connect(self._on_extrinsics_edited)
        form.addRow("Bề rộng xe (m):", self.spn_w_ego)

        self.spn_x_off = QDoubleSpinBox()
        self.spn_x_off.setRange(-0.80, 0.80)
        self.spn_x_off.setSingleStep(0.01)
        self.spn_x_off.setDecimals(3)
        self.spn_x_off.valueChanged.connect(self._on_extrinsics_edited)
        form.addRow("Lệch ngang cam (m):", self.spn_x_off)

        hfov_row = QHBoxLayout()
        self.spn_hfov = QDoubleSpinBox()
        self.spn_hfov.setRange(35.0, 140.0)
        self.spn_hfov.setValue(78.0)
        self.btn_est_f = QPushButton("Ước lượng f_u")
        self.btn_est_f.clicked.connect(self._on_estimate_focal)
        hfov_row.addWidget(self.spn_hfov)
        hfov_row.addWidget(self.btn_est_f)
        form.addRow("HFOV (độ):", hfov_row)

        root.addWidget(grp_ext)

        btn_row = QHBoxLayout()
        self.btn_save = QPushButton("💾 Lưu vào YAML")
        self.btn_reset = QPushButton("↺ Mặc định")
        self.btn_save.clicked.connect(self.config_manager.flush_now)
        self.btn_reset.clicked.connect(self._on_reset_defaults)
        btn_row.addWidget(self.btn_save)
        btn_row.addWidget(self.btn_reset)
        root.addLayout(btn_row)
        root.addStretch(1)

        self.sync_from_yaml(self.config_manager.get_snapshot().yaml_dict)

    @staticmethod
    def _pair_slider_spin_float(
        sld: QSlider,
        spn: QDoubleSpinBox,
        lo: float,
        hi: float,
        scale: float,
        cb: Any,
    ) -> QHBoxLayout:
        sld.setRange(int(round(lo / scale)), int(round(hi / scale)))
        spn.setRange(lo, hi)
        sld.valueChanged.connect(lambda iv: spn.setValue(iv * scale))
        spn.valueChanged.connect(lambda fv: (sld.setValue(int(round(fv / scale))), cb()))
        row = QHBoxLayout()
        row.addWidget(sld, 1)
        row.addWidget(spn)
        return row

    def sync_from_yaml(self, ycfg: Dict[str, Any]) -> None:
        self._syncing = True
        try:
            chw = ycfg["camera_hardware"]
            ext = ycfg["mounting_extrinsics"]
            veh = ycfg["vehicle_kinematics"]
            layers = ycfg["hud_display"].get("layers", {})
            img_w = int(chw["img_w"])
            img_h = int(chw["img_h"])

            self.sld_horizon.setRange(int(0.15 * img_h), int(0.72 * img_h))
            self.spn_horizon.setRange(0.15 * img_h, 0.72 * img_h)
            self.sld_foe_x.setRange(int(0.20 * img_w), int(0.80 * img_w))
            self.spn_foe_x.setRange(0.20 * img_w, 0.80 * img_w)
            self.sld_hood.setRange(int(0.60 * img_h), img_h)
            self.spn_hood.setRange(int(0.60 * img_h), img_h)

            self.chk_guides.setChecked(bool(layers.get("show_calibration_guides", False)))
            self.spn_horizon.setValue(float(ext["horizon_y_px"]))
            self.spn_foe_x.setValue(float(ext.get("calibrated_foe_x_px", chw["c_u_px"])))
            self.spn_hood.setValue(int(ext["hood_cutoff_y_px"]))
            self.spn_h_cam.setValue(float(ext["h_cam_m"]))
            self.spn_w_ego.setValue(float(veh["vehicle_width_m"]))
            self.spn_x_off.setValue(float(ext.get("x_cam_to_ego_m", 0.062)))
            self.prg_foe.setValue(int(round(float(ext.get("calibration_confidence_pct", 100.0)))))
        finally:
            self._syncing = False

    def update_foe_progress(self, foe_x: float, horizon_y: float, conf_pct: float) -> None:
        self.prg_foe.setValue(int(round(conf_pct)))
        if conf_pct >= 100.0:
            self.sync_from_yaml(self.config_manager.get_snapshot().yaml_dict)
        _ = foe_x, horizon_y

    def _on_guides_toggled(self, checked: bool) -> None:
        if self._syncing:
            return
        self.config_manager.update_values(
            {"hud_display": {"preset_mode": "CUSTOM", "layers": {"show_calibration_guides": bool(checked)}}}
        )
        self.visual_changed.emit()

    def _on_extrinsics_edited(self) -> None:
        if self._syncing:
            return
        self.config_manager.update_values(
            {
                "mounting_extrinsics": {
                    "horizon_y_px": float(self.spn_horizon.value()),
                    "calibrated_foe_x_px": float(self.spn_foe_x.value()),
                    "hood_cutoff_y_px": int(self.spn_hood.value()),
                    "h_cam_m": float(self.spn_h_cam.value()),
                    "x_cam_to_ego_m": float(self.spn_x_off.value()),
                },
                "vehicle_kinematics": {
                    "vehicle_width_m": float(self.spn_w_ego.value()),
                },
            }
        )
        self.visual_changed.emit()

    def _on_estimate_focal(self) -> None:
        snap = self.config_manager.get_snapshot()
        w = int(snap.yaml_dict["camera_hardware"]["img_w"])
        fu = estimate_focal_px_from_hfov(w, float(self.spn_hfov.value()))
        self.config_manager.update_values({"camera_hardware": {"f_u_px": fu, "f_v_px": fu}})
        self.visual_changed.emit()

    def _on_reset_defaults(self) -> None:
        self.config_manager.update_values(
            {
                "mounting_extrinsics": dict(DEFAULT_ADAS_YAML["mounting_extrinsics"]),
                "vehicle_kinematics": dict(DEFAULT_ADAS_YAML["vehicle_kinematics"]),
            }
        )
        self.sync_from_yaml(self.config_manager.get_snapshot().yaml_dict)
        self.visual_changed.emit()


__all__ = ["CalibrationPanel"]
