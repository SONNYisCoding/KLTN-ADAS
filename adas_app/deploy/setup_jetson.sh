#!/usr/bin/env bash
# ==============================================================================
# KLTN-ADAS — NVIDIA Jetson Orin Nano Setup Script (JetPack 5.x / 6.x aarch64)
# ==============================================================================
# Preserves JetPack's hardware-accelerated `tensorrt`, `cv2` (GStreamer + NVMM),
# and CUDA runtime via `python3 -m venv .venv --system-site-packages`.
# NEVER installs `opencv-python` from PyPI on Jetson!

set -euo pipefail

DEPLOY_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_ROOT="$(cd "${DEPLOY_DIR}/.." && pwd)"
REPO_PARENT="$(cd "${APP_ROOT}/.." && pwd)"
VENV_DIR="${APP_ROOT}/.venv"

echo "======================================================================"
echo "  KLTN-ADAS NVIDIA Jetson Environment Bootstrapper"
echo "  AppRoot : ${APP_ROOT}"
echo "======================================================================"

if [[ -r /proc/device-tree/model ]]; then
    BOARD_MODEL="$(tr -d '\0' < /proc/device-tree/model)"
    echo "[Jetson Probe] Board model: ${BOARD_MODEL}"
else
    echo "[Jetson Probe] Notice: /proc/device-tree/model not found (non-Jetson Linux host)."
fi

echo "[1/4] Creating virtual environment with --system-site-packages at ${VENV_DIR} ..."
python3 -m venv "${VENV_DIR}" --system-site-packages

VENV_PY="${VENV_DIR}/bin/python3"
echo "[2/4] Upgrading pip & installing lightweight user-space packages ..."
"${VENV_PY}" -m pip install --upgrade pip wheel
"${VENV_PY}" -m pip install -r "${DEPLOY_DIR}/requirements_jetson.txt"

# Safety guard: ensure nobody accidentally pulled PyPI opencv-python into the venv site-packages
if "${VENV_PY}" -m pip list --local | grep -E "^opencv-(python|contrib-python)" >/dev/null 2>&1; then
    echo "[Safety Guard] Removing accidental local PyPI opencv wheel to restore JetPack GStreamer cv2 ..."
    "${VENV_PY}" -m pip uninstall -y opencv-python opencv-contrib-python opencv-python-headless || true
fi

echo "[3/4] Verifying inherited JetPack OpenCV GStreamer & TensorRT bindings ..."
PYTHONPATH="${REPO_PARENT}:${PYTHONPATH:-}" "${VENV_PY}" - <<'PYEOF'
import cv2
import adas_app
from adas_app.inference.trt_engine_builder import detect_host_hardware_profile

build_info = cv2.getBuildInformation()
has_gst = "GStreamer:                   YES" in build_info or "GStreamer: YES" in build_info
print(f"[OpenCV] version={cv2.__version__} | GStreamer_enabled={has_gst}")
print(f"[Hardware Profile] {detect_host_hardware_profile()}")
PYEOF

echo "[4/4] Marking Jetson helper scripts executable ..."
chmod +x "${DEPLOY_DIR}/jetson_max_perf.sh"

echo ""
echo "Jetson setup complete!"
echo "  1. Lock max clocks before in-vehicle run : sudo ${DEPLOY_DIR}/jetson_max_perf.sh"
echo "  2. Launch Fullscreen Cockpit GUI         : PYTHONPATH=${REPO_PARENT} ${VENV_PY} -m adas_app.main --cockpit"
echo "  3. Launch Headless MJPEG Web Stream      : PYTHONPATH=${REPO_PARENT} ${VENV_PY} -m adas_app.main --headless --source 0 --mjpeg-host 0.0.0.0 --mjpeg-port 8080"
