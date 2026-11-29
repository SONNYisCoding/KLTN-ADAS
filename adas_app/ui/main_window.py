"""
`adas_app/ui/main_window.py` — Desktop Split-View & In-Vehicle Fullscreen Cockpit Main Window
=============================================================================================
Implements Wireframe 2 (`1440 x 840 px`), Wireframe 3 (`Cockpit Fullscreen` with `>= 48 px`
touch bar), Section 3.1–3.2 (`Zero-Queue-Lag` 5-thread orchestration & `PAUSED` instant HUD
re-render), Section 5.5 (full keyboard shortcut table), interactive `START / PAUSE / STOP`
transport states, and hot-swappable `I18nManager` multi-language support (`EN` default, `VI`,
and extensible JSON locales).
"""

from __future__ import annotations

import threading
import time
from pathlib import Path
from typing import Dict, Optional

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
    QScrollArea,
    QSizePolicy,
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
from adas_app.ui.i18n import DEFAULT_LANGUAGE, I18nManager, get_i18n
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


class _SidebarScrollArea(QScrollArea):
    """Vertical-only scroll wrapper that clamps its child panel width strictly to `viewport().width()`."""

    def __init__(self, panel: QWidget) -> None:
        super().__init__()
        self._panel = panel
        self.setObjectName("SidebarScroll")
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setWidget(panel)

    def resizeEvent(self, event) -> None:  # type: ignore[override]
        super().resizeEvent(event)
        vw = self.viewport().width()
        if vw > 40:
            self._panel.setMaximumWidth(vw)


def _wrap_in_sidebar_scroll(panel: QWidget) -> QScrollArea:
    return _SidebarScrollArea(panel)


