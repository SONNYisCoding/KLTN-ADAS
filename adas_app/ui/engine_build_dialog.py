"""
`adas_app/ui/engine_build_dialog.py` — Cold-Start Engine Builder & Warmup x10 Dialog (Wireframe 1)
==================================================================================================
Implements Section 5.1 (`620 x 360 px`) with `I18nManager` localization.
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Optional

from PySide6.QtCore import Qt, QThread, QTimer, Signal
from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
)

from adas_app.core.config_manager import ADASConfigManager
from adas_app.core.perception_pipeline import ADASPerceptionPipeline
from adas_app.inference.trt_engine_builder import detect_host_hardware_profile
from adas_app.ui.i18n import I18nManager, get_i18n
from adas_app.ui.theme import DARK_AUTOMOTIVE_QSS


class _PipelineInitWorker(QThread):
    step_updated = Signal(int, str)
    finished_ready = Signal(object)
    failed_error = Signal(str)

    def __init__(
        self,
        config_manager: ADASConfigManager,
        onnx_dir: Optional[Path] = None,
        engine_cache_dir: Optional[Path] = None,
        warmup_iters: Optional[int] = None,
    ) -> None:
        super().__init__()
        self.config_manager = config_manager
        self.onnx_dir = onnx_dir
        self.engine_cache_dir = engine_cache_dir
        self.warmup_iters = warmup_iters

    def run(self) -> None:
        try:
            self.step_updated.emit(15, "[1/4] Initializing ONNX / TensorRT runtime...")

            def _progress_cb(msg: str) -> None:
                if "yolov10" in msg.lower():
                    self.step_updated.emit(25, f"[1/4] {msg}")
                elif "depth" in msg.lower():
                    self.step_updated.emit(48, f"[2/4] {msg}")
                elif "ufld" in msg.lower():
                    self.step_updated.emit(68, f"[3/4] {msg}")
                else:
                    self.step_updated.emit(55, msg)

            pipeline = ADASPerceptionPipeline(
                config_manager=self.config_manager,
                onnx_dir=self.onnx_dir,
                engine_cache_dir=self.engine_cache_dir,
                fusion_only=False,
                on_build_progress=_progress_cb,
            )
            self.step_updated.emit(82, "[4/4] Running Full-Pipeline Warmup x10...")
            pipeline.warmup(num_iterations=self.warmup_iters)
            self.step_updated.emit(100, "[READY] Inference engine 100% ready.")
            self.finished_ready.emit(pipeline)
        except Exception as exc:
            self.failed_error.emit(f"{type(exc).__name__}: {exc}")


class EngineBuildDialog(QDialog):
    """Wireframe 1 (`620 x 360 px`): Hardware detection, 4-stage engine build progress & Warmup x10."""

    def __init__(
        self,
        config_manager: ADASConfigManager,
        parent: Optional[object] = None,
        warmup_iters: Optional[int] = None,
        i18n: Optional[I18nManager] = None,
    ) -> None:
        super().__init__(parent)  # type: ignore[arg-type]
        self.i18n = i18n or get_i18n()
        tr = self.i18n.tr
        self.setWindowTitle(tr("engine_dialog.win_title"))
        self.setFixedSize(620, 360)
        self.setStyleSheet(DARK_AUTOMOTIVE_QSS)

        self.config_manager = config_manager
        self.warmup_iters = warmup_iters
        self.built_pipeline: Optional[ADASPerceptionPipeline] = None
        self.error_message: str = ""
        self._t0 = time.perf_counter()

        hw = detect_host_hardware_profile()
        snap = config_manager.get_snapshot()
        prof_name = snap.yaml_dict.get("profile_name", "custom")
        sm_arch = str(hw.get("gpu_sm_arch", "cpu"))
        gpu_label = str(hw.get("jetson_model") or hw.get("primary_gpu_name") or hw.get("os", "").upper())
        if sm_arch != "cpu":
            accel_tag = f"SM: {sm_arch}"
        elif hw.get("has_ort_directml"):
            accel_tag = "DirectX12 DML"
        else:
            accel_tag = "CPU"
        hw_desc = f"{gpu_label} ({accel_tag} | ORT: {hw.get('ort_version', 'N/A')})"

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(10)

        title = QLabel(tr("engine_dialog.header"))
        title.setStyleSheet("font-size: 15px; font-weight: 700; color: #38BDF8;")
        layout.addWidget(title)

        self.lbl_hw = QLabel(tr("engine_dialog.hw_fmt", hw=hw_desc))
        self.lbl_prof = QLabel(tr("engine_dialog.prof_fmt", prof=prof_name))
        layout.addWidget(self.lbl_hw)
        layout.addWidget(self.lbl_prof)

        self.lbl_step1 = QLabel(tr("engine_dialog.s1_wait"))
        self.lbl_step2 = QLabel(tr("engine_dialog.s2_wait"))
        self.lbl_step3 = QLabel(tr("engine_dialog.s3_wait"))
        self.lbl_step4 = QLabel(tr("engine_dialog.s4_wait"))
        for lb in (self.lbl_step1, self.lbl_step2, self.lbl_step3, self.lbl_step4):
            lb.setStyleSheet("font-family: Consolas, monospace; font-size: 12px;")
            layout.addWidget(lb)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(5)
        layout.addWidget(self.progress_bar)

        self.lbl_elapsed = QLabel(tr("engine_dialog.note_fmt", mm=0, ss=0))
        self.lbl_elapsed.setStyleSheet("color: #94A3B8; font-size: 12px;")
        layout.addWidget(self.lbl_elapsed)

        btn_row = QHBoxLayout()
        btn_row.addStretch(1)
        self.btn_fallback = QPushButton(tr("engine_dialog.btn_fallback"))
        self.btn_cancel = QPushButton(tr("engine_dialog.btn_cancel"))
        self.btn_fallback.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_cancel.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_fallback.clicked.connect(self._on_switch_ort_fallback)
        self.btn_cancel.clicked.connect(self.reject)
        btn_row.addWidget(self.btn_fallback)
        btn_row.addWidget(self.btn_cancel)
        layout.addLayout(btn_row)

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick_elapsed)
        self._timer.start(250)

        self._worker: Optional[_PipelineInitWorker] = None

    def start_build(self) -> None:
        self._t0 = time.perf_counter()
        self._worker = _PipelineInitWorker(self.config_manager, warmup_iters=self.warmup_iters)
        self._worker.step_updated.connect(self._on_step_updated)
        self._worker.finished_ready.connect(self._on_finished_ready)
        self._worker.failed_error.connect(self._on_failed_error)
        self._worker.start()

    def _tick_elapsed(self) -> None:
        sec = int(time.perf_counter() - self._t0)
        self.lbl_elapsed.setText(self.i18n.tr("engine_dialog.note_fmt", mm=sec // 60, ss=sec % 60))

    def _on_step_updated(self, pct: int, msg: str) -> None:
        tr = self.i18n.tr
        self.progress_bar.setValue(pct)
        if pct >= 25:
            self.lbl_step1.setText(tr("engine_dialog.s1_ok"))
        if pct >= 48:
            self.lbl_step2.setText(tr("engine_dialog.s2_run"))
        if pct >= 68:
            self.lbl_step2.setText(tr("engine_dialog.s2_ok"))
            self.lbl_step3.setText(tr("engine_dialog.s3_ok"))
        if pct >= 82:
            self.lbl_step4.setText(msg)

    def _on_finished_ready(self, pipeline_obj: object) -> None:
        self._timer.stop()
        self.built_pipeline = pipeline_obj  # type: ignore[assignment]
        self.accept()

    def _on_failed_error(self, err: str) -> None:
        self._timer.stop()
        self.error_message = err
        self.lbl_step4.setText(f"{self.i18n.tr('engine_dialog.err_prefix')} {err}")
        self.lbl_step4.setStyleSheet("color: #EF4444; font-weight: 700;")

    def _on_switch_ort_fallback(self) -> None:
        self.config_manager.update_values(
            {"inference_acceleration": {"backend_priority": ["onnx_cuda", "onnx_directml"]}}
        )


__all__ = ["EngineBuildDialog"]
