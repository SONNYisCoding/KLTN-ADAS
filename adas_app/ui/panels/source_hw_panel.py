"""
`adas_app/ui/panels/source_hw_panel.py` — Tab 1 `[Nguồn]`: Input Source, GPU Backend & Latency Budget Chart
===========================================================================================================
Implements Section 5.2 (Tab 1) of `/KLTN-ADAS/reference/DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md`.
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

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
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

        p.fillRect(QRectF(0, bar_y, w, bar_h), QColor("#0F141C"))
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

        p.setPen(QColor("#94A3B8"))
        p.drawText(
            QRectF(2, bar_y + bar_h + 2, w - 4, 18),
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            f"Tổng AI: {self._total_ms:.1f} ms / Ngân sách 35.0 ms",
        )
        p.end()


class SourceHardwarePanel(QWidget):
    """Tab 1 `[Nguồn]`: Source selection, backend priority, and real-time latency budget chart."""

    rebuild_engine_requested = Signal()

    def __init__(self, config_manager: ADASConfigManager, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.config_manager = config_manager
        self._syncing = False

        root = QVBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(10)

        # Group 1: Input Source
        grp_src = QGroupBox("NGUỒN HÌNH ẢNH ĐẦU VÀO")
        src_form = QFormLayout(grp_src)
        self.cmb_source_type = QComboBox()
        self.cmb_source_type.addItem("USB Camera (UVC)", "USB_CAMERA")
        self.cmb_source_type.addItem("Jetson CSI Camera (NVMM)", "CSI_CAMERA")
        self.cmb_source_type.addItem("Tệp Video (.mp4 / .avi)", "VIDEO_FILE")
        self.cmb_source_type.addItem("Thư mục ảnh / Chuỗi KITTI", "IMAGE_SEQUENCE")
        src_form.addRow("Loại nguồn:", self.cmb_source_type)

        uri_row = QHBoxLayout()
        self.edt_uri = QLineEdit("0")
        self.btn_browse = QPushButton("Duyệt...")
        self.btn_browse.clicked.connect(self._on_browse)
        uri_row.addWidget(self.edt_uri, 1)
        uri_row.addWidget(self.btn_browse)
        src_form.addRow("Thiết bị / Đường dẫn:", uri_row)

        res_row = QHBoxLayout()
        self.spn_w = QSpinBox()
        self.spn_w.setRange(320, 3840)
        self.spn_w.setValue(1280)
        self.spn_h = QSpinBox()
        self.spn_h.setRange(240, 2160)
        self.spn_h.setValue(720)
        res_row.addWidget(self.spn_w)
        res_row.addWidget(QLabel("x"))
        res_row.addWidget(self.spn_h)
        src_form.addRow("Độ phân giải yêu cầu:", res_row)

        self.chk_realtime = QCheckBox("Phát đúng tốc độ thực (FPS gốc)")
        self.chk_realtime.setChecked(True)
        self.chk_loop = QCheckBox("Tự động lặp lại khi hết video")
        self.chk_loop.setChecked(False)
        src_form.addRow(self.chk_realtime)
        src_form.addRow(self.chk_loop)
        root.addWidget(grp_src)

        # Group 2: Inference Acceleration Backend
        grp_be = QGroupBox("HẬU CẦN TĂNG TỐC GPU")
        be_layout = QVBoxLayout(grp_be)
        self.cmb_backend = QComboBox()
        self.cmb_backend.addItem("Tự động tối ưu (TRT -> CUDA -> DirectML)", "AUTO")
        self.cmb_backend.addItem("Ưu tiên TensorRT (.engine)", "tensorrt")
        self.cmb_backend.addItem("Ưu tiên ONNX Runtime CUDA (HEURISTIC)", "onnx_cuda")
        self.cmb_backend.addItem("Ưu tiên ONNX DirectML (DirectX 12)", "onnx_directml")
        self.cmb_backend.currentIndexChanged.connect(self._on_backend_changed)
        be_layout.addWidget(self.cmb_backend)

        self.btn_rebuild = QPushButton("Kiểm tra / Biên dịch lại Engine")
        self.btn_rebuild.clicked.connect(self.rebuild_engine_requested.emit)
        be_layout.addWidget(self.btn_rebuild)
        root.addWidget(grp_be)

        # Group 3: Latency Breakdown
        grp_lat = QGroupBox("PHÂN RÃ ĐỘ TRỄ THỜI GIAN THỰC")
        lat_layout = QVBoxLayout(grp_lat)
        self.latency_bar = LatencyBudgetBarWidget()
        self.lbl_stage_detail = QLabel("Det: 0.0 | ByT: 0.0 | Dep: 0.0 | TTC: 0.0 | Lan: 0.0 | Fus: 0.0 ms")
        self.lbl_stage_detail.setWordWrap(True)
        self.lbl_stage_detail.setStyleSheet("font-family: Consolas, monospace; font-size: 11px; color: #CBD5E1;")
        lat_layout.addWidget(self.latency_bar)
        lat_layout.addWidget(self.lbl_stage_detail)
        root.addWidget(grp_lat)

        root.addStretch(1)

    def _on_browse(self) -> None:
        stype = self.cmb_source_type.currentData()
        if stype == "IMAGE_SEQUENCE":
            folder = QFileDialog.getExistingDirectory(self, "Chọn thư mục chuỗi ảnh")
            if folder:
                self.edt_uri.setText(folder)
        elif stype == "VIDEO_FILE":
            fpath, _ = QFileDialog.getOpenFileName(
                self, "Chọn tệp video", "", "Video Files (*.mp4 *.avi *.mkv *.mov);;All Files (*)"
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
