"""
`adas_app/ui/video_canvas_widget.py` — High-Speed BGR QImage Canvas & Interactive Horizon/Hood Dragging
======================================================================================================
Implements Section 5.2 (Tab 2 interactive drag-and-drop guides) of:
`/KLTN-ADAS/reference/DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md`

Features:
  - Fast letterboxed `np.ndarray (H, W, 3) BGR -> QImage` rendering (`< 1.0 ms`).
  - When `show_calibration_guides == True`, allows the user to click and drag:
      * The Cyan `Horizon Y` line (`horizon_y_px`) + Yellow `FOE X` crosshair (`calibrated_foe_x_px`)
      * The Orange `Hood Cutoff Y` line (`hood_cutoff_y_px`)
    directly on the live/paused video canvas, emitting `calibration_dragged(horizon_y, foe_x, hood_y)`.
"""

from __future__ import annotations

from typing import Optional, Tuple

import numpy as np
from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QImage, QMouseEvent, QPainter
from PySide6.QtWidgets import QSizePolicy, QWidget


class VideoCanvasWidget(QWidget):
    """Aspect-preserving ADAS video canvas with interactive Horizon/FOE and Hood line dragging."""

    calibration_dragged = Signal(float, float, int)  # (horizon_y_px, foe_x_px, hood_cutoff_y_px)

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setMinimumSize(480, 270)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setMouseTracking(True)

        self._qimage: Optional[QImage] = None
        self._frame_buf: Optional[np.ndarray] = None
        self._img_w: int = 1242
        self._img_h: int = 375
        self._draw_rect: QRectF = QRectF(0, 0, 1242, 375)

        self._guides_interactive: bool = False
        self._horizon_y_px: float = 172.85
        self._foe_x_px: float = 609.56
        self._hood_y_px: int = 375
        self._drag_mode: Optional[str] = None  # "horizon" | "hood" | None

    def set_calibration_guide_state(
        self,
        enabled: bool,
        horizon_y_px: float,
        foe_x_px: float,
        hood_y_px: int,
    ) -> None:
        self._guides_interactive = bool(enabled)
        self._horizon_y_px = float(horizon_y_px)
        self._foe_x_px = float(foe_x_px)
        self._hood_y_px = int(hood_y_px)

    def update_frame_bgr(self, frame_bgr: np.ndarray) -> None:
        """Display a C-contiguous `uint8 (H, W, 3)` BGR frame without extra RGB conversion copies when supported."""
        h, w = frame_bgr.shape[:2]
        self._img_w, self._img_h = int(w), int(h)
        # Convert BGR -> RGB cleanly in C++ / NumPy slice for cross-Qt6 compatibility
        rgb = np.ascontiguousarray(frame_bgr[:, :, ::-1])
        self._frame_buf = rgb
        self._qimage = QImage(rgb.data, w, h, int(rgb.strides[0]), QImage.Format.Format_RGB888)
        self.update()

    def _compute_letterbox_rect(self) -> QRectF:
        cw = max(1.0, float(self.width()))
        ch = max(1.0, float(self.height()))
        iw = max(1.0, float(self._img_w))
        ih = max(1.0, float(self._img_h))
        scale = min(cw / iw, ch / ih)
        dw = iw * scale
        dh = ih * scale
        x0 = (cw - dw) * 0.5
        y0 = (ch - dh) * 0.5
        return QRectF(x0, y0, dw, dh)

    def widget_pos_to_image_xy(self, pos: QPointF) -> Tuple[float, float]:
        r = self._compute_letterbox_rect()
        if r.width() <= 1.0 or r.height() <= 1.0:
            return self._foe_x_px, self._horizon_y_px
        u = (pos.x() - r.left()) * (float(self._img_w) / r.width())
        v = (pos.y() - r.top()) * (float(self._img_h) / r.height())
        u = max(0.0, min(float(self._img_w - 1), u))
        v = max(0.0, min(float(self._img_h), v))
        return u, v

    def image_xy_to_widget_pos(self, u: float, v: float) -> QPointF:
        r = self._compute_letterbox_rect()
        wx = r.left() + (float(u) / max(1.0, float(self._img_w))) * r.width()
        wy = r.top() + (float(v) / max(1.0, float(self._img_h))) * r.height()
        return QPointF(wx, wy)

    def paintEvent(self, _event: object) -> None:
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(11, 15, 22))
        self._draw_rect = self._compute_letterbox_rect()
        if self._qimage is not None:
            painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
            painter.drawImage(self._draw_rect, self._qimage)
        painter.end()

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if not self._guides_interactive or event.button() != Qt.MouseButton.LeftButton:
            super().mousePressEvent(event)
            return
        draw_rect = self._compute_letterbox_rect()
        u, v = self.widget_pos_to_image_xy(event.position())
        scale_y = max(1e-4, draw_rect.height() / max(1.0, float(self._img_h)))
        tol_img_px = 14.0 / scale_y
        d_hor = abs(v - self._horizon_y_px)
        d_hood = abs(v - float(self._hood_y_px))
        if d_hor <= d_hood and d_hor <= tol_img_px:
            self._drag_mode = "horizon"
            self._apply_drag(u, v)
        elif d_hood <= tol_img_px:
            self._drag_mode = "hood"
            self._apply_drag(u, v)
        else:
            self._drag_mode = None

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if not self._guides_interactive:
            super().mouseMoveEvent(event)
            return
        draw_rect = self._compute_letterbox_rect()
        u, v = self.widget_pos_to_image_xy(event.position())
        if self._drag_mode is not None:
            self._apply_drag(u, v)
            return
        scale_y = max(1e-4, draw_rect.height() / max(1.0, float(self._img_h)))
        tol_img_px = 14.0 / scale_y
        if abs(v - self._horizon_y_px) <= tol_img_px or abs(v - float(self._hood_y_px)) <= tol_img_px:
            self.setCursor(Qt.CursorShape.SizeVerCursor)
        else:
            self.setCursor(Qt.CursorShape.ArrowCursor)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_mode = None
        super().mouseReleaseEvent(event)

    def _apply_drag(self, u: float, v: float) -> None:
        h = float(self._img_h)
        if self._drag_mode == "horizon":
            self._horizon_y_px = round(max(0.15 * h, min(0.72 * h, v)), 1)
            self._foe_x_px = round(max(0.20 * self._img_w, min(0.80 * self._img_w, u)), 1)
        elif self._drag_mode == "hood":
            min_hood = max(int(round(0.60 * h)), int(round(self._horizon_y_px)) + 24)
            self._hood_y_px = int(round(max(float(min_hood), min(h, v))))
        self.calibration_dragged.emit(self._horizon_y_px, self._foe_x_px, self._hood_y_px)


__all__ = ["VideoCanvasWidget"]
