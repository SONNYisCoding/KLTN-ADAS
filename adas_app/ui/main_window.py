"""
`adas_app/ui/main_window.py` — Desktop Split-View & In-Vehicle Fullscreen Cockpit Main Window
=============================================================================================
Implements Wireframe 2 (`1440 x 840 px`), Wireframe 3 (`Cockpit Fullscreen` with `>= 48 px`
touch bar), Section 3.1–3.2 (`Zero-Queue-Lag` 5-thread orchestration & `PAUSED` instant HUD
re-render), and Section 5.5 (full keyboard shortcut table).
"""

from __future__ import annotations

import threading
import time
from pathlib import Path
from typing import Optional

import numpy as np
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QCloseEvent, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QRadioButton,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

import adas_app
from adas_app.core.adas_config_hud import ConfigurableHUDRenderer
from adas_app.core.config_manager import ADASConfigManager, ConfigSnapshot
from adas_app.core.contracts import AppLifecycleState, FramePerceptionResult, SourceConfig
from adas_app.core.latest_frame_slot import LatestFrameSlot, LatestResultSlot
from adas_app.core.perception_pipeline import ADASPerceptionPipeline
from adas_app.io import (
    AudioAlertWorker,
    CameraGrabberThread,
    HardwareMonitor,
    SessionRecorderWorker,
    save_instant_snapshot,
)
from adas_app.ui.engine_build_dialog import EngineBuildDialog
from adas_app.ui.panels import (
    CalibrationPanel,
    HUDLayersPanel,
    SafetyISOPanel,
    SourceHardwarePanel,
)
from adas_app.ui.theme import DARK_AUTOMOTIVE_QSS
from adas_app.ui.video_canvas_widget import VideoCanvasWidget


class PerceptionWorkerThread(threading.Thread):
    """Thread 2: Consumes freshest `RawFramePacket` from `LatestFrameSlot` and publishes `FramePerceptionResult`."""

    def __init__(
        self,
        pipeline: ADASPerceptionPipeline,
        frame_slot: LatestFrameSlot,
        result_slot: LatestResultSlot,
    ) -> None:
        super().__init__(name="PerceptionWorkerThread", daemon=True)
        self.pipeline = pipeline
        self.frame_slot = frame_slot
        self.result_slot = result_slot
        self._stop_event = threading.Event()

    def stop(self) -> None:
        self._stop_event.set()
        self.frame_slot.close()

    def run(self) -> None:
        while not self._stop_event.is_set():
            pkt = self.frame_slot.get_latest(timeout_s=0.10)
            if pkt is None:
                if self.frame_slot.is_eof or self.frame_slot.is_closed:
                    self.result_slot.mark_eof()
                    break
                continue
            try:
                res = self.pipeline.process_frame(pkt)
                self.result_slot.put(res)
            except Exception as exc:
                print(f"[PerceptionWorker] Frame error: {exc}")


