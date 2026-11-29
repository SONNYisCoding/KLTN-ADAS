"""
`adas_app/ui/panels/calibration_panel.py` — Tab 2 `[Calib / Cân chỉnh]`: Auto-FOE & Extrinsic/Vehicle Calibration
=================================================================================================================
Implements Section 5.2 (Tab 2) with hot-swappable `I18nManager` localization (`retranslate_ui`) and clean layout.
"""

from __future__ import annotations

from typing import Any, Dict, Optional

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
from adas_app.ui.i18n import I18nManager, get_i18n


class CalibrationPanel(QWidget):
    """Tab 2 `[Calib / Cân chỉnh]`: Interactive FOE/Horizon/Hood calibration & vehicle dimensions."""

    start_foe_requested = Signal()
    visual_changed = Signal()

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
        root.setSpacing(8)

        # Group 1: Auto-FOE Online Calibrator
        self.grp_foe = QGroupBox()
        foe_lay = QVBoxLayout(self.grp_foe)
        foe_lay.setSpacing(7)
        self.chk_guides = QCheckBox()
        self.chk_guides.setCursor(Qt.CursorShape.PointingHandCursor)
        self.chk_guides.toggled.connect(self._on_guides_toggled)
        foe_lay.addWidget(self.chk_guides)

        self.btn_auto_foe = QPushButton()
        self.btn_auto_foe.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_auto_foe.clicked.connect(self.start_foe_requested.emit)
        foe_lay.addWidget(self.btn_auto_foe)

        self.prg_foe = QProgressBar()
        self.prg_foe.setRange(0, 100)
        self.prg_foe.setValue(100)
        foe_lay.addWidget(self.prg_foe)
        self.lbl_hint = QLabel()
        self.lbl_hint.setStyleSheet("color: #94A3B8; font-size: 11px;")
        foe_lay.addWidget(self.lbl_hint)
        root.addWidget(self.grp_foe)

        # Group 2: Extrinsics & Vehicle Sliders
        self.grp_ext = QGroupBox()
        form = QFormLayout(self.grp_ext)
        form.setHorizontalSpacing(8)
        form.setVerticalSpacing(7)

        self.lbl_horizon = QLabel()
        self.sld_horizon = QSlider(Qt.Orientation.Horizontal)
        self.spn_horizon = QDoubleSpinBox()
        self.spn_horizon.setDecimals(1)
        form.addRow(
            self.lbl_horizon,
            self._pair_slider_spin_float(self.sld_horizon, self.spn_horizon, 40.0, 1500.0, 1.0, self._on_extrinsics_edited),
        )

        self.lbl_foe_x = QLabel()
        self.sld_foe_x = QSlider(Qt.Orientation.Horizontal)
        self.spn_foe_x = QDoubleSpinBox()
        self.spn_foe_x.setDecimals(1)
        form.addRow(
            self.lbl_foe_x,
            self._pair_slider_spin_float(self.sld_foe_x, self.spn_foe_x, 100.0, 3200.0, 1.0, self._on_extrinsics_edited),
        )

        self.lbl_hood = QLabel()
        self.sld_hood = QSlider(Qt.Orientation.Horizontal)
        self.spn_hood = QSpinBox()
        self.sld_hood.setRange(144, 2160)
        self.spn_hood.setRange(144, 2160)
        self.sld_hood.valueChanged.connect(lambda v: self.spn_hood.setValue(v))
        self.spn_hood.valueChanged.connect(lambda v: (self.sld_hood.setValue(v), self._on_extrinsics_edited()))
        hood_row = QHBoxLayout()
        hood_row.setSpacing(6)
        hood_row.addWidget(self.sld_hood, 1)
        hood_row.addWidget(self.spn_hood)
        form.addRow(self.lbl_hood, hood_row)

        self.lbl_h_cam = QLabel()
        self.spn_h_cam = QDoubleSpinBox()
        self.spn_h_cam.setRange(0.80, 3.20)
        self.spn_h_cam.setSingleStep(0.02)
        self.spn_h_cam.setDecimals(2)
        self.spn_h_cam.valueChanged.connect(self._on_extrinsics_edited)
        form.addRow(self.lbl_h_cam, self.spn_h_cam)

        self.lbl_w_ego = QLabel()
        self.spn_w_ego = QDoubleSpinBox()
        self.spn_w_ego.setRange(1.40, 2.60)
        self.spn_w_ego.setSingleStep(0.02)
        self.spn_w_ego.setDecimals(2)
        self.spn_w_ego.valueChanged.connect(self._on_extrinsics_edited)
        form.addRow(self.lbl_w_ego, self.spn_w_ego)

        self.lbl_x_off = QLabel()
        self.spn_x_off = QDoubleSpinBox()
        self.spn_x_off.setRange(-0.80, 0.80)
        self.spn_x_off.setSingleStep(0.01)
        self.spn_x_off.setDecimals(3)
        self.spn_x_off.valueChanged.connect(self._on_extrinsics_edited)
        form.addRow(self.lbl_x_off, self.spn_x_off)

        self.lbl_hfov = QLabel()
        hfov_row = QHBoxLayout()
        hfov_row.setSpacing(6)
        self.spn_hfov = QDoubleSpinBox()
        self.spn_hfov.setRange(35.0, 140.0)
        self.spn_hfov.setValue(78.0)
        self.btn_est_f = QPushButton()
        self.btn_est_f.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_est_f.clicked.connect(self._on_estimate_focal)
        hfov_row.addWidget(self.spn_hfov, 1)
        hfov_row.addWidget(self.btn_est_f)
        form.addRow(self.lbl_hfov, hfov_row)

        root.addWidget(self.grp_ext)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)
        self.btn_save = QPushButton()
        self.btn_reset = QPushButton()
        self.btn_save.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_reset.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_save.clicked.connect(self.config_manager.flush_now)
        self.btn_reset.clicked.connect(self._on_reset_defaults)
        btn_row.addWidget(self.btn_save, 1)
        btn_row.addWidget(self.btn_reset, 1)
        root.addLayout(btn_row)
        root.addStretch(1)

        self.retranslate_ui()
        self.sync_from_yaml(self.config_manager.get_snapshot().yaml_dict)

    def retranslate_ui(self) -> None:
        tr = self.i18n.tr
        self.grp_foe.setTitle(tr("calib_panel.grp_foe"))
        self.chk_guides.setText(tr("calib_panel.chk_guides"))
        self.chk_guides.setToolTip(tr("calib_panel.chk_guides_tip"))
        self.btn_auto_foe.setText(tr("calib_panel.btn_auto_foe"))
        self.lbl_hint.setText(tr("calib_panel.lbl_foe_hint"))

        self.grp_ext.setTitle(tr("calib_panel.grp_ext"))
        self.lbl_horizon.setText(tr("calib_panel.lbl_horizon"))
        self.lbl_foe_x.setText(tr("calib_panel.lbl_foe_x"))
        self.lbl_hood.setText(tr("calib_panel.lbl_hood"))
        self.lbl_h_cam.setText(tr("calib_panel.lbl_h_cam"))
        self.lbl_w_ego.setText(tr("calib_panel.lbl_w_ego"))
        self.lbl_x_off.setText(tr("calib_panel.lbl_x_off"))
        self.lbl_hfov.setText(tr("calib_panel.lbl_hfov"))
        self.btn_est_f.setText(tr("calib_panel.btn_est_f"))
        self.btn_est_f.setToolTip(tr("calib_panel.btn_est_f_tip"))
        self.btn_save.setText(tr("calib_panel.btn_save"))
        self.btn_reset.setText(tr("calib_panel.btn_reset"))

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
        row.setSpacing(6)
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
