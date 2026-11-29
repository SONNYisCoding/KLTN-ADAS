"""
`adas_app/ui/target_stack_tracker.py` — Dynamic 8-Row ISO Full-Card Target Stack Tracker
========================================================================================
Implements Section 5.3 & Section 5.4.1–5.4.3 of:
`/KLTN-ADAS/reference/DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md`

Guarantees (`< 0.15 ms` per frame):
  1. Hard ceiling `<= target_stack_max_rows` (default `8` rows including Row 1 `[FCW | LDW]`,
     so at most `max_rows - 1 = 7` target cards in Rows `2..8`).
  2. Synchronized `show_in_lane_objects_dist` (`[EGO]`) and `show_out_of_lane_objects_dist` (`[OUT]`):
     when both are `False`, collapses Rows `2..8` cleanly to `0` cards.
  3. Full-card ISO 15623 & side-awareness background colors (zero small colored dots):
     - `[EGO]` `CRITICAL_BRAKE` : `#DC2626` / BGR `(38, 38, 220)`
     - `[EGO]` `CAUTION`        : `#D97706` / BGR `(6, 119, 217)`
     - `[EGO]` `SAFE`           : `#15803D` / BGR `(61, 128, 21)`
     - `[OUT]` `Z <= 8.5 m`     : `#CA8A04` / BGR `(4, 138, 202)`
     - `[OUT]` `8.5 < Z <= 35m` : `#1E293B` / BGR `(59, 41, 30)` (`alpha = 0.78`)
     - Row 8 Overflow (`>35m`)  : `#0F172A` / BGR `(42, 23, 15)`
  4. Pin highest-threat `Lead [EGO]` at Row 2 (`PIN_LEAD_THEN_NEAR_TO_FAR`), followed seamlessly by
     `EXPIRING (0.60 s linear alpha fade-out) -> Near -> Far -> +N far (>35m)` with `0.50 m` swap
     hysteresis and `150 ms` numeric readout latch.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple


# Full-card ISO color palette: (bg_hex, bg_bgr, fg_hex, fg_bgr, base_alpha)
# Note: Dark-slate [OUT] cards & overflow summary use bright green (#4ADE80 -> BGR (128, 222, 74))
# on opaque dark background (alpha = 0.90) with zero border for high-contrast daylight readability.
ISO_CARD_PALETTE: Dict[str, Tuple[str, Tuple[int, int, int], str, Tuple[int, int, int], float]] = {
    "EGO_CRITICAL": ("#DC2626", (38, 38, 220), "#FFFFFF", (255, 255, 255), 0.94),
    "EGO_CAUTION": ("#D97706", (6, 119, 217), "#FFFFFF", (255, 255, 255), 0.93),
    "EGO_SAFE": ("#15803D", (61, 128, 21), "#FFFFFF", (255, 255, 255), 0.92),
    "OUT_NEAR_SIDE": ("#CA8A04", (4, 138, 202), "#FFFFFF", (255, 255, 255), 0.92),
    "OUT_MID_FAR": ("#1E293B", (59, 41, 30), "#4ADE80", (128, 222, 74), 0.90),
    "OVERFLOW_SUMMARY": ("#0F172A", (42, 23, 15), "#4ADE80", (128, 222, 74), 0.90),
}

_RISK_PRIORITY = {"CRITICAL_BRAKE": 0, "CAUTION": 1, "SAFE": 2}


def classify_object_iso_style(
    in_ego_lane: bool,
    risk_level: str,
    distance_m: float,
) -> Tuple[str, str, Tuple[int, int, int], str, Tuple[int, int, int], float]:
    """Return `(style_key, bg_hex, bg_bgr, fg_hex, fg_bgr, base_alpha)` per Section 5.4.2."""
    if in_ego_lane:
        r_up = str(risk_level).upper()
        if r_up == "CRITICAL_BRAKE":
            key = "EGO_CRITICAL"
        elif r_up == "CAUTION":
            key = "EGO_CAUTION"
        else:
            key = "EGO_SAFE"
    else:
        key = "OUT_NEAR_SIDE" if float(distance_m) <= 8.5 else "OUT_MID_FAR"
    bg_hex, bg_bgr, fg_hex, fg_bgr, base_alpha = ISO_CARD_PALETTE[key]
    return key, bg_hex, bg_bgr, fg_hex, fg_bgr, base_alpha


@dataclass
class TargetStackCard:
    row_number: int                     # 2..8 (Row 1 is reserved for [FCW | LDW] summary badge)
    track_id: Optional[int]
    lane_tag: str                       # "LEAD EGO" | "EGO" | "OUT" | "OVERFLOW"
    class_label: str
    display_distance_m: float
    ttc_s: Optional[float]
    risk_level: str
    style_key: str
    bg_hex: str
    bg_bgr: Tuple[int, int, int]
    fg_hex: str
    fg_bgr: Tuple[int, int, int]
    alpha: float                        # Effective opacity in [0.0 .. 1.0] (includes fade-out)
    is_pinned_lead: bool = False
    is_expiring: bool = False
    is_overflow_summary: bool = False
    overflow_count: int = 0
    text_utf8: str = ""
    text_ascii: str = ""


@dataclass
class _TrackSlotState:
    track_id: int
    class_label: str
    in_ego_lane: bool
    risk_level: str
    raw_distance_m: float
    latched_distance_m: float
    last_digit_latch_s: float
    ttc_s: Optional[float]
    last_seen_s: float


class TargetStackTracker:
    """Stateful 8-row target stack manager with 0.50 m swap hysteresis, 0.60 s fade-out & 150 ms digit latch."""

    DIGIT_LATCH_PERIOD_S: float = 0.150
    FAR_HORIZON_CUTOFF_M: float = 35.0

    def __init__(self) -> None:
        self._states: Dict[int, _TrackSlotState] = {}
        self._prev_order_ids: List[int] = []

    def reset(self) -> None:
        self._states.clear()
        self._prev_order_ids.clear()

    def _sort_with_hysteresis(
        self,
        items: List[_TrackSlotState],
        hysteresis_m: float,
        descending: bool = False,
    ) -> List[_TrackSlotState]:
        if len(items) <= 1:
            return items
        # Start from previous relative order for tracks that existed on the prior frame, then append newcomers
        by_id = {it.track_id: it for it in items}
        prev_rank = {tid: idx for idx, tid in enumerate(self._prev_order_ids)}
        ordered = sorted(
            items,
            key=lambda it: (
                0 if it.track_id in prev_rank else 1,
                prev_rank.get(it.track_id, 9999),
                -it.raw_distance_m if descending else it.raw_distance_m,
            ),
        )
        # Bubble-pass only swapping adjacent items when their distance separation exceeds hysteresis_m
        # (newcomers not in prev_rank use 0.0 hysteresis so they immediately slot into true metric position)
        n = len(ordered)
        for _ in range(n):
            swapped = False
            for i in range(n - 1):
                a, b = ordered[i], ordered[i + 1]
                both_prev = (a.track_id in prev_rank) and (b.track_id in prev_rank)
                h_eff = float(hysteresis_m) if both_prev else 0.0
                if not descending:
                    need_swap = (a.raw_distance_m - b.raw_distance_m) > h_eff
                else:
                    need_swap = (b.raw_distance_m - a.raw_distance_m) > h_eff
                if need_swap:
                    ordered[i], ordered[i + 1] = b, a
                    swapped = True
            if not swapped:
                break
        _ = by_id
        return ordered

    def update(
        self,
        objects_3d: Sequence[Any],
        timestamp_s: float,
        layers_cfg: Optional[Dict[str, Any]] = None,
    ) -> List[TargetStackCard]:
        cfg = layers_cfg or {}
        if not bool(cfg.get("show_right_target_stack", True)):
            self._prev_order_ids.clear()
            return []

        show_in = bool(cfg.get("show_in_lane_objects_dist", True))
        show_out = bool(cfg.get("show_out_of_lane_objects_dist", True))
        if (not show_in) and (not show_out):
            self._states.clear()
            self._prev_order_ids.clear()
            return []

        max_rows = max(3, min(10, int(cfg.get("target_stack_max_rows", 8))))
        max_target_slots = max_rows - 1  # Row 1 is always [FCW | LDW]
        sort_mode = str(cfg.get("target_stack_sort_mode", "PIN_LEAD_THEN_NEAR_TO_FAR")).upper()
        fadeout_s = max(0.10, min(2.0, float(cfg.get("target_stack_fadeout_s", 0.60))))
        hysteresis_m = max(0.0, min(2.0, float(cfg.get("target_stack_swap_hysteresis_m", 0.50))))
        now_s = float(timestamp_s)

        active_near_mid_ids = set()
        far_overflow_count = 0

        for raw_obj in objects_3d:
            d = raw_obj.to_dict() if hasattr(raw_obj, "to_dict") else dict(raw_obj)
            if not bool(d.get("is_collision_target", True)):
                continue
            in_ego = bool(d.get("in_ego_lane", False))
            if in_ego and not show_in:
                continue
            if (not in_ego) and not show_out:
                continue

            dist_m = float(d.get("distance_m", 99.0))
            tid = int(d.get("track_id", 0))
            cls_lbl = str(d.get("class", d.get("class_name", "Obj"))).capitalize()
            risk = str(d.get("risk_level", "SAFE")).upper()
            ttc_v = float(d["ttc_s"]) if d.get("ttc_s") is not None else None

            if dist_m > self.FAR_HORIZON_CUTOFF_M:
                far_overflow_count += 1
                self._states.pop(tid, None)
                continue

            active_near_mid_ids.add(tid)
            st = self._states.get(tid)
            if st is None:
                self._states[tid] = _TrackSlotState(
                    track_id=tid,
                    class_label=cls_lbl,
                    in_ego_lane=in_ego,
                    risk_level=risk,
                    raw_distance_m=dist_m,
                    latched_distance_m=round(dist_m, 1),
                    last_digit_latch_s=now_s,
                    ttc_s=ttc_v,
                    last_seen_s=now_s,
                )
            else:
                st.class_label = cls_lbl
                st.in_ego_lane = in_ego
                st.risk_level = risk
                st.raw_distance_m = dist_m
                st.ttc_s = ttc_v
                st.last_seen_s = now_s
                if (now_s - st.last_digit_latch_s) >= self.DIGIT_LATCH_PERIOD_S or (now_s < st.last_digit_latch_s):
                    st.latched_distance_m = round(dist_m, 1)
                    st.last_digit_latch_s = now_s

        # Partition into active vs expiring (fade-out) and purge fully expired tracks
        active_list: List[_TrackSlotState] = []
        expiring_list: List[Tuple[_TrackSlotState, float]] = []
        stale_ids: List[int] = []
        for tid, st in self._states.items():
            # Respect live toggle changes on expiring tracks too
            if (st.in_ego_lane and not show_in) or ((not st.in_ego_lane) and not show_out):
                stale_ids.append(tid)
                continue
            if tid in active_near_mid_ids:
                active_list.append(st)
            else:
                dt_gone = max(0.0, now_s - st.last_seen_s)
                if dt_gone >= fadeout_s:
                    stale_ids.append(tid)
                else:
                    fade_ratio = 0.35 + 0.65 * max(0.0, 1.0 - (dt_gone / fadeout_s))
                    expiring_list.append((st, fade_ratio))

        for tid in stale_ids:
            self._states.pop(tid, None)

        # 1. Select pinned Lead [EGO] threat for Row 2 if enabled
        pinned_lead: Optional[_TrackSlotState] = None
        if sort_mode == "PIN_LEAD_THEN_NEAR_TO_FAR" and show_in:
            ego_cands = [s for s in active_list if s.in_ego_lane]
            if ego_cands:
                ego_cands.sort(key=lambda s: (_RISK_PRIORITY.get(s.risk_level, 2), s.raw_distance_m))
                pinned_lead = ego_cands[0]

        rem_active = [s for s in active_list if (pinned_lead is None or s.track_id != pinned_lead.track_id)]
        descending = sort_mode == "FAR_TO_NEAR"
        sorted_active = self._sort_with_hysteresis(rem_active, hysteresis_m=hysteresis_m, descending=descending)
        self._prev_order_ids = [s.track_id for s in sorted_active]

        expiring_list.sort(key=lambda pair: pair[0].raw_distance_m)

        # Build candidate sequence before applying the hard 7-slot (Rows 2..8) cap
        # Each candidate is (state, fade_mult, is_pinned, is_expiring)
        candidates: List[Tuple[_TrackSlotState, float, bool, bool]] = []
        if pinned_lead is not None:
            candidates.append((pinned_lead, 1.0, True, False))
        for st_exp, f_mult in expiring_list:
            candidates.append((st_exp, f_mult, False, True))
        for st_act in sorted_active:
            candidates.append((st_act, 1.0, False, False))

        total_overflow = far_overflow_count
        if total_overflow > 0:
            # Reserve bottom slot (Row 8) for the overflow summary card
            avail_obj_slots = max(1, max_target_slots - 1)
            if len(candidates) > avail_obj_slots:
                total_overflow += len(candidates) - avail_obj_slots
                candidates = candidates[:avail_obj_slots]
        elif len(candidates) > max_target_slots:
            # More than 7 near/mid objects: keep top (max_target_slots - 1) and summarize the rest in Row 8
            avail_obj_slots = max(1, max_target_slots - 1)
            total_overflow = len(candidates) - avail_obj_slots
            candidates = candidates[:avail_obj_slots]

        cards: List[TargetStackCard] = []
        row_num = 2
        for st, fade_mult, is_pin, is_exp in candidates:
            s_key, bg_hex, bg_bgr, fg_hex, fg_bgr, base_alpha = classify_object_iso_style(
                st.in_ego_lane, st.risk_level, st.raw_distance_m
            )
            eff_alpha = round(float(base_alpha * fade_mult), 3)
            lane_tag = "LEAD EGO" if is_pin else ("EGO" if st.in_ego_lane else "OUT")
            ttc_part = f"  {st.ttc_s:.1f}s" if (st.in_ego_lane and st.ttc_s is not None) else ""
            exp_utf8 = " (mờ)" if is_exp else ""
            exp_ascii = " (fade)" if is_exp else ""
            pin_prefix = "📌 " if is_pin else ""

            txt_utf8 = f"{pin_prefix}{lane_tag} | {st.class_label} #{st.track_id:02d}   {st.latched_distance_m:4.1f}m{ttc_part}{exp_utf8}"
            txt_ascii = f"{lane_tag} | {st.class_label} #{st.track_id:02d}  {st.latched_distance_m:4.1f}m{ttc_part}{exp_ascii}"

            cards.append(
                TargetStackCard(
                    row_number=row_num,
                    track_id=st.track_id,
                    lane_tag=lane_tag,
                    class_label=st.class_label,
                    display_distance_m=st.latched_distance_m,
                    ttc_s=st.ttc_s if st.in_ego_lane else None,
                    risk_level=st.risk_level,
                    style_key=s_key,
                    bg_hex=bg_hex,
                    bg_bgr=bg_bgr,
                    fg_hex=fg_hex,
                    fg_bgr=fg_bgr,
                    alpha=eff_alpha,
                    is_pinned_lead=is_pin,
                    is_expiring=is_exp,
                    text_utf8=txt_utf8,
                    text_ascii=txt_ascii,
                )
            )
            row_num += 1

        if total_overflow > 0 and len(cards) < max_target_slots:
            bg_hex, bg_bgr, fg_hex, fg_bgr, base_alpha = ISO_CARD_PALETTE["OVERFLOW_SUMMARY"]
            cards.append(
                TargetStackCard(
                    row_number=row_num,
                    track_id=None,
                    lane_tag="OVERFLOW",
                    class_label="",
                    display_distance_m=self.FAR_HORIZON_CUTOFF_M,
                    ttc_s=None,
                    risk_level="SAFE",
                    style_key="OVERFLOW_SUMMARY",
                    bg_hex=bg_hex,
                    bg_bgr=bg_bgr,
                    fg_hex=fg_hex,
                    fg_bgr=fg_bgr,
                    alpha=base_alpha,
                    is_overflow_summary=True,
                    overflow_count=int(total_overflow),
                    text_utf8=f"+{total_overflow} mục tiêu rất xa (>35m)",
                    text_ascii=f"+{total_overflow} far targets (>35m)",
                )
            )

        return cards


__all__ = [
    "ISO_CARD_PALETTE",
    "TargetStackCard",
    "TargetStackTracker",
    "classify_object_iso_style",
]
