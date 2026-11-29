"""
Unit and concurrency stress tests for `adas_app/core/latest_frame_slot.py` (Stage M1).
"""

from __future__ import annotations

import threading
import time
from typing import List

import numpy as np

from adas_app.core import LatestFrameSlot, LatestSlot, RawFramePacket


def test_drop_oldest_single_thread_semantics() -> None:
    slot: LatestSlot[int] = LatestSlot(name="unit_int_slot")
    assert slot.try_get_unread() is None

    assert slot.put(10) is False  # Slot was empty -> no drop
    assert slot.put(20) is True   # 10 was unread -> dropped!
    assert slot.put(30) is True   # 20 was unread -> dropped!

    st = slot.stats()
    assert st["total_pushed"] == 3
    assert st["dropped_count"] == 2
    assert st["has_unread"] is True

    val = slot.get_latest(timeout_s=0.05)
    assert val == 30
    assert slot.try_get_unread() is None
    # peek_last still retains frame 30 for PAUSED HUD re-rendering
    assert slot.peek_last() == 30

    st2 = slot.stats()
    assert st2["total_consumed"] == 1
    assert st2["has_unread"] is False


def test_eof_and_close_unblock_waiting_consumer() -> None:
    slot: LatestSlot[str] = LatestSlot(name="eof_slot")
    out: List[object] = []

    def _consumer() -> None:
        out.append(slot.get_latest(timeout_s=2.0))

    t = threading.Thread(target=_consumer, daemon=True)
    t.start()
    time.sleep(0.03)
    slot.mark_eof()
    t.join(timeout=1.0)
    assert not t.is_alive()
    assert out == [None]
    assert slot.is_eof is True


def test_multithreaded_zero_queue_lag_under_load() -> None:
    """Fast producer (80 frames) vs slow consumer: consumer must strictly see monotonic newest frames
    and end on the very last frame without backlog accumulation."""
    slot = LatestFrameSlot()
    consumed_ids: List[int] = []
    dummy_img = np.zeros((120, 160, 3), dtype=np.uint8)

    def _producer() -> None:
        for fid in range(1, 81):
            pkt = RawFramePacket(frame_id=fid, sequence_name="cam0", timestamp_s=fid * 0.01, frame_bgr=dummy_img)
            slot.put(pkt)
            if fid % 4 == 0:
                time.sleep(0.005)
        slot.mark_eof()

    def _slow_consumer() -> None:
        while True:
            pkt = slot.get_latest(timeout_s=0.5)
            if pkt is None:
                if slot.is_eof or slot.is_closed:
                    break
                continue
            consumed_ids.append(pkt.frame_id)
            time.sleep(0.045)  # Slower than Windows 15.6ms scheduler tick vs burst producer

    tp = threading.Thread(target=_producer, daemon=True)
    tc = threading.Thread(target=_slow_consumer, daemon=True)
    tc.start()
    tp.start()
    tp.join(timeout=3.0)
    tc.join(timeout=3.0)

    assert not tp.is_alive() and not tc.is_alive()
    assert len(consumed_ids) >= 5
    # Strictly increasing frame IDs (never goes backward, skips stale frames cleanly)
    assert consumed_ids == sorted(set(consumed_ids))
    st = slot.stats()
    assert st["total_pushed"] == 80
    assert st["total_consumed"] + st["dropped_count"] == 80
    assert st["dropped_count"] > 40  # Proves Drop-Oldest actively shed load instead of queueing lag
