"""
`adas_app/ui/theme.py` — Dark Automotive QSS Theme & Color Constants
====================================================================
Implements Section 5 of `/KLTN-ADAS/reference/DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md`:
  - Primary background : `#0F141C`
  - Card / Panel fill  : `#18202C`
  - Border             : `#2A3648`
  - Primary text       : `#F1F5F9`
  - Safe green         : `#10B981`
  - Caution amber      : `#F59E0B`
  - Critical red       : `#EF4444`
"""

from __future__ import annotations

BG_PRIMARY = "#0F141C"
BG_CARD = "#18202C"
BG_ELEVATED = "#1E293B"
BORDER_COLOR = "#2A3648"
TEXT_PRIMARY = "#F1F5F9"
TEXT_MUTED = "#94A3B8"
ACCENT_BLUE = "#3B82F6"
SAFE_GREEN = "#10B981"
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
    border-radius: 6px;
}}

QGroupBox {{
    background-color: {BG_CARD};
    border: 1px solid {BORDER_COLOR};
    border-radius: 6px;
    margin-top: 10px;
    padding-top: 12px;
    font-weight: 600;
    color: {TEXT_PRIMARY};
}}

QGroupBox::title {{
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 5px;
    color: #38BDF8;
}}

QTabWidget::pane {{
    background-color: {BG_CARD};
    border: 1px solid {BORDER_COLOR};
    border-radius: 6px;
}}

QTabBar::tab {{
    background-color: {BG_PRIMARY};
    color: {TEXT_MUTED};
    border: 1px solid {BORDER_COLOR};
    padding: 7px 11px;
    margin-right: 2px;
    border-top-left-radius: 5px;
    border-top-right-radius: 5px;
    font-weight: 600;
}}

QTabBar::tab:selected {{
    background-color: {BG_CARD};
    color: #38BDF8;
    border-bottom-color: {BG_CARD};
}}

QPushButton {{
    background-color: {BG_ELEVATED};
    color: {TEXT_PRIMARY};
    border: 1px solid {BORDER_COLOR};
    border-radius: 5px;
    padding: 6px 12px;
    font-weight: 600;
}}

QPushButton:hover {{
    border-color: #38BDF8;
    background-color: #263449;
}}

QPushButton:pressed {{
    background-color: #1D4ED8;
}}

QPushButton:checked {{
    background-color: #1D4ED8;
    border-color: #60A5FA;
    color: #FFFFFF;
}}

QPushButton#StartBtn {{
    background-color: #059669;
    border-color: {SAFE_GREEN};
    color: #FFFFFF;
}}

QPushButton#StopBtn {{
    background-color: #B91C1C;
    border-color: {CRITICAL_RED};
    color: #FFFFFF;
}}

QPushButton#RecBtn:checked {{
    background-color: {CRITICAL_RED};
    border-color: #FCA5A5;
    color: #FFFFFF;
}}

QComboBox, QSpinBox, QDoubleSpinBox, QLineEdit {{
    background-color: {BG_PRIMARY};
    color: {TEXT_PRIMARY};
    border: 1px solid {BORDER_COLOR};
    border-radius: 4px;
    padding: 4px 8px;
}}

QSlider::groove:horizontal {{
    border: 1px solid {BORDER_COLOR};
    height: 6px;
    background: {BG_PRIMARY};
    border-radius: 3px;
}}

QSlider::sub-page:horizontal {{
    background: {ACCENT_BLUE};
    border-radius: 3px;
}}

QSlider::handle:horizontal {{
    background: #60A5FA;
    border: 1px solid #93C5FD;
    width: 14px;
    margin: -5px 0;
    border-radius: 7px;
}}

QProgressBar {{
    border: 1px solid {BORDER_COLOR};
    border-radius: 4px;
    background-color: {BG_PRIMARY};
    text-align: center;
    color: {TEXT_PRIMARY};
    font-weight: 600;
}}

QProgressBar::chunk {{
    background-color: {SAFE_GREEN};
    border-radius: 3px;
}}

QCheckBox, QRadioButton {{
    spacing: 7px;
    color: {TEXT_PRIMARY};
}}
"""

__all__ = [
    "ACCENT_BLUE",
    "BG_CARD",
    "BG_ELEVATED",
    "BG_PRIMARY",
    "BORDER_COLOR",
    "CAUTION_AMBER",
    "CRITICAL_RED",
    "DARK_AUTOMOTIVE_QSS",
    "SAFE_GREEN",
    "TEXT_MUTED",
    "TEXT_PRIMARY",
]
