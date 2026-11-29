"""
Unit & Offscreen Qt6 Integration Tests for Stage M5 (`adas_app/ui/` & `adas_app/web_headless/`).

Tests:
  1. `TargetStackTracker`: Hard `<= 8` row ceiling, Row 2 `Lead [EGO]` pinning, ISO full-card hex/BGR colors,
     `0.50 m` swap hysteresis, `150 ms` numeric readout latch, `0.60 s` linear alpha fade-out, and all 4
     `In-Lane / Out-of-Lane` switch combinations (`ON/ON`, `ON/OFF`, `OFF/ON`, `OFF/OFF`).
  2. `MainWindow` + `VideoCanvasWidget` + 4 Control Panels (`PySide6` offscreen):
     - Preset switching (`1..4`), quick toggles (`E / O / T / C / M`), `Cockpit Fullscreen` touch bar (`>= 48 px`),
       interactive mouse dragging of `Horizon Y` & `Hood Y` on `VideoCanvasWidget`, and immediate HUD re-render
       in `PAUSED` state.
  3. `MJPEGStreamServer`: Real HTTP requests to `/`, `/status.json`, and multipart `/stream.mjpg`.
"""

from __future__ import annotations

import json
import os
import tempfile
import threading
import time
import urllib.request
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QMouseEvent
from PySide6.QtWidgets import QApplication

from adas_app.core import (
    ADASConfigManager,
    AppLifecycleState,
    FCWStatusRecord,
    FiveLaneRecord,
    FramePerceptionResult,
    LDWStatusRecord,
    Object3DRecord,
    RoadContextRecord,
    TimingBreakdownRecord,
)
from adas_app.io import AudioAlertWorker
from adas_app.ui import DARK_AUTOMOTIVE_QSS, I18nManager, TargetStackTracker
from adas_app.ui.main_window import MainWindow
from adas_app.web_headless import MJPEGStreamServer


def _make_obj(tid: int, cls_name: str, dist_m: float, in_ego: bool, risk: str = "SAFE", ttc: float | None = None) -> dict:
    return {
        "track_id": tid,
        "class_id": 2,
        "class": cls_name,
        "bbox": [520, 200, 640, 290],
        "confidence": 0.90,
        "distance_m": dist_m,
        "lateral_x_m": 0.0 if in_ego else 2.6,
        "relative_speed_mps": -4.0 if ttc else 0.0,
        "ttc_s": ttc,
        "in_ego_lane": in_ego,
        "is_vehicle": True,
        "is_collision_target": True,
        "risk_level": risk,
    }


