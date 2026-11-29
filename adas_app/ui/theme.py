"""
`adas_app/ui/theme.py` — Refined Dark Automotive QSS Theme & Interactive Control States
=======================================================================================
Implements anti-glare Dark Automotive styling with:
  - Distinct `:hover`, `:pressed`, `:checked`, and `:disabled` visual feedback for
    `StartBtn`, `PauseBtn`, `StopBtn`, `RecBtn`, and all interactive buttons.
  - Clean bottom-accent `QTabBar::tab` styling (eliminates top-border text overlap).
  - Custom dark-mode `QCheckBox::indicator` & `QRadioButton::indicator` (replaces harsh
    white OS-default boxes).
  - Seamless dark `QScrollArea` & `QScrollBar` styling for multi-DPI sidebar layouts.
"""

from __future__ import annotations

BG_PRIMARY = "#0B1018"
BG_CARD = "#141D2B"
BG_ELEVATED = "#1E293B"
BORDER_COLOR = "#28374D"
TEXT_PRIMARY = "#F1F5F9"
TEXT_MUTED = "#94A3B8"
ACCENT_BLUE = "#38BDF8"
SAFE_GREEN = "#10B981"
BRIGHT_GREEN = "#4ADE80"
CAUTION_AMBER = "#F59E0B"
CRITICAL_RED = "#EF4444"

