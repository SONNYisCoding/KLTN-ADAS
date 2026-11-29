"""
`adas_app/ui/i18n.py` — Extensible JSON-Backed Internationalization (i18n) Manager
==================================================================================
Provides hot-swappable UI localization with:
  - Default language: English (`"en"`), secondary: Vietnamese (`"vi"`).
  - Plug-and-play extensibility: dropping any `<lang_code>.json` file into
    `adas_app/ui/locales/` automatically registers that language in the UI selector
    without changing application code.
  - Safe fallback chain: active locale -> `"en"` -> raw key.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

LOCALES_DIR: Path = Path(__file__).resolve().parent / "locales"
DEFAULT_LANGUAGE: str = "en"


@dataclass(frozen=True)
class LocaleInfo:
    code: str
    name: str
    display: str
    order: int


def _lookup_nested(mapping: Dict[str, Any], dot_key: str) -> Optional[str]:
    cur: Any = mapping
    for part in dot_key.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return str(cur) if isinstance(cur, (str, int, float)) else None


class I18nManager:
    """Central localization registry supporting runtime hot-switching across Qt panels."""

    def __init__(self, locales_dir: Optional[Path] = None, initial_lang: str = DEFAULT_LANGUAGE) -> None:
        self.locales_dir = Path(locales_dir) if locales_dir is not None else LOCALES_DIR
        self._catalogs: Dict[str, Dict[str, Any]] = {}
        self._meta_list: List[LocaleInfo] = []
        self._listeners: List[Callable[[str], None]] = []
        self.reload_catalogs()
        self._active_lang: str = DEFAULT_LANGUAGE
        self.set_language(initial_lang, notify=False)

    def reload_catalogs(self) -> None:
        self._catalogs.clear()
        metas: List[LocaleInfo] = []
        if self.locales_dir.is_dir():
            for fp in sorted(self.locales_dir.glob("*.json")):
                try:
                    data = json.loads(fp.read_text(encoding="utf-8"))
                    if not isinstance(data, dict):
                        continue
                    meta = data.get("_meta", {}) if isinstance(data.get("_meta"), dict) else {}
                    code = str(meta.get("code") or fp.stem).strip().lower()
                    name = str(meta.get("name") or code.upper())
                    disp = str(meta.get("display") or f"{code.upper()} — {name}")
                    order = int(meta.get("order", 99))
                    self._catalogs[code] = data
                    metas.append(LocaleInfo(code=code, name=name, display=disp, order=order))
                except Exception:
                    continue
        metas.sort(key=lambda m: (m.order, m.code))
        self._meta_list = metas

    @property
    def language(self) -> str:
        return self._active_lang

    def available_locales(self) -> List[LocaleInfo]:
        return list(self._meta_list)

    def available_codes(self) -> List[str]:
        return [m.code for m in self._meta_list]

    def set_language(self, lang_code: str, notify: bool = True) -> str:
        norm = str(lang_code or DEFAULT_LANGUAGE).strip().lower()
        if norm not in self._catalogs:
            norm = DEFAULT_LANGUAGE if DEFAULT_LANGUAGE in self._catalogs else (next(iter(self._catalogs), "en"))
        changed = norm != self._active_lang
        self._active_lang = norm
        if changed and notify:
            for cb in list(self._listeners):
                cb(self._active_lang)
        return self._active_lang

    def add_listener(self, callback: Callable[[str], None]) -> None:
        if callback not in self._listeners:
            self._listeners.append(callback)

    def tr(self, dot_key: str, **kwargs: Any) -> str:
        """Translate `dot_key` (e.g. `'window.btn_start'`) with safe fallback to `'en'`."""
        raw = _lookup_nested(self._catalogs.get(self._active_lang, {}), dot_key)
        if raw is None and self._active_lang != DEFAULT_LANGUAGE:
            raw = _lookup_nested(self._catalogs.get(DEFAULT_LANGUAGE, {}), dot_key)
        if raw is None:
            raw = dot_key
        if kwargs:
            try:
                return raw.format(**kwargs)
            except Exception:
                return raw
        return raw


_GLOBAL_I18N: Optional[I18nManager] = None


def get_i18n() -> I18nManager:
    global _GLOBAL_I18N
    if _GLOBAL_I18N is None:
        _GLOBAL_I18N = I18nManager(initial_lang=DEFAULT_LANGUAGE)
    return _GLOBAL_I18N


__all__ = [
    "DEFAULT_LANGUAGE",
    "I18nManager",
    "LOCALES_DIR",
    "LocaleInfo",
    "get_i18n",
]