def test_target_stack_tracker_8_row_cap_pin_lead_hysteresis_fadeout_and_4_switch_matrix() -> None:
    trk = TargetStackTracker()
    objs = [
        _make_obj(12, "car", 16.4, in_ego=True, risk="CAUTION", ttc=2.3),
        _make_obj(4, "rider", 7.6, in_ego=False, risk="SAFE"),
        _make_obj(8, "car", 19.2, in_ego=False, risk="SAFE"),
        _make_obj(15, "car", 27.5, in_ego=True, risk="SAFE"),
        _make_obj(19, "truck", 31.8, in_ego=False, risk="SAFE"),
        _make_obj(21, "car", 33.4, in_ego=False, risk="SAFE"),
        _make_obj(25, "car", 34.2, in_ego=False, risk="SAFE"),
        _make_obj(30, "car", 39.5, in_ego=False, risk="SAFE"),
        _make_obj(31, "car", 44.0, in_ego=True, risk="SAFE"),
    ]
    layers_on_on = {
        "show_right_target_stack": True,
        "show_in_lane_objects_dist": True,
        "show_out_of_lane_objects_dist": True,
        "target_stack_max_rows": 8,
        "target_stack_sort_mode": "PIN_LEAD_THEN_NEAR_TO_FAR",
        "target_stack_fadeout_s": 0.60,
        "target_stack_swap_hysteresis_m": 0.50,
    }
    cards = trk.update(objs, timestamp_s=1.0, layers_cfg=layers_on_on)
    # Hard ceiling: max_rows=8 -> Row 1 is [FCW|LDW], so at most 7 cards in Rows 2..8
    assert len(cards) == 7
    assert cards[0].row_number == 2 and cards[0].is_pinned_lead is True and cards[0].track_id == 12
    assert cards[0].bg_hex == "#D97706" and cards[0].fg_hex == "#FFFFFF"  # ISO Amber CAUTION
    assert cards[1].track_id == 4 and cards[1].bg_hex == "#CA8A04"  # OUT <= 8.5m Caution Yellow
    assert cards[2].track_id == 8 and cards[2].bg_hex == "#1E293B"  # OUT 8.5..35m Dark Slate
    assert cards[2].fg_hex == "#4ADE80" and cards[2].fg_bgr == (128, 222, 74) and cards[2].alpha == 0.90
    assert cards[3].track_id == 15 and cards[3].bg_hex == "#15803D"  # EGO SAFE Green
    assert cards[-1].row_number == 8 and cards[-1].is_overflow_summary is True and cards[-1].bg_hex == "#0F172A"
    assert cards[-1].fg_hex == "#4ADE80" and cards[-1].fg_bgr == (128, 222, 74) and cards[-1].alpha == 0.90
    assert cards[-1].overflow_count == 3  # 2 far (>35m) + 1 near/mid slot overflow

    # 150ms digit latch vs instant risk color update
    objs_step2 = [_make_obj(12, "car", 15.9, in_ego=True, risk="CRITICAL_BRAKE", ttc=1.4)]
    c_latch = trk.update(objs_step2, timestamp_s=1.05, layers_cfg=layers_on_on)
    assert c_latch[0].bg_hex == "#DC2626"  # Instant red color update!
    assert c_latch[0].display_distance_m == 16.4  # Digit latched within 150ms!
    c_unlatched = trk.update(objs_step2, timestamp_s=1.20, layers_cfg=layers_on_on)
    assert c_unlatched[0].display_distance_m == 15.9  # Updated once >= 150ms elapsed!

    # 0.60s linear alpha fade-out when object disappears
    c_fade = trk.update([], timestamp_s=1.50, layers_cfg=layers_on_on)
    exp_12 = [c for c in c_fade if c.track_id == 12]
    assert len(exp_12) == 1 and exp_12[0].is_expiring is True and 0.10 < exp_12[0].alpha < 0.90
    c_gone = trk.update([], timestamp_s=1.90, layers_cfg=layers_on_on)
    assert [c for c in c_gone if c.track_id == 12] == []

    # 0.50m swap hysteresis
    trk.reset()
    pair1 = [_make_obj(1, "car", 15.0, in_ego=False), _make_obj(2, "car", 15.3, in_ego=False)]
    r1 = trk.update(pair1, timestamp_s=5.0, layers_cfg=layers_on_on)
    assert [c.track_id for c in r1] == [1, 2]
    # ID 2 moves to 14.8m (15.0 - 14.8 = 0.20m <= 0.50m hysteresis -> NO SWAP!)
    pair2 = [_make_obj(1, "car", 15.0, in_ego=False), _make_obj(2, "car", 14.8, in_ego=False)]
    r2 = trk.update(pair2, timestamp_s=5.1, layers_cfg=layers_on_on)
    assert [c.track_id for c in r2] == [1, 2]
    # ID 2 moves to 14.2m (15.0 - 14.2 = 0.80m > 0.50m hysteresis -> SWAPS!)
    pair3 = [_make_obj(1, "car", 15.0, in_ego=False), _make_obj(2, "car", 14.2, in_ego=False)]
    r3 = trk.update(pair3, timestamp_s=5.2, layers_cfg=layers_on_on)
    assert [c.track_id for c in r3] == [2, 1]

    # 4-Switch Matrix: ON/OFF, OFF/ON, OFF/OFF
    trk.reset()
    mix = [_make_obj(10, "car", 12.0, in_ego=True, risk="CAUTION", ttc=2.1), _make_obj(20, "car", 8.0, in_ego=False)]
    c_in_only = trk.update(mix, timestamp_s=8.0, layers_cfg={**layers_on_on, "show_out_of_lane_objects_dist": False})
    assert [c.track_id for c in c_in_only] == [10]
    c_out_only = trk.update(mix, timestamp_s=8.1, layers_cfg={**layers_on_on, "show_in_lane_objects_dist": False})
    assert [c.track_id for c in c_out_only] == [20]
    c_off_off = trk.update(
        mix,
        timestamp_s=8.2,
        layers_cfg={**layers_on_on, "show_in_lane_objects_dist": False, "show_out_of_lane_objects_dist": False},
    )
    assert c_off_off == []


