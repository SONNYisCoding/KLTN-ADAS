"""
`adas_app/ui/panels/source_hw_panel.py` — Tab 1 `[Source / Nguồn]`: Input Source, GPU Backend & Latency Budget
==============================================================================================================
Implements Section 5.2 (Tab 1) with hot-swappable `I18nManager` localization (`retranslate_ui`).
"""

from __future__ import annotations

from typing import Dict, Optional

from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from adas_app.core.config_manager import ADASConfigManager
from adas_app.core.contracts import SourceConfig, TimingBreakdownRecord
from adas_app.ui.i18n import I18nManager, get_i18n


class LatencyBudgetBarWidget(QWidget):
    """Real-time stacked horizontal latency bar comparing `Det+ByT+Dep+TTC+Lan+Fus` against `35.0 ms` budget."""

    _STAGE_COLORS = (
        ("det", QColor("#38BDF8")),
        ("byt", QColor("#A78BFA")),
        ("dep", QColor("#F59E0B")),
        ("ttc", QColor("#FBBF24")),
        ("lan", QColor("#10B981")),
        ("fus", QColor("#F472B6")),
    )

    def __init__(self, i18n: Optional[I18nManager] = None, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.i18n = i18n or get_i18n()
        self.setFixedHeight(44)
        self._timings: Dict[str, float] = {k: 0.0 for k, _ in self._STAGE_COLORS}
        self._total_ms: float = 0.0

    def update_timings(self, tm: TimingBreakdownRecord) -> None:
        self._timings = {
            "det": float(tm.det),
            "byt": float(tm.byt),
            "dep": float(tm.dep),
            "ttc": float(tm.ttc),
            "lan": float(tm.lan),
            "fus": float(tm.fus),
        }
        self._total_ms = float(tm.total_ai)
        self.update()

    def paintEvent(self, _event: object) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        w = float(max(80, self.width()))
        bar_y = 6.0
        bar_h = 18.0
        max_scale_ms = max(45.0, self._total_ms * 1.10)

        p.fillRect(QRectF(0, bar_y, w, bar_h), QColor("#0B1018"))
        x_cur = 0.0
        for key, col in self._STAGE_COLORS:
            val = max(0.0, self._timings.get(key, 0.0))
            seg_w = (val / max_scale_ms) * w
            if seg_w >= 0.5:
                p.fillRect(QRectF(x_cur, bar_y, seg_w, bar_h), col)
                x_cur += seg_w

        # Red vertical 35.0 ms real-time budget line
        x_budget = (35.0 / max_scale_ms) * w
        pen = QPen(QColor("#EF4444"), 2.0)
        p.setPen(pen)
        p.drawLine(int(round(x_budget)), int(bar_y - 3), int(round(x_budget)), int(bar_y + bar_h + 3))

        txt_col = QColor("#4ADE80") if (0.0 < self._total_ms <= 35.0) else QColor("#CBD5E1")
        p.setPen(txt_col)
        p.drawText(
            QRectF(2, bar_y + bar_h + 2, w - 4, 18),
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            self.i18n.tr("source_panel.lat_bar_fmt", total=self._total_ms),
        )
        p.end()


class SourceHardwarePanel(QWidget):
    """Tab 1 `[Source / Nguồn]`: Source selection, backend priority, and real-time latency budget chart."""

    rebuild_engine_requested = Signal()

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

        # Group 1: Input Source
        self.grp_src = QGroupBox()
        src_form = QFormLayout(self.grp_src)
        src_form.setHorizontalSpacing(8)
        src_form.setVerticalSpacing(8)

        self.lbl_type = QLabel()
        self.cmb_source_type = QComboBox()
        self.cmb_source_type.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.cmb_source_type.setMinimumContentsLength(10)
        self.cmb_source_type.setCursor(Qt.CursorShape.PointingHandCursor)
        for code in ("USB_CAMERA", "CSI_CAMERA", "VIDEO_FILE", "IMAGE_SEQUENCE"):
            self.cmb_source_type.addItem(code, code)
        src_form.addRow(self.lbl_type, self.cmb_source_type)

        self.lbl_uri = QLabel()
        uri_row = QHBoxLayout()
        uri_row.setSpacing(6)
        self.edt_uri = QLineEdit("0")
        self.btn_browse = QPushButton()
        self.btn_browse.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_browse.clicked.connect(self._on_browse)
        uri_row.addWidget(self.edt_uri, 1)
        uri_row.addWidget(self.btn_browse)
        src_form.addRow(self.lbl_uri, uri_row)

        self.lbl_res = QLabel()
        res_row = QHBoxLayout()
        res_row.setSpacing(6)
        self.spn_w = QSpinBox()
        self.spn_w.setRange(320, 3840)
        self.spn_w.setValue(1280)
        self.spn_h = QSpinBox()
        self.spn_h.setRange(240, 2160)
        self.spn_h.setValue(720)
        res_row.addWidget(self.spn_w, 1)
        res_row.addWidget(QLabel("×"))
        res_row.addWidget(self.spn_h, 1)
        src_form.addRow(self.lbl_res, res_row)

        self.chk_realtime = QCheckBox()
        self.chk_realtime.setCursor(Qt.CursorShape.PointingHandCursor)
        self.chk_realtime.setChecked(True)
        self.chk_loop = QCheckBox()
        self.chk_loop.setCursor(Qt.CursorShape.PointingHandCursor)
        self.chk_loop.setChecked(False)
        src_form.addRow(self.chk_realtime)
        src_form.addRow(self.chk_loop)
        root.addWidget(self.grp_src)

        # Group 2: Inference Acceleration Backend
        self.grp_be = QGroupBox()
        be_layout = QVBoxLayout(self.grp_be)
        be_layout.setSpacing(8)
        self.cmb_backend = QComboBox()
        self.cmb_backend.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.cmb_backend.setMinimumContentsLength(12)
        self.cmb_backend.setCursor(Qt.CursorShape.PointingHandCursor)
        for bcode in ("AUTO", "tensorrt", "onnx_cuda", "onnx_directml"):
            self.cmb_backend.addItem(bcode, bcode)
        self.cmb_backend.currentIndexChanged.connect(self._on_backend_changed)
        be_layout.addWidget(self.cmb_backend)

        self.btn_rebuild = QPushButton()
        self.btn_rebuild.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_rebuild.clicked.connect(self.rebuild_engine_requested.emit)
        be_layout.addWidget(self.btn_rebuild)
        root.addWidget(self.grp_be)

        # Group 3: Latency Breakdown
        self.grp_lat = QGroupBox()
        lat_layout = QVBoxLayout(self.grp_lat)
        lat_layout.setSpacing(6)
        self.latency_bar = LatencyBudgetBarWidget(i18n=self.i18n)
        self.lbl_stage_detail = QLabel("Det: 0.0 | ByT: 0.0 | Dep: 0.0 | TTC: 0.0 | Lan: 0.0 | Fus: 0.0 ms")
        self.lbl_stage_detail.setWordWrap(True)
        self.lbl_stage_detail.setStyleSheet("font-family: Consolas, monospace; font-size: 11px; color: #CBD5E1;")
        lat_layout.addWidget(self.latency_bar)
        lat_layout.addWidget(self.lbl_stage_detail)
        root.addWidget(self.grp_lat)

        root.addStretch(1)
        self.retranslate_ui()

    def retranslate_ui(self) -> None:
        tr = self.i18n.tr
        self.grp_src.setTitle(tr("source_panel.grp_input"))
        self.lbl_type.setText(tr("source_panel.lbl_type"))
        src_labels = {
            "USB_CAMERA": tr("source_panel.src_usb"),
            "CSI_CAMERA": tr("source_panel.src_csi"),
            "VIDEO_FILE": tr("source_panel.src_video"),
            "IMAGE_SEQUENCE": tr("source_panel.src_seq"),
        }
        for i in range(self.cmb_source_type.count()):
            code = str(self.cmb_source_type.itemData(i))
            if code in src_labels:
                self.cmb_source_type.setItemText(i, src_labels[code])

        self.lbl_uri.setText(tr("source_panel.lbl_uri"))
        self.btn_browse.setText(tr("source_panel.btn_browse"))
        self.lbl_res.setText(tr("source_panel.lbl_res"))
        self.chk_realtime.setText(tr("source_panel.chk_realtime"))
        self.chk_realtime.setToolTip(tr("source_panel.chk_realtime_tip"))
        self.chk_loop.setText(tr("source_panel.chk_loop"))

        self.grp_be.setTitle(tr("source_panel.grp_backend"))
        be_labels = {
            "AUTO": tr("source_panel.be_auto"),
            "tensorrt": tr("source_panel.be_trt"),
            "onnx_cuda": tr("source_panel.be_cuda"),
            "onnx_directml": tr("source_panel.be_dml"),
        }
        for i in range(self.cmb_backend.count()):
            bcode = str(self.cmb_backend.itemData(i))
            if bcode in be_labels:
                self.cmb_backend.setItemText(i, be_labels[bcode])

        self.btn_rebuild.setText(tr("source_panel.btn_rebuild"))
        self.grp_lat.setTitle(tr("source_panel.grp_latency"))
        self.latency_bar.update()

    def _on_browse(self) -> None:
        stype = self.cmb_source_type.currentData()
        if stype == "IMAGE_SEQUENCE":
            folder = QFileDialog.getExistingDirectory(self, self.i18n.tr("source_panel.dlg_folder"))
            if folder:
                self.edt_uri.setText(folder)
        elif stype == "VIDEO_FILE":
            fpath, _ = QFileDialog.getOpenFileName(
                self, self.i18n.tr("source_panel.dlg_video"), "", "Video Files (*.mp4 *.avi *.mkv *.mov);;All Files (*)"
            )
            if fpath:
                self.edt_uri.setText(fpath)

    def _on_backend_changed(self) -> None:
        if self._syncing:
            return
        sel = str(self.cmb_backend.currentData())
        if sel == "AUTO":
            prio = ["tensorrt", "onnx_cuda", "onnx_directml", "pytorch_fp16"]
        else:
            rest = [b for b in ("tensorrt", "onnx_cuda", "onnx_directml") if b != sel]
            prio = [sel] + rest
        self.config_manager.update_values({"inference_acceleration": {"backend_priority": prio}})

    def build_source_config(self) -> SourceConfig:
        stype = str(self.cmb_source_type.currentData())
        snap = self.config_manager.get_snapshot()
        fps_nom = float(snap.yaml_dict["camera_hardware"].get("fps_nominal", 30.0))
        return SourceConfig(
            source_type=stype,
            uri_or_index=self.edt_uri.text().strip() or "0",
            req_width=int(self.spn_w.value()),
            req_height=int(self.spn_h.value()),
            req_fps=max(5.0, fps_nom),
            realtime_playback=self.chk_realtime.isChecked(),
            loop_playback=self.chk_loop.isChecked(),
        )

    def update_telemetry(self, tm: TimingBreakdownRecord) -> None:
        self.latency_bar.update_timings(tm)
        self.lbl_stage_detail.setText(
            f"Det:{tm.det:.1f} | ByT:{tm.byt:.1f} | Dep:{tm.dep:.1f} | "
            f"TTC:{tm.ttc:.1f} | Lan:{tm.lan:.1f} | Fus:{tm.fus:.1f} ms"
        )


__all__ = ["LatencyBudgetBarWidget", "SourceHardwarePanel"]
