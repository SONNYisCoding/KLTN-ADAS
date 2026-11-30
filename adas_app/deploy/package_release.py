#!/usr/bin/env python3
"""
`adas_app/deploy/package_release.py` — Multi-Target Release Packager (`win-dml`, `win-rtx`, `jetson-bundle`)
=============================================================================================================
Builds clean, self-contained deployment artifacts tailored to each target hardware class:

  1. `win-dml`       : Windows 10/11 (x64) Universal DirectX 12 `.exe` bundle (`onnxruntime-directml`).
                       Runs on GTX 950M, Intel Iris Xe, AMD Radeon, and RTX laptops without CUDA Toolkit.
  2. `win-rtx`       : Windows 10/11 (x64) High-Performance NVIDIA RTX `.exe` bundle (`onnxruntime-gpu`).
                       Optimized for Turing / Ampere / Ada / Blackwell GPUs (`SM >= 7.5`).
  3. `jetson-bundle` : NVIDIA Jetson Orin Nano (`Linux aarch64`, JetPack 5.x/6.x) clean `.tar.gz` bundle
                       with normalized Unix `LF` line endings and `0755` executable script permissions,
                       ready for `setup_jetson.sh` (`venv --system-site-packages` preserving TensorRT & NVMM).

Usage examples:
  - Interactive menu : `python adas_app/deploy/package_release.py`
  - Windows DirectML : `python adas_app/deploy/package_release.py --target win-dml`
  - Windows RTX CUDA : `python adas_app/deploy/package_release.py --target win-rtx`
  - Jetson Orin Nano : `python adas_app/deploy/package_release.py --target jetson-bundle`
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import shutil
import subprocess
import sys
import tarfile
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Sequence

DEPLOY_DIR: Path = Path(__file__).resolve().parent
APP_ROOT: Path = DEPLOY_DIR.parent
REPO_PARENT: Path = APP_ROOT.parent

if str(REPO_PARENT) not in sys.path:
    sys.path.insert(0, str(REPO_PARENT))

import adas_app  # noqa: E402
from adas_app.core.adas_config_hud import load_adas_yaml, save_adas_yaml  # noqa: E402

VALID_TARGETS = ("win-dml", "win-rtx", "jetson-bundle")

_EXCLUDED_DIR_NAMES = {
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".venv",
    "venv",
    ".build_venvs",
    "dist",
    "build_pyinstaller",
    "releases",
    "tests",
}

_TEXT_LF_SUFFIXES = {".sh", ".service", ".py", ".yaml", ".yml", ".md", ".json", ".txt", ".gitignore", ".gitkeep"}


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def _create_desktop_shortcuts_ps1_content() -> str:
    return (
        '$ErrorActionPreference = "Stop"\r\n'
        '$BundleDir = Split-Path -Parent $MyInvocation.MyCommand.Path\r\n'
        '$ExePath = Join-Path $BundleDir "KLTN_ADAS.exe"\r\n'
        '$DesktopDir = [Environment]::GetFolderPath("Desktop")\r\n'
        '$WshShell = New-Object -ComObject WScript.Shell\r\n'
        '\r\n'
        '$S1 = $WshShell.CreateShortcut((Join-Path $DesktopDir "KLTN-ADAS.lnk"))\r\n'
        '$S1.TargetPath = $ExePath\r\n'
        '$S1.WorkingDirectory = $BundleDir\r\n'
        '$S1.Description = "KLTN-ADAS Real-Time Vision Collision & Lane Warning"\r\n'
        '$S1.Save()\r\n'
        '\r\n'
        '$S2 = $WshShell.CreateShortcut((Join-Path $DesktopDir "KLTN-ADAS Cockpit.lnk"))\r\n'
        '$S2.TargetPath = $ExePath\r\n'
        '$S2.Arguments = "--cockpit"\r\n'
        '$S2.WorkingDirectory = $BundleDir\r\n'
        '$S2.Description = "KLTN-ADAS In-Vehicle Fullscreen Cockpit Mode"\r\n'
        '$S2.Save()\r\n'
        '\r\n'
        'Write-Host "[OK] Created Desktop shortcuts: KLTN-ADAS & KLTN-ADAS Cockpit" -ForegroundColor Green\r\n'
    )


def build_release_manifest(
    target: str,
    staged_onnx_files: Sequence[Path],
) -> Dict[str, object]:
    models_info = [
        {
            "filename": fp.name,
            "size_mb": round(fp.stat().st_size / (1024.0 * 1024.0), 2),
            "sha256": _sha256_file(fp),
        }
        for fp in staged_onnx_files
        if fp.is_file() and fp.suffix.lower() == ".onnx"
    ]
    return {
        "application": "KLTN-ADAS",
        "version": adas_app.__version__,
        "release_target": target,
        "built_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "onnx_models_bundled": len(models_info) > 0,
        "onnx_models": models_info,
    }


def stage_windows_external_bundle(
    bundle_dir: Path,
    target: str,
    include_models: bool = True,
    onnx_source_dir: Optional[Path] = None,
) -> Dict[str, object]:
    """Populate editable runtime directories (`configs/`, `docs/`, `models/`, `recordings/`, launchers)
    directly beside `KLTN_ADAS.exe` for `win-dml` or `win-rtx`."""
    if target not in ("win-dml", "win-rtx"):
        raise ValueError(f"Expected 'win-dml' or 'win-rtx', got '{target}'")

    bundle_dir = Path(bundle_dir)
    ext_configs = bundle_dir / "configs"
    ext_docs = bundle_dir / "docs"
    ext_onnx = bundle_dir / "models" / "exported_onnx"
    ext_cache = bundle_dir / "models" / "engine_cache"
    ext_rec = bundle_dir / "recordings"
    ext_sounds = bundle_dir / "assets" / "sounds"

    for d in (ext_configs, ext_onnx, ext_cache, ext_rec, ext_sounds):
        d.mkdir(parents=True, exist_ok=True)

    # 1. Copy configs & tune default backend_priority for target edition
    if ext_configs.exists():
        shutil.rmtree(ext_configs)
    shutil.copytree(APP_ROOT / "configs", ext_configs)

    default_yaml_path = ext_configs / "adas_default_config.yaml"
    if default_yaml_path.is_file():
        ycfg = load_adas_yaml(default_yaml_path)
        if target == "win-rtx":
            ycfg["inference_acceleration"]["backend_priority"] = ["tensorrt", "onnx_cuda", "onnx_directml"]
        else:
            ycfg["inference_acceleration"]["backend_priority"] = ["onnx_directml", "onnx_cuda", "tensorrt"]
        save_adas_yaml(ycfg, default_yaml_path)

    # 2. Copy bilingual user guides & README
    src_docs = APP_ROOT / "docs"
    if src_docs.is_dir():
        if ext_docs.exists():
            shutil.rmtree(ext_docs)
        shutil.copytree(src_docs, ext_docs)
    if (APP_ROOT / "README.md").is_file():
        shutil.copy2(APP_ROOT / "README.md", bundle_dir / "README.md")

    # 3. Copy pre-synthesized ISO WAV alerts if present
    src_sounds = APP_ROOT / "assets" / "sounds"
    if src_sounds.is_dir():
        for wf in src_sounds.glob("*.wav"):
            shutil.copy2(wf, ext_sounds / wf.name)

    # 4. Copy portable .onnx weights + SHA256SUMS.txt when requested
    staged_onnx: List[Path] = []
    src_onnx = Path(onnx_source_dir) if onnx_source_dir is not None else (APP_ROOT / "models" / "exported_onnx")
    if include_models and src_onnx.is_dir():
        for mf in sorted(src_onnx.iterdir()):
            if mf.is_file() and mf.name != ".gitkeep":
                dst_mf = ext_onnx / mf.name
                shutil.copy2(mf, dst_mf)
                staged_onnx.append(dst_mf)
    else:
        (ext_onnx / ".gitkeep").write_text("", encoding="utf-8")

    (ext_cache / ".gitkeep").write_text("", encoding="utf-8")
    (ext_rec / ".gitkeep").write_text("", encoding="utf-8")

    # 5. Write convenience launchers & 1-click Desktop Shortcut creator
    (bundle_dir / "Launch_Desktop.bat").write_text(
        '@echo off\r\nstart "" "%~dp0KLTN_ADAS.exe"\r\n',
        encoding="ascii",
    )
    (bundle_dir / "Launch_Cockpit_Fullscreen.bat").write_text(
        '@echo off\r\nstart "" "%~dp0KLTN_ADAS.exe" --cockpit\r\n',
        encoding="ascii",
    )
    (bundle_dir / "Create_Desktop_Shortcuts.ps1").write_text(
        _create_desktop_shortcuts_ps1_content(),
        encoding="utf-8",
    )

    manifest = build_release_manifest(target=target, staged_onnx_files=staged_onnx)
    (bundle_dir / "RELEASE_MANIFEST.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return manifest


def _prepare_windows_build_venv(target: str, base_python: str) -> Path:
    venv_name = "venv_win_rtx" if target == "win-rtx" else "venv_win_dml"
    req_file = DEPLOY_DIR / ("requirements_win_nvidia.txt" if target == "win-rtx" else "requirements_win_igpu.txt")
    venv_dir = APP_ROOT / ".build_venvs" / venv_name
    venv_py = venv_dir / "Scripts" / "python.exe"

    if not venv_py.is_file():
        print(f"[Build Venv] Creating isolated build environment at {venv_dir} ...")
        venv_dir.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run([base_python, "-m", "venv", str(venv_dir)], check=True)

    subprocess.run([str(venv_py), "-m", "pip", "install", "--upgrade", "pip", "setuptools", "wheel"], check=True)
    # Prevent ORT provider namespace collision inside the build venv
    conflict_pkg = "onnxruntime-directml" if target == "win-rtx" else "onnxruntime-gpu"
    subprocess.run(
        [str(venv_py), "-m", "pip", "uninstall", "-y", "onnxruntime", conflict_pkg],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"[Build Venv] Installing {req_file.name} + pyinstaller>=6.0 ...")
    subprocess.run([str(venv_py), "-m", "pip", "install", "-r", str(req_file), "pyinstaller>=6.0.0"], check=True)
    return venv_py


def _zip_directory(source_dir: Path, out_zip_path: Path) -> Path:
    out_zip_path.parent.mkdir(parents=True, exist_ok=True)
    if out_zip_path.exists():
        out_zip_path.unlink()
    root_prefix = source_dir.parent
    with zipfile.ZipFile(out_zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for fp in sorted(source_dir.rglob("*")):
            if fp.is_file():
                zf.write(fp, arcname=fp.relative_to(root_prefix).as_posix())
    return out_zip_path


def build_windows_release(
    target: str,
    out_releases_dir: Path,
    include_models: bool = True,
    make_zip: bool = True,
    use_current_python: bool = False,
    base_python: str = sys.executable,
) -> Path:
    """Build `win-dml` or `win-rtx` standalone `PyInstaller --onedir` package (+ optional `.zip`)."""
    if sys.platform != "win32":
        raise RuntimeError(f"Target '{target}' must be built on a Windows x64 host.")

    py_exe = Path(base_python) if use_current_python else _prepare_windows_build_venv(target, base_python)
    if use_current_python:
        chk = subprocess.run([str(py_exe), "-c", "import PyInstaller"], capture_output=True)
        if chk.returncode != 0:
            subprocess.run([str(py_exe), "-m", "pip", "install", "pyinstaller>=6.0.0"], check=True)

    bundle_name = f"KLTN_ADAS_v{adas_app.__version__}_{target.replace('-', '_')}_x64"
    dist_root = APP_ROOT / "dist" / target
    work_root = APP_ROOT / "build_pyinstaller" / target
    if dist_root.exists():
        shutil.rmtree(dist_root)

    cmd = [
        str(py_exe),
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--onedir",
        "--noconsole",
        "--name",
        "KLTN_ADAS",
        "--paths",
        str(REPO_PARENT),
        "--distpath",
        str(dist_root),
        "--workpath",
        str(work_root),
        "--specpath",
        str(work_root),
        "--collect-submodules",
        "adas_app",
        "--collect-data",
        "adas_app.ui",
        str(APP_ROOT / "main.py"),
    ]
    print(f"[PyInstaller] Building '{target}' executable ...")
    subprocess.run(cmd, cwd=str(REPO_PARENT), check=True)

    pyi_out = dist_root / "KLTN_ADAS"
    final_bundle_dir = dist_root / bundle_name
    pyi_out.rename(final_bundle_dir)

    stage_windows_external_bundle(final_bundle_dir, target=target, include_models=include_models)
    print(f"[Stage OK] Standalone directory ready at: {final_bundle_dir}")

    if make_zip:
        zip_path = Path(out_releases_dir) / f"{bundle_name}.zip"
        print(f"[Archive] Compressing release archive -> {zip_path} ...")
        _zip_directory(final_bundle_dir, zip_path)
        print(f"[Release Ready] {zip_path} ({zip_path.stat().st_size / (1024 * 1024):.1f} MB)")
        return zip_path
    return final_bundle_dir


def _add_bytes_to_tar(tf: tarfile.TarFile, arcname: str, data: bytes, mode: int = 0o644) -> None:
    info = tarfile.TarInfo(name=arcname)
    info.size = len(data)
    info.mtime = int(time.time())
    info.mode = mode
    info.uid = 0
    info.gid = 0
    info.uname = "root"
    info.gname = "root"
    tf.addfile(info, io.BytesIO(data))


def build_jetson_bundle(
    out_releases_dir: Path,
    include_models: bool = True,
    onnx_source_dir: Optional[Path] = None,
) -> Path:
    """Create a clean, POSIX-normalized `.tar.gz` deployment archive for NVIDIA Jetson Orin Nano."""
    out_releases_dir = Path(out_releases_dir)
    out_releases_dir.mkdir(parents=True, exist_ok=True)
    archive_stem = f"KLTN_ADAS_v{adas_app.__version__}_jetson_aarch64"
    tar_path = out_releases_dir / f"{archive_stem}.tar.gz"
    if tar_path.exists():
        tar_path.unlink()

    src_onnx = Path(onnx_source_dir) if onnx_source_dir is not None else (APP_ROOT / "models" / "exported_onnx")
    onnx_files = (
        sorted(f for f in src_onnx.iterdir() if f.is_file() and f.name != ".gitkeep")
        if (include_models and src_onnx.is_dir())
        else []
    )
    manifest = build_release_manifest(target="jetson-bundle", staged_onnx_files=onnx_files)

    prefix = f"{archive_stem}/adas_app"
    with tarfile.open(tar_path, "w:gz", compresslevel=6) as tf:
        for fp in sorted(APP_ROOT.rglob("*")):
            if not fp.is_file():
                continue
            rel = fp.relative_to(APP_ROOT)
            parts = rel.parts
            if any(p in _EXCLUDED_DIR_NAMES for p in parts):
                continue
            if fp.suffix.lower() in {".pyc", ".pyo", ".pyd", ".engine", ".plan", ".cache"}:
                continue
            # Skip live recordings, pre-generated wavs, and Windows-only deploy scripts in Jetson bundle
            if parts[0] == "recordings" and fp.name != ".gitkeep":
                continue
            if parts[0] == "assets" and fp.suffix.lower() == ".wav":
                continue
            if parts[0] == "models" and len(parts) >= 2 and parts[1] == "exported_onnx":
                # Handled explicitly below according to `include_models`
                continue
            if parts[0] == "deploy" and (fp.suffix.lower() == ".ps1" or "win_" in fp.name):
                continue

            arc_rel = f"{prefix}/{rel.as_posix()}"
            is_exec = fp.suffix.lower() == ".sh" or fp.name == "main.py"
            fmode = 0o755 if is_exec else 0o644

            if fp.suffix.lower() in _TEXT_LF_SUFFIXES or fp.name in {".gitignore", ".gitkeep"}:
                raw_lf = fp.read_bytes().replace(b"\r\n", b"\n")
                _add_bytes_to_tar(tf, arc_rel, raw_lf, mode=fmode)
            else:
                ti = tf.gettarinfo(str(fp), arcname=arc_rel)
                ti.mode = fmode
                ti.uid = 0
                ti.gid = 0
                ti.uname = "root"
                ti.gname = "root"
                with open(fp, "rb") as fobj:
                    tf.addfile(ti, fobj)

        # Ensure empty runtime directories (.gitkeep) exist inside archive
        _add_bytes_to_tar(tf, f"{prefix}/models/engine_cache/.gitkeep", b"", mode=0o644)
        _add_bytes_to_tar(tf, f"{prefix}/recordings/.gitkeep", b"", mode=0o644)
        _add_bytes_to_tar(tf, f"{prefix}/assets/sounds/.gitkeep", b"", mode=0o644)

        if onnx_files:
            for mf in onnx_files:
                arc_m = f"{prefix}/models/exported_onnx/{mf.name}"
                if mf.suffix.lower() == ".txt":
                    _add_bytes_to_tar(tf, arc_m, mf.read_bytes().replace(b"\r\n", b"\n"), mode=0o644)
                else:
                    ti = tf.gettarinfo(str(mf), arcname=arc_m)
                    ti.mode = 0o644
                    ti.uid = 0
                    ti.gid = 0
                    ti.uname = "root"
                    ti.gname = "root"
                    with open(mf, "rb") as fobj:
                        tf.addfile(ti, fobj)
        else:
            _add_bytes_to_tar(tf, f"{prefix}/models/exported_onnx/.gitkeep", b"", mode=0o644)

        # Top-level quick-install note + release manifest
        quickstart = (
            f"# KLTN-ADAS v{adas_app.__version__} — NVIDIA Jetson Orin Nano Deployment Bundle\n\n"
            "1. Extract on Jetson:\n"
            f"   tar -xzf {tar_path.name}\n"
            f"   cd {archive_stem}\n\n"
            "2. Run one-command JetPack environment & Desktop shortcut installer:\n"
            "   bash ./adas_app/deploy/setup_jetson.sh\n\n"
            "3. Lock max clocks and launch Fullscreen Cockpit:\n"
            "   sudo ./adas_app/deploy/jetson_max_perf.sh\n"
            "   ./adas_app/.venv/bin/python3 -m adas_app.main --cockpit --config ./adas_app/configs/profiles/jetson_csi_720p_suv.yaml\n"
        ).encode("utf-8")
        _add_bytes_to_tar(tf, f"{archive_stem}/INSTALL_JETSON.txt", quickstart, mode=0o644)
        _add_bytes_to_tar(
            tf,
            f"{prefix}/RELEASE_MANIFEST.json",
            (json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode("utf-8"),
            mode=0o644,
        )

    print(f"[Release Ready] {tar_path} ({tar_path.stat().st_size / (1024 * 1024):.2f} MB)")
    return tar_path


def _prompt_interactive_target() -> str:
    print("=" * 72)
    print(f"  KLTN-ADAS v{adas_app.__version__} — Interactive Release Packager")
    print("=" * 72)
    print("  [1] win-dml       — Windows x64 Universal DirectX 12 (.exe + .zip)")
    print("                      (GTX 950M, Intel Iris Xe, AMD Radeon, or CPU fallback)")
    print("  [2] win-rtx       — Windows x64 High-Performance NVIDIA RTX (.exe + .zip)")
    print("                      (CUDA / TensorRT for RTX 20/30/40/50 GPUs)")
    print("  [3] jetson-bundle — NVIDIA Jetson Orin Nano Linux aarch64 (.tar.gz)")
    print("                      (Preserves JetPack TensorRT + GStreamer NVMM)")
    print("=" * 72)
    choice = input("Select package target [1/2/3] (default = 1): ").strip()
    mapping = {"": "win-dml", "1": "win-dml", "2": "win-rtx", "3": "jetson-bundle"}
    if choice in VALID_TARGETS:
        return choice
    if choice in mapping:
        return mapping[choice]
    raise ValueError(f"Invalid selection '{choice}'. Expected 1, 2, or 3.")


def build_arg_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="KLTN-ADAS Multi-Target Release Packager")
    ap.add_argument(
        "--target",
        type=str,
        default="",
        choices=["", "win-dml", "win-rtx", "jetson-bundle"],
        help="Target edition to package (omit for interactive selection menu)",
    )
    ap.add_argument(
        "--out-dir",
        type=str,
        default=str(APP_ROOT / "releases"),
        help="Output directory for generated .zip / .tar.gz release packages",
    )
    ap.add_argument(
        "--no-models",
        action="store_true",
        help="Exclude the ~456 MB exported_onnx/*.onnx weights for a lightweight code-only package",
    )
    ap.add_argument(
        "--no-zip",
        action="store_true",
        help="For Windows targets: build folder only without compressing to .zip",
    )
    ap.add_argument(
        "--use-current-python",
        action="store_true",
        help="For Windows targets: run PyInstaller inside current Python interpreter instead of creating .build_venvs/",
    )
    return ap


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_arg_parser().parse_args(argv)
    target = args.target.strip()
    if not target:
        if not sys.stdin.isatty():
            raise ValueError("--target {win-dml,win-rtx,jetson-bundle} is required in non-interactive mode.")
        target = _prompt_interactive_target()

    out_dir = Path(args.out_dir)
    include_models = not bool(args.no_models)

    if target == "jetson-bundle":
        build_jetson_bundle(out_releases_dir=out_dir, include_models=include_models)
        return 0

    build_windows_release(
        target=target,
        out_releases_dir=out_dir,
        include_models=include_models,
        make_zip=not bool(args.no_zip),
        use_current_python=bool(args.use_current_python),
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
