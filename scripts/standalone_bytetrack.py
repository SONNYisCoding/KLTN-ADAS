#!/usr/bin/env python3
"""
Thin compatibility re-export shim for `/KLTN-ADAS/scripts/standalone_bytetrack.py`.

Authoritative source of truth lives in `/KLTN-ADAS/adas_app/inference/standalone_bytetrack.py`
(Invariant 1: Single Shared Core — Zero Code Duplication).
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

_REPO_ROOT = str(Path(__file__).resolve().parent.parent)
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from adas_app.inference import standalone_bytetrack as _impl  # noqa: E402
from adas_app.inference.standalone_bytetrack import *  # noqa: E402, F401, F403


def __getattr__(name: str) -> Any:
    return getattr(_impl, name)