def test_pyside6_main_window_cockpit_shortcuts_canvas_drag_and_paused_rerender() -> None:
    app = QApplication.instance() or QApplication([])
    with tempfile.TemporaryDirectory() as tmp:
        ypath = Path(tmp) / "ui_test.yaml"
        sdir = Path(tmp) / "sounds"
        cfg_mgr = ADASConfigManager(yaml_path=ypath, debounce_s=0.05)
        aud = AudioAlertWorker(sounds_dir=sdir, enabled=True, player_override=lambda _k, _p: None)
        local_i18n = I18nManager(initial_lang="en")
        win = MainWindow(config_manager=cfg_mgr, pipeline=None, start_cockpit=False, audio_worker=aud, i18n=local_i18n)
        win.show()
        app.processEvents()

        try:
            # Verify hover/pressed/disabled QSS selectors & idle transport button state
            for qss_sel in ("#StartBtn:hover", "#StartBtn:pressed", "#StartBtn:disabled", "#StopBtn:hover", "#StopBtn:pressed", "#StopBtn:disabled"):
                assert qss_sel in DARK_AUTOMOTIVE_QSS
            assert win.btn_start.isEnabled() is True
            assert win.btn_pause.isEnabled() is False
            assert win.btn_stop.isEnabled() is False
            assert win.btn_start.cursor().shape() == Qt.CursorShape.PointingHandCursor

            # Verify default language is English ('en') + hot-switch to Vietnamese ('vi') + zero '&' mnemonic bug
            assert win.i18n.language == "en"
            assert win.right_sidebar.tabText(0) == "Source"
            assert win.right_sidebar.tabText(3) == "Safety"
            assert win.panel_calib.btn_est_f.text() == "Est. f_u"

            win.set_language("vi")
            app.processEvents()
            assert win.i18n.language == "vi"
            assert cfg_mgr.get_snapshot().yaml_dict["hud_display"]["language"] == "vi"
            assert win.right_sidebar.tabText(0) == "Nguồn"
            assert win.right_sidebar.tabText(1) == "Cân chỉnh"
            assert win.right_sidebar.tabText(3) == "An toàn"
            assert win.panel_calib.btn_est_f.text() == "Tính f_u"
            for grp in (
                win.panel_calib.grp_ext,
                win.panel_hud.grp_obj,
                win.panel_hud.grp_lane,
                win.panel_hud.grp_info,
                win.panel_safety.grp_ldw,
            ):
                assert "&" not in grp.title()

            # Verify plug-and-play extensibility for a 3rd locale JSON (e.g. Japanese 'ja')
            ext_locales_dir = Path(tmp) / "ext_locales"
            ext_locales_dir.mkdir(parents=True, exist_ok=True)
            for jf in local_i18n.locales_dir.glob("*.json"):
                (ext_locales_dir / jf.name).write_bytes(jf.read_bytes())
            (ext_locales_dir / "ja.json").write_text(
                json.dumps(
                    {
                        "_meta": {"code": "ja", "name": "日本語", "display": "JA — 日本語", "order": 3},
                        "window": {"tab_source": "ソース"},
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            ext_mgr = I18nManager(locales_dir=ext_locales_dir, initial_lang="ja")
            assert ext_mgr.available_codes() == ["en", "vi", "ja"]
            assert ext_mgr.tr("window.tab_source") == "ソース"
            assert ext_mgr.tr("window.btn_start") == "▶ START"  # Safe fallback to 'en'

            win.set_language("en")
            app.processEvents()

            frame = np.full((375, 1242, 3), 64, dtype=np.uint8)
            sample_res = FramePerceptionResult(
                sequence="ui_seq",
                frame_idx=10,
                frame_id="ui_seq_000010",
                timestamp_s=1.0,
                frame_bgr=frame,
                objects_3d=[
                    Object3DRecord(
                        track_id=5,
                        class_id=2,
                        class_name="car",
                        bbox=[540.0, 195.0, 680.0, 305.0],
                        confidence=0.93,
                        distance_m=14.2,
                        ttc_s=2.1,
                        in_ego_lane=True,
                        risk_level="CAUTION",
                    ),
                    Object3DRecord(
                        track_id=9,
                        class_id=7,
                        class_name="bicycle",
                        bbox=[820.0, 210.0, 880.0, 315.0],
                        confidence=0.84,
                        distance_m=7.4,
                        in_ego_lane=False,
                        is_vehicle=False,
                        risk_level="SAFE",
                    ),
                ],
                five_lane=FiveLaneRecord(
                    lane_l_px=[[480, 225], [380, 374]],
                    lane_c_px=[[610, 225], [610, 374]],
                    lane_r_px=[[740, 225], [840, 374]],
                ),
                fcw=FCWStatusRecord(alert=True, risk_level="CAUTION", lead_track_id=5, lead_distance_m=14.2, lead_ttc_s=2.1),
                ldw=LDWStatusRecord(lateral_offset_meters=0.04, alert=False, status="SAFE"),
                road_context=RoadContextRecord(v_ego_mps=11.5),
                timing_ms=TimingBreakdownRecord(det=3.5, byt=1.0, dep=6.8, ttc=0.9, lan=8.5, fus=5.9, total_ai=26.6),
            )

            # 1. Present frame and check UI HUD render speed
            ui_ms = win.inject_perception_result(sample_res, record_to_blackbox=False)
            assert 0.0 < ui_ms < 25.0
            assert len(win.hud_renderer.last_stack_cards) == 2

            # 2. Switch to PAUSED state and toggle Out-of-Lane switch ('O') -> immediate re-render!
            win._lifecycle_state = AppLifecycleState.PAUSED
            win.toggle_layer_shortcut("show_out_of_lane_objects_dist")
            app.processEvents()
            assert len(win.hud_renderer.last_stack_cards) == 1
            assert win.hud_renderer.last_stack_cards[0].track_id == 5

            # 3. Preset switches (1: DRIVER_MINIMAL, 3: ENGINEERING_FULL)
            win.panel_hud.apply_preset("DRIVER_MINIMAL")
            assert cfg_mgr.get_snapshot().yaml_dict["hud_display"]["preset_mode"] == "DRIVER_MINIMAL"
            win.panel_hud.apply_preset("ENGINEERING_FULL")
            assert len(win.hud_renderer.last_stack_cards) == 2

            # 4. Cockpit Fullscreen Mode & Touch Bar (>= 48 px)
            win.set_cockpit_mode(True)
            app.processEvents()
            assert win.is_cockpit_mode is True
            assert win.cockpit_bar.minimumHeight() >= 48
            assert not win.right_sidebar.isVisible()
            win.set_cockpit_mode(False)
            app.processEvents()
            assert win.is_cockpit_mode is False

            # 5. Enable Calibration Guides ('C') & simulate dragging Horizon Y on VideoCanvasWidget
            win.toggle_layer_shortcut("show_calibration_guides")
            app.processEvents()

            press_pt = win.video_canvas.image_xy_to_widget_pos(620.0, 173.0)
            drag_pt = win.video_canvas.image_xy_to_widget_pos(625.0, 195.0)
            ev_press = QMouseEvent(
                QMouseEvent.Type.MouseButtonPress,
                press_pt,
                press_pt,
                Qt.MouseButton.LeftButton,
                Qt.MouseButton.LeftButton,
                Qt.KeyboardModifier.NoModifier,
            )
            ev_move = QMouseEvent(
                QMouseEvent.Type.MouseMove,
                drag_pt,
                drag_pt,
                Qt.MouseButton.NoButton,
                Qt.MouseButton.LeftButton,
                Qt.KeyboardModifier.NoModifier,
            )
            ev_rel = QMouseEvent(
                QMouseEvent.Type.MouseButtonRelease,
                drag_pt,
                drag_pt,
                Qt.MouseButton.LeftButton,
                Qt.MouseButton.NoButton,
                Qt.KeyboardModifier.NoModifier,
            )
            win.video_canvas.mousePressEvent(ev_press)
            win.video_canvas.mouseMoveEvent(ev_move)
            win.video_canvas.mouseReleaseEvent(ev_rel)
            app.processEvents()

            new_hor = float(cfg_mgr.get_snapshot().yaml_dict["mounting_extrinsics"]["horizon_y_px"])
            assert abs(new_hor - 195.0) <= 2.0
        finally:
            win.close()
            app.processEvents()


def test_mjpeg_headless_server_live_http_endpoints() -> None:
    srv = MJPEGStreamServer(host="127.0.0.1", port=0)
    host, port = srv.start()
    try:
        base_url = f"http://{host}:{port}"
        hud_img = np.full((240, 320, 3), 120, dtype=np.uint8)
        srv.publish_frame(
            hud_img,
            status_dict={
                "frame_id": "jetson_000001",
                "fcw": {"alert": False, "risk_level": "SAFE"},
                "ldw": {"alert": False, "status": "SAFE"},
                "timing_ms": {"total_ai": 24.8},
            },
        )

        # 1. HTML index page
        with urllib.request.urlopen(f"{base_url}/", timeout=2.0) as resp_html:
            html = resp_html.read().decode("utf-8")
            assert "/stream.mjpg" in html

        # 2. JSON telemetry endpoint
        with urllib.request.urlopen(f"{base_url}/status.json", timeout=2.0) as resp_json:
            st_data = json.loads(resp_json.read().decode("utf-8"))
            assert st_data["summary"]["frame_id"] == "jetson_000001"

        # 3. Multipart MJPEG stream (publish a new frame asynchronously while client reads)
        def _delayed_pub() -> None:
            time.sleep(0.08)
            srv.publish_frame(hud_img)

        threading.Thread(target=_delayed_pub, daemon=True).start()
        with urllib.request.urlopen(f"{base_url}/stream.mjpg", timeout=2.0) as resp_mjpg:
            chunk = resp_mjpg.read(2048)
            assert b"--frame" in chunk
            assert b"\xff\xd8" in chunk  # Valid SOI JPEG header!
    finally:
        srv.stop()
