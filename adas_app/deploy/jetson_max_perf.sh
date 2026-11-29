#!/usr/bin/env bash
# ==============================================================================
# KLTN-ADAS — Lock Maximum GPU/CPU Clocks on NVIDIA Jetson Orin Nano
# ==============================================================================
# Locks MAXN / 15W power mode (`nvpmodel -m 0`) and disables dynamic frequency
# scaling (`jetson_clocks`) so AI frame latency stays deterministic in-vehicle.

set -euo pipefail

NON_INTERACTIVE=0
if [[ "${1:-}" == "--non-interactive" ]]; then
    NON_INTERACTIVE=1
fi

run_priv() {
    if [[ "$(id -u)" -eq 0 ]]; then
        "$@"
    elif [[ "${NON_INTERACTIVE}" -eq 1 ]]; then
        sudo -n "$@"
    else
        sudo "$@"
    fi
}

echo "[KLTN-ADAS Jetson MaxPerf] Configuring nvpmodel -m 0 (MAXN) & jetson_clocks ..."
if command -v nvpmodel >/dev/null 2>&1; then
    run_priv nvpmodel -m 0
    nvpmodel -q | head -n 3 || true
else
    echo "[KLTN-ADAS Jetson MaxPerf] Warning: 'nvpmodel' utility not found on PATH."
fi

if command -v jetson_clocks >/dev/null 2>&1; then
    run_priv jetson_clocks
    echo "[KLTN-ADAS Jetson MaxPerf] jetson_clocks locked successfully."
else
    echo "[KLTN-ADAS Jetson MaxPerf] Warning: 'jetson_clocks' utility not found on PATH."
fi

echo "[KLTN-ADAS Jetson Thermal Snapshot]"
for z in /sys/devices/virtual/thermal/thermal_zone*; do
    if [[ -r "${z}/type" && -r "${z}/temp" ]]; then
        z_type="$(cat "${z}/type" 2>/dev/null || echo "zone")"
        z_raw="$(cat "${z}/temp" 2>/dev/null || echo "0")"
        awk -v t="${z_type}" -v v="${z_raw}" 'BEGIN { printf("  %-18s : %.1f C\n", t, (v > 200 ? v / 1000.0 : v)) }'
    fi
done
