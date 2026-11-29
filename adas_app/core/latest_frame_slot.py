"""
`adas_app/core/latest_frame_slot.py` — Atomic 1-Element Drop-Oldest Slot (`Zero-Queue-Lag`)
===========================================================================================
Implements Invariant 2 & Section 3.1 of:
`/KLTN-ADAS/reference/DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md`

Guarantees zero stale-frame queue lag between:
- Thread 1 (`CameraGrabberThread`) -> `LatestFrameSlot` -> Thread 2 (`PerceptionWorkerThread`)
- Thread 2 (`PerceptionWorkerThread`) -> `LatestResultSlot` -> Thread 3 (`PySide6 GUI Thread`)
"""

from __future__ import annotations

import threading
import time
from typing import Any, Dict, Generic, Optional, Tuple, TypeVar

from adas_app.core.contracts import FramePerceptionResult, RawFramePacket

T = TypeVar("T")


class LatestSlot(Generic[T]):
    """Thread-safe bounded 1-element slot with strict `Drop-Oldest` overwrite semantics."""

    def __init__(self, name: str = "latest_slot") -> None:
        self.name = str(name)
        self._cond = threading.Condition(threading.Lock())
        self._latest_item: Optional[T] = None
        self._has_unread: bool = False
        self._seq: int = 0
        self._total_pushed: int = 0
        self._total_consumed: int = 0
        self._dropped_count: int = 0
        self._eof: bool = False
        self._closed: bool = False

    def put(self, item: T) -> bool:
        """Atomically publish `item` into the slot, overwriting any unread older item.

        Returns True if an unread older item was dropped (`Drop-Oldest`), False otherwise.
        """
        with self._cond:
            if self._closed:
                return False
            dropped = self._has_unread
            if dropped:
                self._dropped_count += 1
            self._latest_item = item
            self._has_unread = True
            self._seq += 1
            self._total_pushed += 1
            self._cond.notify_all()
            return dropped

    def get_latest(self, timeout_s: Optional[float] = None) -> Optional[T]:
        """Wait for and consume the freshest unread item; returns None on timeout, EOF, or close."""
        deadline = (time.monotonic() + float(timeout_s)) if timeout_s is not None else None
        with self._cond:
            while not self._has_unread and not self._closed and not self._eof:
                if deadline is not None:
                    rem = deadline - time.monotonic()
                    if rem <= 0.0:
                        return None
                    self._cond.wait(timeout=rem)
                else:
                    self._cond.wait()

            if self._has_unread:
                item = self._latest_item
                self._has_unread = False
                self._total_consumed += 1
                return item
            return None

    def get_latest_with_seq(self, timeout_s: Optional[float] = None) -> Tuple[Optional[T], int]:
        """Wait for and consume the freshest unread item together with its monotonic sequence number."""
        deadline = (time.monotonic() + float(timeout_s)) if timeout_s is not None else None
        with self._cond:
            while not self._has_unread and not self._closed and not self._eof:
                if deadline is not None:
                    rem = deadline - time.monotonic()
                    if rem <= 0.0:
                        return None, self._seq
                    self._cond.wait(timeout=rem)
                else:
                    self._cond.wait()

            if self._has_unread:
                item = self._latest_item
                self._has_unread = False
                self._total_consumed += 1
                return item, self._seq
            return None, self._seq

    def peek_last(self) -> Optional[T]:
        """Non-blocking read of the most recently published item (even if already consumed).
        Used in PAUSED mode so toggling HUD layer switches immediately re-renders the paused frame."""
        with self._cond:
            return self._latest_item

    def try_get_unread(self) -> Optional[T]:
        """Non-blocking poll: consume and return the unread item if present, else None."""
        with self._cond:
            if not self._has_unread or self._closed:
                return None
            item = self._latest_item
            self._has_unread = False
            self._total_consumed += 1
            return item

    def mark_eof(self) -> None:
        """Signal end-of-stream so blocked consumers wake cleanly once any pending item is drained."""
        with self._cond:
            self._eof = True
            self._cond.notify_all()

    def reset(self) -> None:
        """Clear pending item, EOF flag, and counters when starting a new capture session."""
        with self._cond:
            self._latest_item = None
            self._has_unread = False
            self._seq = 0
            self._total_pushed = 0
            self._total_consumed = 0
            self._dropped_count = 0
            self._eof = False
            self._closed = False

    def close(self) -> None:
        """Permanently close the slot and unblock all waiting threads during shutdown."""
        with self._cond:
            self._closed = True
            self._has_unread = False
            self._cond.notify_all()

    @property
    def is_eof(self) -> bool:
        with self._cond:
            return self._eof and (not self._has_unread)

    @property
    def is_closed(self) -> bool:
        with self._cond:
            return self._closed

    def stats(self) -> Dict[str, Any]:
        """Return diagnostic telemetry counters for UI / blackbox logging."""
        with self._cond:
            return {
                "name": self.name,
                "seq": self._seq,
                "total_pushed": self._total_pushed,
                "total_consumed": self._total_consumed,
                "dropped_count": self._dropped_count,
                "has_unread": self._has_unread,
                "eof": self._eof,
                "closed": self._closed,
            }


class LatestFrameSlot(LatestSlot[RawFramePacket]):
    """Typed atomic 1-frame slot between CameraGrabberThread and PerceptionWorkerThread."""

    def __init__(self) -> None:
        super().__init__(name="latest_raw_frame_slot")


class LatestResultSlot(LatestSlot[FramePerceptionResult]):
    """Typed atomic 1-result slot between PerceptionWorkerThread and PySide6 GUI Thread."""

    def __init__(self) -> None:
        super().__init__(name="latest_perception_result_slot")