DARK_AUTOMOTIVE_QSS = f"""
QMainWindow, QDialog, QWidget {{
    background-color: {BG_PRIMARY};
    color: {TEXT_PRIMARY};
    font-family: "Segoe UI", "Ubuntu", "Noto Sans", sans-serif;
    font-size: 13px;
}}

QFrame#TopToolbar, QFrame#BottomStatusBar, QFrame#CockpitBottomBar {{
    background-color: {BG_CARD};
    border: 1px solid {BORDER_COLOR};
    border-radius: 7px;
}}

QFrame#CockpitBottomBar QPushButton {{
    padding: 5px 10px;
}}

QScrollArea#SidebarScroll {{
    background-color: {BG_CARD};
    border: none;
}}

QScrollArea#SidebarScroll > QWidget > QWidget {{
    background-color: {BG_CARD};
}}

QScrollBar:vertical {{
    background: {BG_PRIMARY};
    width: 8px;
    margin: 2px;
    border-radius: 4px;
}}

QScrollBar::handle:vertical {{
    background: #334155;
    min-height: 24px;
    border-radius: 4px;
}}

QScrollBar::handle:vertical:hover {{
    background: #475569;
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}

QGroupBox {{
    background-color: #101824;
    border: 1px solid {BORDER_COLOR};
    border-radius: 6px;
    margin-top: 11px;
    padding: 13px 8px 8px 8px;
    font-weight: 600;
    color: {TEXT_PRIMARY};
}}

QGroupBox::title {{
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 10px;
    padding: 0 6px;
    color: {ACCENT_BLUE};
    font-size: 12px;
    letter-spacing: 0.3px;
}}

QTabWidget::pane {{
    background-color: {BG_CARD};
    border: 1px solid {BORDER_COLOR};
    border-radius: 6px;
    top: -1px;
}}

QTabBar::tab {{
    background-color: #0E1520;
    color: {TEXT_MUTED};
    border: 1px solid #202D40;
    border-bottom: 2px solid transparent;
    padding: 6px 10px;
    margin-right: 2px;
    min-height: 20px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    font-weight: 600;
}}

QTabBar::tab:hover {{
    background-color: #182436;
    color: #E2E8F0;
}}

QTabBar::tab:selected {{
    background-color: {BG_CARD};
    color: {ACCENT_BLUE};
    border-color: {BORDER_COLOR};
    border-bottom: 2px solid {ACCENT_BLUE};
}}

QPushButton {{
    background-color: {BG_ELEVATED};
    color: {TEXT_PRIMARY};
    border: 1px solid #33455E;
    border-radius: 6px;
    padding: 6px 12px;
    font-weight: 600;
}}

QPushButton:hover {{
    background-color: #293A52;
    border-color: {ACCENT_BLUE};
    color: #FFFFFF;
}}

QPushButton:pressed {{
    background-color: #1D4ED8;
    border-color: #93C5FD;
    padding-top: 7px;
    padding-bottom: 5px;
}}

QPushButton:checked {{
    background-color: #1D4ED8;
    border-color: #60A5FA;
    color: #FFFFFF;
}}

QPushButton:checked:hover {{
    background-color: #2563EB;
    border-color: #93C5FD;
}}

QPushButton:disabled {{
    background-color: #131A24;
    border-color: #1F2A3A;
    color: #475569;
}}

/* Transport: START Button */
QPushButton#StartBtn {{
    background-color: #059669;
    border: 1px solid #34D399;
    color: #FFFFFF;
    font-weight: 700;
    padding: 6px 14px;
}}

QPushButton#StartBtn:hover {{
    background-color: #10B981;
    border: 1px solid #6EE7B7;
    color: #FFFFFF;
}}

QPushButton#StartBtn:pressed {{
    background-color: #047857;
    border: 1px solid #A7F3D0;
    padding-top: 7px;
    padding-bottom: 5px;
}}

QPushButton#StartBtn:disabled {{
    background-color: #11221D;
    border: 1px solid #1E3F35;
    color: {BRIGHT_GREEN};
}}

/* Transport: PAUSE / RESUME Button */
QPushButton#PauseBtn {{
    background-color: #1E293B;
    border: 1px solid #3B82F6;
    color: #F1F5F9;
    font-weight: 700;
    padding: 6px 13px;
}}

QPushButton#PauseBtn:hover {{
    background-color: #273752;
    border: 1px solid #60A5FA;
}}

QPushButton#PauseBtn:pressed {{
    background-color: #1E40AF;
    padding-top: 7px;
    padding-bottom: 5px;
}}

QPushButton#PauseBtn:checked {{
    background-color: #D97706;
    border: 1px solid #FBBF24;
    color: #FFFFFF;
}}

QPushButton#PauseBtn:checked:hover {{
    background-color: #F59E0B;
    border: 1px solid #FDE68A;
}}

QPushButton#PauseBtn:disabled {{
    background-color: #131A24;
    border: 1px solid #1F2A3A;
    color: #475569;
}}

/* Transport: STOP Button */
QPushButton#StopBtn {{
    background-color: #DC2626;
    border: 1px solid #F87171;
    color: #FFFFFF;
    font-weight: 700;
    padding: 6px 14px;
}}

QPushButton#StopBtn:hover {{
    background-color: #EF4444;
    border: 1px solid #FCA5A5;
    color: #FFFFFF;
}}

QPushButton#StopBtn:pressed {{
    background-color: #991B1B;
    border: 1px solid #FECACA;
    padding-top: 7px;
    padding-bottom: 5px;
}}

QPushButton#StopBtn:disabled {{
    background-color: #191D26;
    border: 1px solid #262E3D;
    color: #526075;
}}

/* Blackbox REC Button */
QPushButton#RecBtn:hover {{
    border-color: #F87171;
    background-color: #2A1D28;
}}

QPushButton#RecBtn:checked {{
    background-color: {CRITICAL_RED};
    border-color: #FCA5A5;
    color: #FFFFFF;
}}

QPushButton#RecBtn:checked:hover {{
    background-color: #DC2626;
    border-color: #FECACA;
}}

QComboBox, QSpinBox, QDoubleSpinBox, QLineEdit {{
    background-color: #0D141F;
    color: {TEXT_PRIMARY};
    border: 1px solid {BORDER_COLOR};
    border-radius: 5px;
    padding: 4px 8px;
    min-height: 20px;
}}

QComboBox:hover, QSpinBox:hover, QDoubleSpinBox:hover, QLineEdit:hover {{
    border-color: #4B6382;
}}

QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus, QLineEdit:focus {{
    border-color: {ACCENT_BLUE};
}}

QComboBox QAbstractItemView {{
    background-color: #131C2A;
    color: {TEXT_PRIMARY};
    border: 1px solid #38BDF8;
    selection-background-color: #1D4ED8;
    selection-color: #FFFFFF;
}}

QSlider::groove:horizontal {{
    border: 1px solid {BORDER_COLOR};
    height: 6px;
    background: #0D141F;
    border-radius: 3px;
}}

QSlider::sub-page:horizontal {{
    background: #0284C7;
    border-radius: 3px;
}}

QSlider::handle:horizontal {{
    background: {ACCENT_BLUE};
    border: 1px solid #BAE6FD;
    width: 14px;
    margin: -5px 0;
    border-radius: 7px;
}}

QSlider::handle:horizontal:hover {{
    background: #7DD3FC;
    border-color: #FFFFFF;
}}

QProgressBar {{
    border: 1px solid {BORDER_COLOR};
    border-radius: 5px;
    background-color: #0D141F;
    text-align: center;
    color: {TEXT_PRIMARY};
    font-weight: 700;
    min-height: 20px;
}}

QProgressBar::chunk {{
    background-color: {SAFE_GREEN};
    border-radius: 4px;
}}

QCheckBox, QRadioButton {{
    spacing: 7px;
    color: {TEXT_PRIMARY};
    padding: 1px 6px 1px 0px;
}}

QCheckBox:hover, QRadioButton:hover {{
    color: #FFFFFF;
}}

QCheckBox::indicator {{
    width: 15px;
    height: 15px;
    border-radius: 4px;
    border: 1px solid #4B5E78;
    background-color: #0D141F;
}}

QCheckBox::indicator:hover {{
    border-color: {ACCENT_BLUE};
    background-color: #152336;
}}

QCheckBox::indicator:checked {{
    background-color: #0284C7;
    border: 1px solid #7DD3FC;
}}

QRadioButton::indicator {{
    width: 15px;
    height: 15px;
    border-radius: 8px;
    border: 1px solid #4B5E78;
    background-color: #0D141F;
}}

QRadioButton::indicator:hover {{
    border-color: {ACCENT_BLUE};
}}

QRadioButton::indicator:checked {{
    background-color: {ACCENT_BLUE};
    border: 3px solid #0F172A;
}}

QToolTip {{
    background-color: #0F172A;
    color: #F8FAFC;
    border: 1px solid {ACCENT_BLUE};
    padding: 5px 8px;
    border-radius: 4px;
}}
"""

__all__ = [
    "ACCENT_BLUE",
    "BG_CARD",
    "BG_ELEVATED",
    "BG_PRIMARY",
    "BORDER_COLOR",
    "BRIGHT_GREEN",
    "CAUTION_AMBER",
    "CRITICAL_RED",
    "DARK_AUTOMOTIVE_QSS",
    "SAFE_GREEN",
    "TEXT_MUTED",
    "TEXT_PRIMARY",
]