class MainWindow(QMainWindow):
    """Primary ADAS Window supporting Desktop Engineering Split-View & In-Vehicle Cockpit Fullscreen."""

    lifecycle_state_signal = Signal(object, str)

    def __init__(
        self,
        config_manager: Optional[ADASConfigManager] = None,
        pipeline: Optional[ADASPerceptionPipeline] = None,
        start_cockpit: bool = False,
        audio_worker: Optional[AudioAlertWorker] = None,
    ) -> None:
        super().__init__()
        self.setWindowTitle(f"KLTN-ADAS v{adas_app.__version__} — Only-Vision Real-Time Collision & Lane Warning")
        self.resize(1440, 840)
        self.setStyleSheet(DARK_AUTOMOTIVE_QSS)

        self.config_manager = config_manager or ADASConfigManager()
        self._owns_cfg_mgr = config_manager is None
        self.pipeline = pipeline
        self._lifecycle_state = (
            AppLifecycleState.IDLE_READY if pipeline is not None else AppLifecycleState.BOOT_CHECK
        )
        self._cockpit_mode = False
        self._rec_start_s = 0.0
        self._last_result: Optional[FramePerceptionResult] = None
        self._last_hud_bgr: Optional[np.ndarray] = None

        snap = self.config_manager.get_snapshot()
        self.hud_renderer = ConfigurableHUDRenderer(
            hud_cfg=snap.yaml_dict.get("hud_display"),
            ext_cfg=snap.yaml_dict.get("mounting_extrinsics"),
        )
        self.frame_slot = LatestFrameSlot()
        self.result_slot = LatestResultSlot()
        self.grabber_thread: Optional[CameraGrabberThread] = None
        self.perception_thread: Optional[PerceptionWorkerThread] = None

        self.audio_worker = audio_worker or AudioAlertWorker(
            enabled=bool(snap.yaml_dict["hud_display"]["layers"].get("enable_audio_alerts", True))
        )
        self.recorder_worker = SessionRecorderWorker()
        self.hw_monitor = HardwareMonitor(poll_interval_s=1.0)
        self.hw_monitor.start()

        self.lifecycle_state_signal.connect(self._on_lifecycle_state_changed)
        self._build_ui()
        self._bind_shortcuts()
        self._sync_ui_from_snapshot(snap)

        self._gui_timer = QTimer(self)
        self._gui_timer.timeout.connect(self._on_gui_tick)
        self._gui_timer.start(16)  # ~60 Hz UI refresh poll

        if start_cockpit:
            self.set_cockpit_mode(True)

    # ------------------------------------------------------------------
    # UI Construction (Wireframe 2 + Wireframe 3)
    # ------------------------------------------------------------------

    def _build_ui(self) -> None:
        central = QWidget(self)
        self.setCentralWidget(central)
        outer = QVBoxLayout(central)
        outer.setContentsMargins(8, 8, 8, 8)
        outer.setSpacing(6)

        # 1. Desktop Top Toolbar (2 rows per Wireframe 2)
        self.top_toolbar = QFrame()
        self.top_toolbar.setObjectName("TopToolbar")
        tb_lay = QVBoxLayout(self.top_toolbar)
        tb_lay.setContentsMargins(10, 6, 10, 6)
        tb_lay.setSpacing(5)

        row1 = QHBoxLayout()
        lbl_logo = QLabel(f"KLTN-ADAS v{adas_app.__version__}")
        lbl_logo.setStyleSheet("font-size: 15px; font-weight: 800; color: #38BDF8;")
        row1.addWidget(lbl_logo)

        row1.addWidget(QLabel("  Hồ sơ:"))
        self.cmb_profile = QComboBox()
        for pf in ("kitti_p2_calibrated.yaml", "usb_dashcam_1080p_sedan.yaml", "jetson_csi_720p_suv.yaml"):
            self.cmb_profile.addItem(pf.replace(".yaml", ""), pf)
        self.cmb_profile.currentIndexChanged.connect(self._on_profile_selected)
        row1.addWidget(self.cmb_profile)

        row1.addStretch(1)
        self.btn_start = QPushButton("▶ START")
        self.btn_start.setObjectName("StartBtn")
        self.btn_pause = QPushButton("⏸ PAUSE")
        self.btn_stop = QPushButton("■ STOP")
        self.btn_stop.setObjectName("StopBtn")
        self.btn_rec = QPushButton("● REC 00:00")
        self.btn_rec.setObjectName("RecBtn")
        self.btn_rec.setCheckable(True)
        self.btn_cockpit = QPushButton("⛶ Cockpit (F11)")
        self.btn_sidebar_toggle = QPushButton(">>")

        self.btn_start.clicked.connect(self.start_pipeline_run)
        self.btn_pause.clicked.connect(self.toggle_pause_resume)
        self.btn_stop.clicked.connect(self.stop_pipeline_run)
        self.btn_rec.clicked.connect(self.toggle_recording)
        self.btn_cockpit.clicked.connect(lambda: self.set_cockpit_mode(not self._cockpit_mode))
        self.btn_sidebar_toggle.clicked.connect(self.toggle_right_sidebar)

        for b in (self.btn_start, self.btn_pause, self.btn_stop, self.btn_rec, self.btn_cockpit, self.btn_sidebar_toggle):
            row1.addWidget(b)
        tb_lay.addLayout(row1)

        row2 = QHBoxLayout()
        row2.addWidget(QLabel("Chế độ HUD:"))
        self._rad_presets = {}
        for p_key, lbl in (
            ("DRIVER_MINIMAL", "Tối giản"),
            ("ADAS_STANDARD", "Tiêu chuẩn"),
            ("ENGINEERING_FULL", "Kỹ thuật đầy đủ"),
            ("CUSTOM", "Tùy chỉnh"),
        ):
            rb = QRadioButton(lbl)
            rb.clicked.connect(lambda _c=False, k=p_key: self.panel_hud.apply_preset(k))
            self._rad_presets[p_key] = rb
            row2.addWidget(rb)

        row2.addStretch(1)
        self.btn_mute = QPushButton("🔊 ON")
        self.btn_mute.setCheckable(True)
        self.btn_mute.setChecked(True)
        self.btn_mute.clicked.connect(self.toggle_mute_audio)
        row2.addWidget(self.btn_mute)

        self.lbl_top_perf = QLabel("AI: 0.0 ms (0.0 FPS) | GPU: --°C")
        self.lbl_top_perf.setStyleSheet("font-family: Consolas, monospace; font-weight: 700; color: #10B981;")
        row2.addWidget(self.lbl_top_perf)
        tb_lay.addLayout(row2)
        outer.addWidget(self.top_toolbar)

        # 2. Center Split Area: VideoCanvasWidget + Right Control Sidebar (340 px)
        mid_row = QHBoxLayout()
        mid_row.setSpacing(8)
        self.video_canvas = VideoCanvasWidget()
        self.video_canvas.calibration_dragged.connect(self._on_canvas_calibration_dragged)
        mid_row.addWidget(self.video_canvas, 1)

        self.right_sidebar = QTabWidget()
        self.right_sidebar.setFixedWidth(340)
        self.panel_source = SourceHardwarePanel(self.config_manager)
        self.panel_calib = CalibrationPanel(self.config_manager)
        self.panel_hud = HUDLayersPanel(self.config_manager)
        self.panel_safety = SafetyISOPanel(self.config_manager)

        self.panel_source.rebuild_engine_requested.connect(self._on_rebuild_engine_dialog)
        self.panel_calib.start_foe_requested.connect(self.trigger_auto_foe_calibration)
        self.panel_calib.visual_changed.connect(self._on_any_visual_config_changed)
        self.panel_hud.hud_changed.connect(self._on_any_visual_config_changed)
        self.panel_safety.thresholds_changed.connect(self._on_any_visual_config_changed)

        self.right_sidebar.addTab(self.panel_source, "Nguồn")
        self.right_sidebar.addTab(self.panel_calib, "Calib")
        self.right_sidebar.addTab(self.panel_hud, "HUD")
        self.right_sidebar.addTab(self.panel_safety, "An toàn")
        mid_row.addWidget(self.right_sidebar)
        outer.addLayout(mid_row, 1)

        # 3. Desktop Bottom Status Bar
        self.bottom_status = QFrame()
        self.bottom_status.setObjectName("BottomStatusBar")
        bs_lay = QHBoxLayout(self.bottom_status)
        bs_lay.setContentsMargins(10, 5, 10, 5)
        self.lbl_status = QLabel("Trạng thái: SẴN SÀNG | Chờ bắt đầu luồng...")
        self.lbl_status.setStyleSheet("font-family: Consolas, monospace; font-size: 12px;")
        bs_lay.addWidget(self.lbl_status)
        outer.addWidget(self.bottom_status)

        # 4. In-Vehicle Cockpit Touch Bar (>= 48 px height, hidden in desktop mode — Wireframe 3)
        self.cockpit_bar = QFrame()
        self.cockpit_bar.setObjectName("CockpitBottomBar")
        self.cockpit_bar.setMinimumHeight(52)
        ck_lay = QHBoxLayout(self.cockpit_bar)
        ck_lay.setContentsMargins(10, 4, 10, 4)
        ck_lay.setSpacing(8)

        self.btn_ck_stop = QPushButton("■ DỪNG")
        self.btn_ck_stop.setObjectName("StopBtn")
        self.btn_ck_stop.setMinimumHeight(42)
        self.btn_ck_hud = QPushButton("HUD: TIÊU CHUẨN ⟳")
        self.btn_ck_hud.setMinimumHeight(42)
        self.btn_ck_ego = QPushButton("EGO: ON")
        self.btn_ck_ego.setCheckable(True)
        self.btn_ck_ego.setMinimumHeight(42)
        self.btn_ck_out = QPushButton("OUT: ON")
        self.btn_ck_out.setCheckable(True)
        self.btn_ck_out.setMinimumHeight(42)
        self.btn_ck_calib = QPushButton("🎯 CALIB")
        self.btn_ck_calib.setMinimumHeight(42)
        self.btn_ck_rec = QPushButton("● REC")
        self.btn_ck_rec.setObjectName("RecBtn")
        self.btn_ck_rec.setCheckable(True)
        self.btn_ck_rec.setMinimumHeight(42)
        self.btn_ck_audio = QPushButton("🔊")
        self.btn_ck_audio.setCheckable(True)
        self.btn_ck_audio.setMinimumHeight(42)
        self.lbl_ck_perf = QLabel("-- FPS | --°C")
        self.lbl_ck_perf.setStyleSheet("font-family: Consolas, monospace; font-weight: 700; font-size: 14px;")
        self.btn_ck_exit = QPushButton("⚙ Desktop")
        self.btn_ck_exit.setMinimumHeight(42)

        self.btn_ck_stop.clicked.connect(self.stop_pipeline_run)
        self.btn_ck_hud.clicked.connect(self.cycle_hud_preset)
        self.btn_ck_ego.clicked.connect(lambda: self.toggle_layer_shortcut("show_in_lane_objects_dist"))
        self.btn_ck_out.clicked.connect(lambda: self.toggle_layer_shortcut("show_out_of_lane_objects_dist"))
        self.btn_ck_calib.clicked.connect(self.trigger_auto_foe_calibration)
        self.btn_ck_rec.clicked.connect(self.toggle_recording)
        self.btn_ck_audio.clicked.connect(self.toggle_mute_audio)
        self.btn_ck_exit.clicked.connect(lambda: self.set_cockpit_mode(False))

        for w_ck in (
            self.btn_ck_stop,
            self.btn_ck_hud,
            self.btn_ck_ego,
            self.btn_ck_out,
            self.btn_ck_calib,
            self.btn_ck_rec,
            self.btn_ck_audio,
        ):
            ck_lay.addWidget(w_ck)
        ck_lay.addStretch(1)
        ck_lay.addWidget(self.lbl_ck_perf)
        ck_lay.addWidget(self.btn_ck_exit)
        self.cockpit_bar.setVisible(False)
        outer.addWidget(self.cockpit_bar)

    # ------------------------------------------------------------------
    # Keyboard Shortcuts (Section 5.5)
    # ------------------------------------------------------------------

    def _bind_shortcuts(self) -> None:
        bindings = [
            ("Space", self.toggle_pause_resume),
            ("F11", lambda: self.set_cockpit_mode(not self._cockpit_mode)),
            ("Escape", lambda: self.set_cockpit_mode(False) if self._cockpit_mode else None),
            ("Tab", self.toggle_right_sidebar),
            ("1", lambda: self.panel_hud.apply_preset("DRIVER_MINIMAL")),
            ("2", lambda: self.panel_hud.apply_preset("ADAS_STANDARD")),
            ("3", lambda: self.panel_hud.apply_preset("ENGINEERING_FULL")),
            ("4", lambda: self.panel_hud.apply_preset("CUSTOM")),
            ("E", lambda: self.toggle_layer_shortcut("show_in_lane_objects_dist")),
            ("O", lambda: self.toggle_layer_shortcut("show_out_of_lane_objects_dist")),
            ("T", lambda: self.toggle_layer_shortcut("show_right_target_stack")),
            ("C", lambda: self.toggle_layer_shortcut("show_calibration_guides")),
            ("R", self.toggle_recording),
            ("M", self.toggle_mute_audio),
            ("S", self.capture_instant_snapshot),
        ]
        self._shortcuts = []
        for key_str, slot_fn in bindings:
            sc = QShortcut(QKeySequence(key_str), self)
            sc.setContext(Qt.ShortcutContext.WindowShortcut)
            sc.activated.connect(slot_fn)
            self._shortcuts.append(sc)

    # ------------------------------------------------------------------
    # State, Controls & Live Re-Rendering
    # ------------------------------------------------------------------

    @property
    def lifecycle_state(self) -> AppLifecycleState:
        return self._lifecycle_state

    @property
    def is_cockpit_mode(self) -> bool:
        return self._cockpit_mode

    def set_cockpit_mode(self, enabled: bool) -> None:
        self._cockpit_mode = bool(enabled)
        self.top_toolbar.setVisible(not self._cockpit_mode)
        self.bottom_status.setVisible(not self._cockpit_mode)
        self.right_sidebar.setVisible(not self._cockpit_mode)
        self.cockpit_bar.setVisible(self._cockpit_mode)
        if self._cockpit_mode:
            self.showFullScreen()
        else:
            self.showNormal()

    def toggle_right_sidebar(self) -> None:
        if self._cockpit_mode:
            return
        vis = not self.right_sidebar.isVisible()
        self.right_sidebar.setVisible(vis)
        self.btn_sidebar_toggle.setText(">>" if vis else "<<")

    def cycle_hud_preset(self) -> None:
        order = ("DRIVER_MINIMAL", "ADAS_STANDARD", "ENGINEERING_FULL", "CUSTOM")
        cur = str(self.config_manager.get_snapshot().yaml_dict["hud_display"].get("preset_mode", "ADAS_STANDARD")).upper()
        nxt = order[(order.index(cur) + 1) % len(order)] if cur in order else "ADAS_STANDARD"
        self.panel_hud.apply_preset(nxt)

    def toggle_layer_shortcut(self, layer_key: str) -> None:
        snap = self.config_manager.get_snapshot()
        self.hud_renderer.update_configs(
            hud_cfg=snap.yaml_dict["hud_display"],
            ext_cfg=snap.yaml_dict["mounting_extrinsics"],
        )
        cur_layers = dict(self.hud_renderer.resolve_layers())
        cur_layers[layer_key] = not bool(cur_layers.get(layer_key, True))
        self.config_manager.update_values(
            {"hud_display": {"preset_mode": "CUSTOM", "layers": cur_layers}}
        )
        self._on_any_visual_config_changed()

    def toggle_mute_audio(self) -> None:
        new_state = not self.audio_worker.enabled
        self.audio_worker.set_enabled(new_state)
        self.config_manager.update_values(
            {"hud_display": {"layers": {"enable_audio_alerts": new_state}}}
        )
        self._on_any_visual_config_changed()

    def toggle_recording(self) -> None:
        if self.recorder_worker.is_recording:
            sdir = self.recorder_worker.stop_recording()
            self.btn_rec.setChecked(False)
            self.btn_rec.setText("● REC 00:00")
            self.btn_ck_rec.setChecked(False)
            if sdir is not None:
                self.lbl_status.setText(f"Đã lưu hộp đen tại: {sdir.name}")
        else:
            snap = self.config_manager.get_snapshot()
            fps = float(snap.yaml_dict["camera_hardware"].get("fps_nominal", 30.0))
            self.recorder_worker.start_recording(snap.yaml_dict, fps_nominal=fps)
            self._rec_start_s = time.perf_counter()
            self.btn_rec.setChecked(True)
            self.btn_ck_rec.setChecked(True)

    def capture_instant_snapshot(self) -> Optional[Path]:
        if self._last_hud_bgr is None or self._last_result is None:
            return None
        png_p, _ = save_instant_snapshot(self._last_hud_bgr, self._last_result)
        self.lbl_status.setText(f"Đã chụp nhanh khung hình: {png_p.name}")
        return png_p

    def trigger_auto_foe_calibration(self) -> None:
        if self.pipeline is not None:
            self.pipeline.start_foe_calibration(target_samples=45)
            self._on_lifecycle_state_changed(AppLifecycleState.CALIBRATING_FOE, "Đang thu thập tia quang lưu Auto-FOE...")

    def _on_profile_selected(self) -> None:
        pf_name = str(self.cmb_profile.currentData() or "")
        pf_path = adas_app.CONFIGS_DIR / "profiles" / pf_name
        if pf_path.is_file():
            from adas_app.core.adas_config_hud import load_adas_yaml

            loaded = load_adas_yaml(pf_path)
            self.config_manager.update_values(loaded)
            self._on_any_visual_config_changed()

    def _on_canvas_calibration_dragged(self, horizon_y: float, foe_x: float, hood_y: int) -> None:
        self.config_manager.update_values(
            {
                "mounting_extrinsics": {
                    "horizon_y_px": float(horizon_y),
                    "calibrated_foe_x_px": float(foe_x),
                    "hood_cutoff_y_px": int(hood_y),
                }
            }
        )
        self._on_any_visual_config_changed()

    def _on_any_visual_config_changed(self) -> None:
        snap = self.config_manager.get_snapshot()
        self._sync_ui_from_snapshot(snap)
        # Immediate re-render when PAUSED or IDLE with a loaded frame (Section 3.2)
        if self._last_result is not None and self._last_result.frame_bgr is not None:
            if self._lifecycle_state in (AppLifecycleState.PAUSED, AppLifecycleState.IDLE_READY):
                self._render_and_present_result(self._last_result, record_to_blackbox=False)

    def _sync_ui_from_snapshot(self, snap: ConfigSnapshot) -> None:
        ycfg = snap.yaml_dict
        self.hud_renderer.update_configs(
            hud_cfg=ycfg["hud_display"],
            ext_cfg=ycfg["mounting_extrinsics"],
        )
        eff_layers = self.hud_renderer.resolve_layers()
        pmode = str(ycfg["hud_display"].get("preset_mode", "ENGINEERING_FULL")).upper()

        for k, rb in self._rad_presets.items():
            rb.blockSignals(True)
            rb.setChecked(k == pmode)
            rb.blockSignals(False)

        in_on = bool(eff_layers.get("show_in_lane_objects_dist", True))
        out_on = bool(eff_layers.get("show_out_of_lane_objects_dist", True))
        aud_on = bool(eff_layers.get("enable_audio_alerts", True))
        guides_on = bool(eff_layers.get("show_calibration_guides", False))

        self.audio_worker.set_enabled(aud_on)
        self.btn_mute.blockSignals(True)
        self.btn_mute.setChecked(aud_on)
        self.btn_mute.setText("🔊 ON" if aud_on else "🔇 MUTE")
        self.btn_mute.blockSignals(False)

        self.btn_ck_audio.blockSignals(True)
        self.btn_ck_audio.setChecked(aud_on)
        self.btn_ck_audio.setText("🔊" if aud_on else "🔇")
        self.btn_ck_audio.blockSignals(False)

        self.btn_ck_ego.blockSignals(True)
        self.btn_ck_ego.setChecked(in_on)
        self.btn_ck_ego.setText(f"EGO:{'ON' if in_on else 'OFF'}")
        self.btn_ck_ego.blockSignals(False)

        self.btn_ck_out.blockSignals(True)
        self.btn_ck_out.setChecked(out_on)
        self.btn_ck_out.setText(f"OUT:{'ON' if out_on else 'OFF'}")
        self.btn_ck_out.blockSignals(False)

        hud_short = {
            "DRIVER_MINIMAL": "TỐI GIẢN",
            "ADAS_STANDARD": "TIÊU CHUẨN",
            "ENGINEERING_FULL": "KỸ THUẬT",
            "CUSTOM": "TÙY CHỈNH",
        }.get(pmode, pmode)
        self.btn_ck_hud.setText(f"HUD: {hud_short} ⟳")

        ext = ycfg["mounting_extrinsics"]
        chw = ycfg["camera_hardware"]
        self.video_canvas.set_calibration_guide_state(
            enabled=guides_on,
            horizon_y_px=float(ext["horizon_y_px"]),
            foe_x_px=float(ext.get("calibrated_foe_x_px", chw["c_u_px"])),
            hood_y_px=int(ext["hood_cutoff_y_px"]),
        )
        self.panel_calib.sync_from_yaml(ycfg)
        self.panel_hud.sync_from_yaml(ycfg)
        self.panel_safety.sync_from_yaml(ycfg)

    # ------------------------------------------------------------------
    # Pipeline Start / Pause / Stop & 60 Hz GUI Presentation Loop
    # ------------------------------------------------------------------

    def ensure_pipeline_ready(self) -> bool:
        if self.pipeline is not None:
            return True
        dlg = EngineBuildDialog(self.config_manager, parent=self)
        dlg.start_build()
        if dlg.exec() == EngineBuildDialog.DialogCode.Accepted and dlg.built_pipeline is not None:
            self.pipeline = dlg.built_pipeline
            self._lifecycle_state = AppLifecycleState.IDLE_READY
            return True
        return False

    def _on_rebuild_engine_dialog(self) -> None:
        self.stop_pipeline_run()
        if self.pipeline is not None:
            self.pipeline.close()
            self.pipeline = None
        self.ensure_pipeline_ready()

    def start_pipeline_run(self, source_override: Optional[SourceConfig] = None) -> None:
        self.stop_pipeline_run()
        if not self.ensure_pipeline_ready():
            return
        assert self.pipeline is not None
        self.pipeline.reset_sequence_state()
        self.hud_renderer.reset_state()
        self.frame_slot.reset()
        self.result_slot.reset()

        src_cfg = source_override or self.panel_source.build_source_config()
        self.perception_thread = PerceptionWorkerThread(self.pipeline, self.frame_slot, self.result_slot)
        self.grabber_thread = CameraGrabberThread(
            source_config=src_cfg,
            frame_slot=self.frame_slot,
            on_state_change=lambda st, msg: self.lifecycle_state_signal.emit(st, msg),
        )
        self.perception_thread.start()
        self.grabber_thread.start()

    def toggle_pause_resume(self) -> None:
        if self.grabber_thread is None or self.grabber_thread.is_live_camera:
            return
        if self.grabber_thread.is_paused:
            self.grabber_thread.resume()
            self.btn_pause.setText("⏸ PAUSE")
        else:
            self.grabber_thread.pause()
            self.btn_pause.setText("▶ RESUME")

    def stop_pipeline_run(self) -> None:
        if self.grabber_thread is not None:
            self.grabber_thread.stop()
            self.grabber_thread.join(timeout=1.5)
            self.grabber_thread = None
        if self.perception_thread is not None:
            self.perception_thread.stop()
            self.perception_thread.join(timeout=1.5)
            self.perception_thread = None
        self.audio_worker.silence_immediately()
        self.btn_pause.setText("⏸ PAUSE")
        self._lifecycle_state = AppLifecycleState.IDLE_READY

    def _on_lifecycle_state_changed(self, state_obj: object, message: str) -> None:
        st = state_obj if isinstance(state_obj, AppLifecycleState) else AppLifecycleState.IDLE_READY
        self._lifecycle_state = st
        is_reconn = st == AppLifecycleState.CAMERA_RECONNECTING
        self.audio_worker.set_camera_reconnecting(is_reconn)
        self.lbl_status.setText(f"Trạng thái: {st.value} | {message}")
        if is_reconn and self._last_result is not None and self._last_result.frame_bgr is not None:
            self._render_and_present_result(self._last_result, record_to_blackbox=False)

    def inject_perception_result(self, result: FramePerceptionResult, record_to_blackbox: bool = True) -> float:
        """Direct synchronous presentation helper (used by automated tests & custom replay hooks).
        Returns measured UI HUD render latency in milliseconds."""
        self._last_result = result
        return self._render_and_present_result(result, record_to_blackbox=record_to_blackbox)

    def _on_gui_tick(self) -> None:
        if self.recorder_worker.is_recording:
            el = int(time.perf_counter() - self._rec_start_s)
            self.btn_rec.setText(f"● REC {el // 60:02d}:{el % 60:02d}")

        res = self.result_slot.try_get_unread()
        if res is not None:
            self._last_result = res
            self._render_and_present_result(res, record_to_blackbox=True)

    def _render_and_present_result(self, res: FramePerceptionResult, record_to_blackbox: bool) -> float:
        if res.frame_bgr is None:
            return 0.0
        hw_snap = self.hw_monitor.get_latest_telemetry()
        res.hardware_telemetry.gpu_temp_c = hw_snap.gpu_temp_c
        if hw_snap.gpu_vram_used_mb > 0.0:
            res.hardware_telemetry.gpu_vram_mb = hw_snap.gpu_vram_used_mb

        rec_dict = res.to_json_dict(include_raw_lanes=False)
        is_reconn = self._lifecycle_state == AppLifecycleState.CAMERA_RECONNECTING
        hud_bgr = self.hud_renderer.render(res.frame_bgr, rec_dict, camera_reconnecting=is_reconn)
        ui_ms = self.hud_renderer.last_render_ms
        res.timing_ms.ui = ui_ms

        self._last_hud_bgr = hud_bgr
        self.video_canvas.update_frame_bgr(hud_bgr)
        self.panel_source.update_telemetry(res.timing_ms)
        self.panel_calib.update_foe_progress(
            res.road_context.foe_x_px,
            res.road_context.horizon_y_px,
            res.road_context.calib_confidence_pct,
        )
        if self._lifecycle_state == AppLifecycleState.CALIBRATING_FOE and res.road_context.calib_confidence_pct >= 100.0:
            self._lifecycle_state = AppLifecycleState.RUNNING_LIVE

        tot_ai = max(0.1, res.timing_ms.total_ai)
        fps = 1000.0 / tot_ai
        temp_str = f"{hw_snap.gpu_temp_c:.0f}°C" if hw_snap.gpu_temp_c > 0 else "N/A"
        self.lbl_top_perf.setText(f"AI: {tot_ai:.1f}ms ({fps:.1f} FPS) | GPU: {temp_str}")
        self.lbl_ck_perf.setText(f"{fps:.0f} FPS | {temp_str}")
        self.lbl_status.setText(
            f"Trạng thái: {self._lifecycle_state.value} ({res.active_backend}) | "
            f"Det:{res.timing_ms.det:.1f}ms Dep:{res.timing_ms.dep:.1f}ms "
            f"Lan:{res.timing_ms.lan:.1f}ms Fus:{res.timing_ms.fus:.1f}ms UI:{ui_ms:.2f}ms | "
            f"VRAM: {res.hardware_telemetry.gpu_vram_mb:.0f} MB"
        )

        if record_to_blackbox:
            self.audio_worker.evaluate_and_trigger(res)
            if self.recorder_worker.is_recording:
                self.recorder_worker.enqueue_frame(hud_bgr, res)
        return ui_ms

    def closeEvent(self, event: QCloseEvent) -> None:
        self._lifecycle_state = AppLifecycleState.GRACEFUL_SHUTDOWN
        self._gui_timer.stop()
        self.stop_pipeline_run()
        if self.recorder_worker.is_recording:
            self.recorder_worker.stop_recording()
        self.audio_worker.close()
        self.hw_monitor.stop()
        if self.pipeline is not None:
            self.pipeline.close()
            self.pipeline = None
        if self._owns_cfg_mgr:
            self.config_manager.close()
        super().closeEvent(event)


__all__ = ["MainWindow", "PerceptionWorkerThread"]
