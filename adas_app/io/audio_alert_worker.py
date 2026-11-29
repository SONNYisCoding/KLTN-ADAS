"""
`adas_app/io/audio_alert_worker.py` — Non-Blocking ISO 15623 (FCW) & ISO 17361 (LDW) Audio Alert Worker
=======================================================================================================
Implements Section 7 & Gate 8 of `/KLTN-ADAS/reference/DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md`:
  1. Synthesizes 3 pure-NumPy 16-bit 44.1 kHz PCM `.wav` assets on first startup (zero external audio files):
     - `fcw_critical.wav`: 3 double high-pitched beeps at `2400 Hz` (`90 ms` ON / `50 ms` OFF), `cooldown = 0.80 s`.
     - `fcw_caution.wav` : 2 mid-pitched beeps at `1400 Hz` (`120 ms` ON / `80 ms` OFF), `cooldown = 1.80 s`.
     - `ldw_beep.wav`    : Simulated rumble-strip chord `520 Hz + 780 Hz` (`180 ms`), `cooldown = 2.50 s`.
  2. Strict Priority & Anti-Nuisance Discipline:
     - Priority order: `FCW_CRITICAL > FCW_CAUTION > LDW_WARNING`.
     - Immediate hard silence when `is_ego_stationary == True`, `enable_audio_alerts == False` (mute),
       or `camera_reconnecting == True` (Section 3.2).
     - `LDW_WARNING` additionally suppressed at open intersections (`is_intersection_open == True`).
"""

from __future__ import annotations

import platform
import queue
import shutil
import subprocess
import threading
import time
import wave
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np

import adas_app
from adas_app.core.contracts import FramePerceptionResult

try:
    import winsound as _winsound
except ImportError:  # pragma: no cover
    _winsound = None  # type: ignore


ALERT_COOLDOWNS_S: Dict[str, float] = {
    "FCW_CRITICAL": 0.80,
    "FCW_CAUTION": 1.80,
    "LDW_WARNING": 2.50,
}