class MainWindow(QMainWindow):
    """Primary ADAS Window supporting Desktop Engineering Split-View & In-Vehicle Cockpit Fullscreen."""

    lifecycle_state_signal = Signal(object, str)

    def __init__(
        self,
        config_manager: Optional[ADASConfigManager] = None,
        pipeline: Optional[ADASPerceptionPipeline] = None,
        start_cockpit: bool = False,
        audio_worker: Optional[AudioAlertWorker] = None,
        i18n: Optional[I18nManager] = None,
    ) -> None:
        super().__init__()
        self.resize(1440, 840)
        self.setStyleSheet(DARK_AUTOMOTIVE_QSS)

        self.config_manager = config_manager or ADASConfigManager()
        self._owns_cfg_mgr = config_manager is None
        snap = self.config_manager.get_snapshot()

        init_lang = str(snap.yaml_dict.get("hud_display", {}).get("language", DEFAULT_LANGUAGE))
        self.i18n: I18nManager = i18n or get_i18n()
        self.i18n.set_language(init_lang, notify=False)

        self.pipeline = pipeline
        self._lifecycle_state = (
            AppLifecycleState.IDLE_READY if pipeline is not None else AppLifecycleState.BOOT_CHECK
        )
        self._cockpit_mode = False
        self._rec_start_s = 0.0
        self._last_result: Optional[FramePerceptionResult] = None
        self._last_hud_bgr: Optional[np.ndarray] = None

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
        self.retranslate_ui()
        self._sync_ui_from_snapshot(snap)
        self._update_transport_buttons()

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

        # 1. Desktop Top Toolbar (2 clean aligned rows)
        self.top_toolbar = QFrame()
        self.top_toolbar.setObjectName("TopToolbar")
        tb_lay = QVBoxLayout(self.top_toolbar)
        tb_lay.setContentsMargins(12, 7, 12, 7)
        tb_lay.setSpacing(6)

        row1 = QHBoxLayout()
        row1.setSpacing(8)
        lbl_logo = QLabel(f"KLTN-ADAS v{adas_app.__version__}")
        lbl_logo.setStyleSheet("font-size: 15px; font-weight: 800; color: #38BDF8; padding-right: 4px;")
        row1.addWidget(lbl_logo)

        self.lbl_profile = QLabel()
        self.lbl_profile.setStyleSheet("color: #CBD5E1; font-weight: 600;")
        row1.addWidget(self.lbl_profile)

        self.cmb_profile = QComboBox()
        self.cmb_profile.setCursor(Qt.CursorShape.PointingHandCursor)
        self.cmb_profile.setMinimumWidth(175)
        for pf in ("kitti_p2_calibrated.yaml", "usb_dashcam_1080p_sedan.yaml", "jetson_csi_720p_suv.yaml"):
            self.cmb_profile.addItem(pf.replace(".yaml", ""), pf)
        self.cmb_profile.currentIndexChanged.connect(self._on_profile_selected)
        row1.addWidget(self.cmb_profile)

        self.lbl_lang = QLabel()
        self.lbl_lang.setStyleSheet("color: #CBD5E1; font-weight: 600; padding-left: 4px;")
        row1.addWidget(self.lbl_lang)

        self.cmb_lang = QComboBox()
        self.cmb_lang.setCursor(Qt.CursorShape.PointingHandCursor)
        self.cmb_lang.setMinimumWidth(128)
        for loc in self.i18n.available_locales():
            self.cmb_lang.addItem(f"🌐 {loc.display}", loc.code)
        self.cmb_lang.currentIndexChanged.connect(self._on_language_selected)
        row1.addWidget(self.cmb_lang)

        row1.addStretch(1)

        self.btn_start = QPushButton()
        self.btn_start.setObjectName("StartBtn")
        self.btn_pause = QPushButton()
        self.btn_pause.setObjectName("PauseBtn")
        self.btn_pause.setCheckable(True)
        self.btn_stop = QPushButton()
        self.btn_stop.setObjectName("StopBtn")
        self.btn_rec = QPushButton()
        self.btn_rec.setObjectName("RecBtn")
        self.btn_rec.setCheckable(True)
        self.btn_cockpit = QPushButton()
        self.btn_sidebar_toggle = QPushButton(">>")

        self.btn_start.clicked.connect(self.start_pipeline_run)
        self.btn_pause.clicked.connect(self.toggle_pause_resume)
        self.btn_stop.clicked.connect(self.stop_pipeline_run)
        self.btn_rec.clicked.connect(self.toggle_recording)
        self.btn_cockpit.clicked.connect(lambda: self.set_cockpit_mode(not self._cockpit_mode))
        self.btn_sidebar_toggle.clicked.connect(self.toggle_right_sidebar)

        for b in (self.btn_start, self.btn_pause, self.btn_stop, self.btn_rec, self.btn_cockpit, self.btn_sidebar_toggle):
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            row1.addWidget(b)
        tb_lay.addLayout(row1)

        row2 = QHBoxLayout()
        row2.setSpacing(12)
        self.lbl_hud_mode = QLabel()
        self.lbl_hud_mode.setStyleSheet("color: #CBD5E1; font-weight: 600;")
        row2.addWidget(self.lbl_hud_mode)

        self._rad_presets: Dict[str, QRadioButton] = {}
        self._rad_i18n_keys = {
            "DRIVER_MINIMAL": "window.preset_minimal",
            "ADAS_STANDARD": "window.preset_standard",
            "ENGINEERING_FULL": "window.preset_full",
            "CUSTOM": "window.preset_custom",
        }
        for p_key in ("DRIVER_MINIMAL", "ADAS_STANDARD", "ENGINEERING_FULL", "CUSTOM"):
            rb = QRadioButton()
            rb.setCursor(Qt.CursorShape.PointingHandCursor)
            rb.clicked.connect(lambda _c=False, k=p_key: self.panel_hud.apply_preset(k))
            self._rad_presets[p_key] = rb
            row2.addWidget(rb)

        row2.addStretch(1)
        self.btn_mute = QPushButton()
        self.btn_mute.setCheckable(True)
        self.btn_mute.setChecked(True)
        self.btn_mute.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_mute.clicked.connect(self.toggle_mute_audio)
        row2.addWidget(self.btn_mute)

        self.lbl_top_perf = QLabel()
        self._apply_perf_badge_style(0.0)
        row2.addWidget(self.lbl_top_perf)
        tb_lay.addLayout(row2)
        outer.addWidget(self.top_toolbar)

        # 2. Center Split Area: VideoCanvasWidget + Right Control Sidebar (382 px, scroll-protected)
        mid_row = QHBoxLayout()
        mid_row.setSpacing(8)
        self.video_canvas = VideoCanvasWidget()
        self.video_canvas.calibration_dragged.connect(self._on_canvas_calibration_dragged)
        mid_row.addWidget(self.video_canvas, 1)

        self.right_sidebar = QTabWidget()
        self.right_sidebar.setFixedWidth(392)
        self.right_sidebar.setUsesScrollButtons(False)
        self.right_sidebar.tabBar().setExpanding(True)
        self.right_sidebar.tabBar().setDocumentMode(True)
        self.right_sidebar.tabBar().setCursor(Qt.CursorShape.PointingHandCursor)
        self.panel_source = SourceHardwarePanel(self.config_manager, i18n=self.i18n)
        self.panel_calib = CalibrationPanel(self.config_manager, i18n=self.i18n)
        self.panel_hud = HUDLayersPanel(self.config_manager, i18n=self.i18n)
        self.panel_safety = SafetyISOPanel(self.config_manager, i18n=self.i18n)

        self.panel_source.rebuild_engine_requested.connect(self._on_rebuild_engine_dialog)
        self.panel_calib.start_foe_requested.connect(self.trigger_auto_foe_calibration)
        self.panel_calib.visual_changed.connect(self._on_any_visual_config_changed)
        self.panel_hud.hud_changed.connect(self._on_any_visual_config_changed)
        self.panel_safety.thresholds_changed.connect(self._on_any_visual_config_changed)

        self.right_sidebar.addTab(_wrap_in_sidebar_scroll(self.panel_source), "")
        self.right_sidebar.addTab(_wrap_in_sidebar_scroll(self.panel_calib), "")
        self.right_sidebar.addTab(_wrap_in_sidebar_scroll(self.panel_hud), "")
        self.right_sidebar.addTab(_wrap_in_sidebar_scroll(self.panel_safety), "")
        mid_row.addWidget(self.right_sidebar)
        outer.addLayout(mid_row, 1)

        # 3. Desktop Bottom Status Bar
        self.bottom_status = QFrame()
        self.bottom_status.setObjectName("BottomStatusBar")
        bs_lay = QHBoxLayout(self.bottom_status)
        bs_lay.setContentsMargins(12, 5, 12, 5)
        self.lbl_status = QLabel()
        self.lbl_status.setStyleSheet("font-family: Consolas, monospace; font-size: 12px; color: #CBD5E1;")
        bs_lay.addWidget(self.lbl_status)
        outer.addWidget(self.bottom_status)

        # 4. In-Vehicle Cockpit Touch Bar (>= 48 px height, dynamic button sizing — Wireframe 3)
        self.cockpit_bar = QFrame()
        self.cockpit_bar.setObjectName("CockpitBottomBar")
        self.cockpit_bar.setMinimumHeight(54)
        ck_lay = QHBoxLayout(self.cockpit_bar)
        ck_lay.setContentsMargins(8, 5, 8, 5)
        ck_lay.setSpacing(6)

        self.btn_ck_stop = QPushButton()
        self.btn_ck_stop.setObjectName("StartBtn")
        self.btn_ck_hud = QPushButton()
        self.btn_ck_ego = QPushButton()
        self.btn_ck_ego.setCheckable(True)
        self.btn_ck_out = QPushButton()
        self.btn_ck_out.setCheckable(True)
        self.btn_ck_calib = QPushButton()
        self.btn_ck_rec = QPushButton()
        self.btn_ck_rec.setObjectName("RecBtn")
        self.btn_ck_rec.setCheckable(True)
        self.btn_ck_audio = QPushButton("🔊")
        self.btn_ck_audio.setCheckable(True)
        self.lbl_ck_perf = QLabel()
        self.lbl_ck_perf.setStyleSheet(
            "font-family: Consolas, monospace; font-weight: 700; font-size: 14px; "
            "color: #4ADE80; padding: 0 8px;"
        )
        self.btn_ck_exit = QPushButton()

        self.btn_ck_stop.clicked.connect(self._on_cockpit_start_stop_clicked)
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
            self.btn_ck_exit,
        ):
            w_ck.setMinimumHeight(42)
            w_ck.setSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)
            w_ck.setCursor(Qt.CursorShape.PointingHandCursor)

        for w_left in (
            self.btn_ck_stop,
            self.btn_ck_hud,
            self.btn_ck_ego,
            self.btn_ck_out,
            self.btn_ck_calib,
            self.btn_ck_rec,
            self.btn_ck_audio,
        ):
            ck_lay.addWidget(w_left)
        ck_lay.addStretch(1)
        ck_lay.addWidget(self.lbl_ck_perf)
        ck_lay.addWidget(self.btn_ck_exit)
        self.cockpit_bar.setVisible(False)
        outer.addWidget(self.cockpit_bar)

    def _apply_perf_badge_style(self, ai_ms: float) -> None:
        if ai_ms <= 0.01:
            fg, bg, bd = "#4ADE80", "#0E1C18", "#1F4236"
        elif ai_ms <= 35.0:
            fg, bg, bd = "#4ADE80", "#0E1F19", "#22C55E"
        elif ai_ms <= 80.0:
            fg, bg, bd = "#FBBF24", "#21190B", "#D97706"
        else:
            fg, bg, bd = "#F87171", "#241115", "#DC2626"
        self.lbl_top_perf.setStyleSheet(
            f"font-family: Consolas, monospace; font-weight: 700; font-size: 12px; "
            f"color: {fg}; background-color: {bg}; border: 1px solid {bd}; "
            f"border-radius: 5px; padding: 4px 10px;"
        )

    # ------------------------------------------------------------------
    # Localization (Hot-Swappable EN / VI / Extensible JSON Locales)
    # ------------------------------------------------------------------

    def set_language(self, lang_code: str, persist: bool = True) -> str:
        active = self.i18n.set_language(lang_code, notify=True)
        self.config_manager.update_values({"hud_display": {"language": active}}, persist=persist)
        idx = self.cmb_lang.findData(active)
        if idx >= 0 and self.cmb_lang.currentIndex() != idx:
            self.cmb_lang.blockSignals(True)
            self.cmb_lang.setCurrentIndex(idx)
            self.cmb_lang.blockSignals(False)
        self.retranslate_ui()
        self._sync_ui_from_snapshot(self.config_manager.get_snapshot())
        self._update_transport_buttons()
        return active

    def _on_language_selected(self) -> None:
        code = str(self.cmb_lang.currentData() or DEFAULT_LANGUAGE)
        self.set_language(code, persist=True)

    def retranslate_ui(self) -> None:
        tr = self.i18n.tr
        self.setWindowTitle(tr("window.title", version=adas_app.__version__))
        self.lbl_profile.setText(tr("window.profile_label"))
        self.lbl_lang.setText(tr("window.lang_label"))
        self.cmb_lang.setToolTip(tr("window.lang_tooltip"))
        self.lbl_hud_mode.setText(tr("window.hud_mode_label"))

        for p_key, rb in self._rad_presets.items():
            rb.setText(tr(self._rad_i18n_keys[p_key]))

        if not self.recorder_worker.is_recording:
            self.btn_rec.setText(tr("window.btn_rec_idle"))
        self.btn_cockpit.setText(tr("window.btn_cockpit"))

        self.right_sidebar.setTabText(0, tr("window.tab_source"))
        self.right_sidebar.setTabText(1, tr("window.tab_calib"))
        self.right_sidebar.setTabText(2, tr("window.tab_hud"))
        self.right_sidebar.setTabText(3, tr("window.tab_safety"))

        self.panel_source.retranslate_ui()
        self.panel_calib.retranslate_ui()
        self.panel_hud.retranslate_ui()
        self.panel_safety.retranslate_ui()

        self.btn_ck_calib.setText(tr("cockpit.btn_calib"))
        self.btn_ck_rec.setText(tr("cockpit.btn_rec"))
        self.btn_ck_exit.setText(tr("cockpit.btn_desktop"))

        if self._last_result is None:
            self.lbl_top_perf.setText(tr("window.perf_idle"))
            self.lbl_ck_perf.setText(tr("cockpit.perf_idle"))
            self.lbl_status.setText(tr("window.status_ready"))
        else:
            r = self._last_result
            tot_ai = max(0.1, r.timing_ms.total_ai)
            fps = 1000.0 / tot_ai
            temp_str = f"{r.hardware_telemetry.gpu_temp_c:.0f}°C" if r.hardware_telemetry.gpu_temp_c > 0 else "N/A"
            self.lbl_top_perf.setText(tr("window.perf_fmt", ai_ms=tot_ai, fps=fps, temp=temp_str))
            self.lbl_ck_perf.setText(tr("cockpit.perf_fmt", fps=fps, temp=temp_str))
            self.lbl_status.setText(
                tr(
                    "window.status_live_fmt",
                    state=self._lifecycle_state.value,
                    backend=r.active_backend,
                    det=r.timing_ms.det,
                    dep=r.timing_ms.dep,
                    lan=r.timing_ms.lan,
                    fus=r.timing_ms.fus,
                    ui=r.timing_ms.ui,
                    vram=r.hardware_telemetry.gpu_vram_mb,
                )
            )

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
    # Transport Button States & Live Controls
    # ------------------------------------------------------------------

    def _is_pipeline_active(self) -> bool:
        return (self.grabber_thread is not None and self.grabber_thread.is_alive()) or (
            self._lifecycle_state
            in (
                AppLifecycleState.RUNNING_LIVE,
                AppLifecycleState.PAUSED,
                AppLifecycleState.CALIBRATING_FOE,
                AppLifecycleState.CAMERA_RECONNECTING,
            )
            and self.grabber_thread is not None
        )

    def _update_transport_buttons(self) -> None:
        tr = self.i18n.tr
        active = self._is_pipeline_active()
        paused = bool(self.grabber_thread is not None and self.grabber_thread.is_paused) or (
            self._lifecycle_state == AppLifecycleState.PAUSED and self.grabber_thread is not None
        )
        can_pause = bool(active and self.grabber_thread is not None and not self.grabber_thread.is_live_camera)

        self.btn_start.setEnabled(not active)
        self.btn_start.setText(tr("window.btn_running") if active else tr("window.btn_start"))

        self.btn_pause.setEnabled(can_pause)
        self.btn_pause.blockSignals(True)
        self.btn_pause.setChecked(paused)
        self.btn_pause.blockSignals(False)
        self.btn_pause.setText(tr("window.btn_resume") if paused else tr("window.btn_pause"))

        self.btn_stop.setEnabled(active)
        self.btn_stop.setText(tr("window.btn_stop"))

        target_ck_obj = "StopBtn" if active else "StartBtn"
        self.btn_ck_stop.setText(tr("cockpit.btn_stop") if active else tr("cockpit.btn_start"))
        if self.btn_ck_stop.objectName() != target_ck_obj:
            self.btn_ck_stop.setObjectName(target_ck_obj)
            st = self.btn_ck_stop.style()
            if st is not None:
                st.unpolish(self.btn_ck_stop)
                st.polish(self.btn_ck_stop)

    def _on_cockpit_start_stop_clicked(self) -> None:
        if self._is_pipeline_active():
            self.stop_pipeline_run()
        else:
            self.start_pipeline_run()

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
        tr = self.i18n.tr
        if self.recorder_worker.is_recording:
            sdir = self.recorder_worker.stop_recording()
            self.btn_rec.setChecked(False)
            self.btn_rec.setText(tr("window.btn_rec_idle"))
            self.btn_ck_rec.setChecked(False)
            if sdir is not None:
                self.lbl_status.setText(tr("window.status_saved_rec", name=sdir.name))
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
        self.lbl_status.setText(self.i18n.tr("window.status_saved_snap", name=png_p.name))
        return png_p

    def trigger_auto_foe_calibration(self) -> None:
        if self.pipeline is not None:
            self.pipeline.start_foe_calibration(target_samples=45)
            self._on_lifecycle_state_changed(
                AppLifecycleState.CALIBRATING_FOE,
                self.i18n.tr("window.status_calibrating"),
            )

    def _on_profile_selected(self) -> None:
        pf_name = str(self.cmb_profile.currentData() or "")
        pf_path = adas_app.CONFIGS_DIR / "profiles" / pf_name
        if pf_path.is_file():
            from adas_app.core.adas_config_hud import load_adas_yaml

            loaded = load_adas_yaml(pf_path)
            # Preserve active UI language across profile switches
            loaded.setdefault("hud_display", {})["language"] = self.i18n.language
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
        tr = self.i18n.tr
        ycfg = snap.yaml_dict
        snap_lang = str(ycfg.get("hud_display", {}).get("language", DEFAULT_LANGUAGE)).lower()
        if snap_lang != self.i18n.language:
            self.i18n.set_language(snap_lang, notify=False)
            self.retranslate_ui()
        lang_idx = self.cmb_lang.findData(self.i18n.language)
        if lang_idx >= 0 and self.cmb_lang.currentIndex() != lang_idx:
            self.cmb_lang.blockSignals(True)
            self.cmb_lang.setCurrentIndex(lang_idx)
            self.cmb_lang.blockSignals(False)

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
        self.btn_mute.setText(tr("window.btn_audio_on") if aud_on else tr("window.btn_audio_mute"))
        self.btn_mute.blockSignals(False)

        self.btn_ck_audio.blockSignals(True)
        self.btn_ck_audio.setChecked(aud_on)
        self.btn_ck_audio.setText("🔊" if aud_on else "🔇")
        self.btn_ck_audio.blockSignals(False)

        st_on = tr("cockpit.state_on")
        st_off = tr("cockpit.state_off")
        self.btn_ck_ego.blockSignals(True)
        self.btn_ck_ego.setChecked(in_on)
        self.btn_ck_ego.setText(tr("cockpit.btn_ego_fmt", state=st_on if in_on else st_off))
        self.btn_ck_ego.blockSignals(False)

        self.btn_ck_out.blockSignals(True)
        self.btn_ck_out.setChecked(out_on)
        self.btn_ck_out.setText(tr("cockpit.btn_out_fmt", state=st_on if out_on else st_off))
        self.btn_ck_out.blockSignals(False)

        hud_short = {
            "DRIVER_MINIMAL": tr("cockpit.hud_minimal"),
            "ADAS_STANDARD": tr("cockpit.hud_standard"),
            "ENGINEERING_FULL": tr("cockpit.hud_full"),
            "CUSTOM": tr("cockpit.hud_custom"),
        }.get(pmode, pmode)
        self.btn_ck_hud.setText(tr("cockpit.btn_hud_fmt", mode=hud_short))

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
        dlg = EngineBuildDialog(self.config_manager, parent=self, i18n=self.i18n)
        dlg.start_build()
        if dlg.exec() == EngineBuildDialog.DialogCode.Accepted and dlg.built_pipeline is not None:
            self.pipeline = dlg.built_pipeline
            self._lifecycle_state = AppLifecycleState.IDLE_READY
            self._update_transport_buttons()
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
        self._lifecycle_state = AppLifecycleState.RUNNING_LIVE
        self.perception_thread = PerceptionWorkerThread(self.pipeline, self.frame_slot, self.result_slot)
        self.grabber_thread = CameraGrabberThread(
            source_config=src_cfg,
            frame_slot=self.frame_slot,
            on_state_change=lambda st, msg: self.lifecycle_state_signal.emit(st, msg),
        )
        self.perception_thread.start()
        self.grabber_thread.start()
        self._update_transport_buttons()

    def toggle_pause_resume(self) -> None:
        if self.grabber_thread is None or self.grabber_thread.is_live_camera:
            return
        if self.grabber_thread.is_paused:
            self.grabber_thread.resume()
            self._lifecycle_state = AppLifecycleState.RUNNING_LIVE
        else:
            self.grabber_thread.pause()
            self._lifecycle_state = AppLifecycleState.PAUSED
        self._update_transport_buttons()

    def stop_pipeline_run(self) -> None:
        had_threads = (self.grabber_thread is not None) or (self.perception_thread is not None)
        if self.grabber_thread is not None:
            self.grabber_thread.stop()
            self.grabber_thread.join(timeout=1.5)
            self.grabber_thread = None
        if self.perception_thread is not None:
            self.perception_thread.stop()
            self.perception_thread.join(timeout=1.5)
            self.perception_thread = None
        self.audio_worker.silence_immediately()
        self._lifecycle_state = AppLifecycleState.IDLE_READY
        self._update_transport_buttons()
        if had_threads:
            self.lbl_status.setText(self.i18n.tr("window.status_stopped"))

    def _on_lifecycle_state_changed(self, state_obj: object, message: str) -> None:
        st = state_obj if isinstance(state_obj, AppLifecycleState) else AppLifecycleState.IDLE_READY
        self._lifecycle_state = st
        is_reconn = st == AppLifecycleState.CAMERA_RECONNECTING
        self.audio_worker.set_camera_reconnecting(is_reconn)
        self.lbl_status.setText(self.i18n.tr("window.status_state_fmt", state=st.value, msg=message))
        self._update_transport_buttons()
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
            self.btn_rec.setText(self.i18n.tr("window.btn_rec_fmt", mm=el // 60, ss=el % 60))

        res = self.result_slot.try_get_unread()
        if res is not None:
            self._last_result = res
            self._render_and_present_result(res, record_to_blackbox=True)
        elif (
            self.grabber_thread is not None
            and not self.grabber_thread.is_alive()
            and self.result_slot.is_eof
        ):
            # Finite video / image sequence reached EOF -> cleanly restore START / STOP states
            self.stop_pipeline_run()

    def _render_and_present_result(self, res: FramePerceptionResult, record_to_blackbox: bool) -> float:
        if res.frame_bgr is None:
            return 0.0
        tr = self.i18n.tr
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
            self._update_transport_buttons()

        tot_ai = max(0.1, res.timing_ms.total_ai)
        fps = 1000.0 / tot_ai
        temp_str = f"{hw_snap.gpu_temp_c:.0f}°C" if hw_snap.gpu_temp_c > 0 else "N/A"
        self._apply_perf_badge_style(tot_ai)
        self.lbl_top_perf.setText(tr("window.perf_fmt", ai_ms=tot_ai, fps=fps, temp=temp_str))
        self.lbl_ck_perf.setText(tr("cockpit.perf_fmt", fps=fps, temp=temp_str))
        self.lbl_status.setText(
            tr(
                "window.status_live_fmt",
                state=self._lifecycle_state.value,
                backend=res.active_backend,
                det=res.timing_ms.det,
                dep=res.timing_ms.dep,
                lan=res.timing_ms.lan,
                fus=res.timing_ms.fus,
                ui=ui_ms,
                vram=res.hardware_telemetry.gpu_vram_mb,
            )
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
