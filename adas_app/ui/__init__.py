"""
`adas_app.ui` — PySide6 (Qt6) Dark Automotive UI, i18n Manager, 8-Row Target Stack & Interactive Canvas.
"""

from __future__ import annotations

from adas_app.ui.i18n import DEFAULT_LANGUAGE, I18nManager, get_i18n
from adas_app.ui.target_stack_tracker import (
    ISO_CARD_PALETTE,
    TargetStackCard,
    TargetStackTracker,
    classify_object_iso_style,
)
from adas_app.ui.theme import DARK_AUTOMOTIVE_QSS

__all__ = [
    "DARK_AUTOMOTIVE_QSS",
    "DEFAULT_LANGUAGE",
    "I18nManager",
    "ISO_CARD_PALETTE",
    "TargetStackCard",
    "TargetStackTracker",
    "classify_object_iso_style",
    "get_i18n",
]