def _cosine_fade_envelope(n_samples: int, sample_rate: int = 44100, fade_ms: float = 5.0) -> np.ndarray:
    env = np.ones(n_samples, dtype=np.float64)
    n_fade = min(n_samples // 2, max(1, int(round(sample_rate * (fade_ms / 1000.0)))))
    ramp = 0.5 * (1.0 - np.cos(np.linspace(0.0, np.pi, n_fade, dtype=np.float64)))
    env[:n_fade] = ramp
    env[-n_fade:] = ramp[::-1]
    return env


def _synth_tone_burst(
    freqs_hz: Sequence[float],
    duration_ms: float,
    amplitude: float = 0.65,
    sample_rate: int = 44100,
) -> np.ndarray:
    n = max(1, int(round(sample_rate * (duration_ms / 1000.0))))
    t = np.arange(n, dtype=np.float64) / float(sample_rate)
    sig = np.zeros(n, dtype=np.float64)
    for f in freqs_hz:
        sig += np.sin(2.0 * np.pi * float(f) * t)
    sig /= max(1, len(freqs_hz))
    sig *= float(amplitude) * _cosine_fade_envelope(n, sample_rate=sample_rate)
    return sig


def _write_pcm16_wav(filepath: Path, signal_f64: np.ndarray, sample_rate: int = 44100) -> Path:
    filepath.parent.mkdir(parents=True, exist_ok=True)
    pcm16 = np.clip(np.rint(signal_f64 * 32767.0), -32768, 32767).astype("<i2")
    tmp_p = filepath.with_suffix(".wav.tmp")
    with wave.open(str(tmp_p), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(int(sample_rate))
        wf.writeframes(pcm16.tobytes())
    tmp_p.replace(filepath)
    return filepath


def ensure_iso_alert_wav_assets(sounds_dir: Optional[Path] = None, sample_rate: int = 44100) -> Dict[str, Path]:
    """Synthesize `fcw_critical.wav`, `fcw_caution.wav`, and `ldw_beep.wav` if missing."""
    sdir = Path(sounds_dir) if sounds_dir is not None else adas_app.SOUNDS_DIR
    sdir.mkdir(parents=True, exist_ok=True)

    crit_p = sdir / "fcw_critical.wav"
    if not crit_p.is_file() or crit_p.stat().st_size < 256:
        on_90 = _synth_tone_burst([2400.0], duration_ms=90.0, amplitude=0.78, sample_rate=sample_rate)
        off_50 = np.zeros(int(round(sample_rate * 0.050)), dtype=np.float64)
        seq = np.concatenate([on_90, off_50, on_90, off_50, on_90])
        _write_pcm16_wav(crit_p, seq, sample_rate=sample_rate)

    caut_p = sdir / "fcw_caution.wav"
    if not caut_p.is_file() or caut_p.stat().st_size < 256:
        on_120 = _synth_tone_burst([1400.0], duration_ms=120.0, amplitude=0.62, sample_rate=sample_rate)
        off_80 = np.zeros(int(round(sample_rate * 0.080)), dtype=np.float64)
        seq = np.concatenate([on_120, off_80, on_120])
        _write_pcm16_wav(caut_p, seq, sample_rate=sample_rate)

    ldw_p = sdir / "ldw_beep.wav"
    if not ldw_p.is_file() or ldw_p.stat().st_size < 256:
        # Modulated 520 Hz + 780 Hz rumble-strip alert (180 ms)
        base = _synth_tone_burst([520.0, 780.0], duration_ms=180.0, amplitude=0.58, sample_rate=sample_rate)
        t = np.arange(len(base), dtype=np.float64) / float(sample_rate)
        rumble = 0.75 + 0.25 * np.sin(2.0 * np.pi * 28.0 * t)
        _write_pcm16_wav(ldw_p, base * rumble, sample_rate=sample_rate)

    return {
        "FCW_CRITICAL": crit_p,
        "FCW_CAUTION": caut_p,
        "LDW_WARNING": ldw_p,
    }


class AudioAlertWorker:
    """Asynchronous ISO 15623 / ISO 17361 audio alert dispatcher with priority preemption & stationary silence."""

    def __init__(
        self,
        sounds_dir: Optional[Path] = None,
        enabled: bool = True,
        player_override: Optional[Callable[[str, Path], None]] = None,
    ) -> None:
        self.wav_paths = ensure_iso_alert_wav_assets(sounds_dir)
        self._enabled = bool(enabled)
        self._camera_reconnecting = False
        self._player_override = player_override
        self._last_played_s: Dict[str, float] = {}
        self._active_priority_until_s: Dict[str, float] = {}
        self._play_history: List[Tuple[float, str]] = []
        self._lock = threading.Lock()
        self._queue: "queue.Queue[Optional[Tuple[str, Path]]]" = queue.Queue(maxsize=4)
        self._stop_event = threading.Event()
        self._linux_player = shutil.which("aplay") or shutil.which("paplay")
        self._worker = threading.Thread(target=self._playback_loop, name="AudioAlertWorker", daemon=True)
        self._worker.start()

    @property
    def enabled(self) -> bool:
        return self._enabled

    @property
    def play_history(self) -> List[Tuple[float, str]]:
        with self._lock:
            return list(self._play_history)

    def set_enabled(self, enabled: bool) -> None:
        self._enabled = bool(enabled)
        if not self._enabled:
            self.silence_immediately()

    def set_camera_reconnecting(self, reconnecting: bool) -> None:
        self._camera_reconnecting = bool(reconnecting)
        if self._camera_reconnecting:
            self.silence_immediately()

    def silence_immediately(self) -> None:
        """Purge queued alerts and stop ongoing async OS audio immediately (Section 3.2 & Section 7)."""
        while True:
            try:
                self._queue.get_nowait()
            except queue.Empty:
                break
        if _winsound is not None and platform.system().lower() == "windows" and self._player_override is None:
            try:
                _winsound.PlaySound(None, _winsound.SND_PURGE)
            except Exception:
                pass

    def evaluate_and_trigger(
        self,
        result: FramePerceptionResult,
        enable_audio_alerts: Optional[bool] = None,
        now_s: Optional[float] = None,
    ) -> Optional[str]:
        """Evaluate ISO alert rules for `result` in `< 0.02 ms` without blocking caller thread.
        Returns triggered alert key (`'FCW_CRITICAL'`, `'FCW_CAUTION'`, `'LDW_WARNING'`) or `None`."""
        t_now = float(now_s) if now_s is not None else time.perf_counter()
        eff_enabled = self._enabled if enable_audio_alerts is None else (self._enabled and bool(enable_audio_alerts))

        # Hard auto-silence gates: muted, camera lost, or ego vehicle stationary
        if (not eff_enabled) or self._camera_reconnecting or bool(result.road_context.is_ego_stationary):
            if bool(result.road_context.is_ego_stationary) or (not eff_enabled) or self._camera_reconnecting:
                self.silence_immediately()
            return None

        # Priority selection: FCW_CRITICAL > FCW_CAUTION > LDW_WARNING
        cand: Optional[str] = None
        if result.fcw.risk_level == "CRITICAL_BRAKE":
            cand = "FCW_CRITICAL"
        elif result.fcw.risk_level == "CAUTION":
            cand = "FCW_CAUTION"
        elif bool(result.ldw.alert) and (not bool(result.road_context.is_intersection_open)):
            cand = "LDW_WARNING"

        if cand is None:
            return None

        with self._lock:
            # Suppress lower-priority alerts while a higher-priority alert window is active
            if cand == "FCW_CAUTION" and t_now < self._active_priority_until_s.get("FCW_CRITICAL", -1e9):
                return None
            if cand == "LDW_WARNING" and (
                t_now < self._active_priority_until_s.get("FCW_CRITICAL", -1e9)
                or t_now < self._active_priority_until_s.get("FCW_CAUTION", -1e9)
            ):
                return None

            cooldown = ALERT_COOLDOWNS_S[cand]
            last_t = self._last_played_s.get(cand, -1e9)
            if (t_now - last_t) < cooldown:
                return None

            self._last_played_s[cand] = t_now
            self._active_priority_until_s[cand] = t_now + cooldown
            self._play_history.append((round(t_now, 4), cand))

        wav_path = self.wav_paths[cand]
        if cand == "FCW_CRITICAL":
            # Preempt any queued lower-priority sound
            self.silence_immediately()
        try:
            self._queue.put_nowait((cand, wav_path))
        except queue.Full:
            pass
        return cand

    def _playback_loop(self) -> None:
        os_name = platform.system().lower()
        while not self._stop_event.is_set():
            try:
                item = self._queue.get(timeout=0.20)
            except queue.Empty:
                continue
            if item is None:
                break
            alert_key, wav_p = item
            if self._stop_event.is_set() or (not self._enabled) or self._camera_reconnecting:
                continue
            try:
                if self._player_override is not None:
                    self._player_override(alert_key, wav_p)
                elif os_name == "windows" and _winsound is not None:
                    _winsound.PlaySound(str(wav_p), _winsound.SND_FILENAME | _winsound.SND_ASYNC | _winsound.SND_NODEFAULT)
                elif self._linux_player:
                    cmd = [self._linux_player, "-q", str(wav_p)] if "aplay" in self._linux_player else [self._linux_player, str(wav_p)]
                    subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except Exception:
                pass

    def close(self) -> None:
        self._stop_event.set()
        self.silence_immediately()
        try:
            self._queue.put_nowait(None)
        except queue.Full:
            pass
        self._worker.join(timeout=1.0)


__all__ = [
    "ALERT_COOLDOWNS_S",
    "AudioAlertWorker",
    "ensure_iso_alert_wav_assets",
]
