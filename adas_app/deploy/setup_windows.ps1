<#
.SYNOPSIS
    KLTN-ADAS Smart Hardware-Aware Bootstrapper for Windows 10/11 (x64).
.DESCRIPTION
    Automatically detects the host GPU architecture on Windows:
      - NVIDIA Turing / Ampere / Ada / Blackwell (Compute Capability >= 7.5, e.g. RTX series)
        -> Installs `requirements_win_nvidia.txt` (`onnxruntime-gpu` CUDA/TRT).
      - Older NVIDIA Maxwell/Pascal (e.g. GTX 950M, Compute Capability < 7.5) or Intel/AMD DirectX 12 GPU
        -> Installs `requirements_win_igpu.txt` (`onnxruntime-directml` DirectX 12 + CPU fallback).
    Creates an isolated `.venv` inside `adas_app/.venv` and verifies ONNX SHA-256 checksums if present.
#>
param(
    [ValidateSet("auto", "nvidia", "igpu")]
    [string]$Profile = "auto",
    [string]$PythonExe = "python",
    [string]$VenvName = ".venv",
    [bool]$CreateDesktopShortcuts = $true
)

$ErrorActionPreference = "Stop"
$DeployDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$AppRoot = Split-Path -Parent $DeployDir
$RepoParent = Split-Path -Parent $AppRoot
$VenvDir = Join-Path $AppRoot $VenvName

Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "  KLTN-ADAS Windows x64 Environment Setup (Self-Contained App Root)" -ForegroundColor Cyan
Write-Host "  AppRoot : $AppRoot" -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan

function Resolve-HardwareProfile {
    param([string]$Requested)
    if ($Requested -ne "auto") {
        return $Requested
    }
    $smi = Get-Command "nvidia-smi" -ErrorAction SilentlyContinue
    if ($null -ne $smi) {
        try {
            $raw = & nvidia-smi --query-gpu=name,compute_cap --format=csv,noheader 2>$null | Select-Object -First 1
            if ($raw) {
                $parts = $raw.Split(",")
                $gpuName = $parts[0].Trim()
                $ccText = if ($parts.Length -ge 2) { $parts[1].Trim() } else { "0.0" }
                $ccVal = 0.0
                [void][double]::TryParse($ccText, [System.Globalization.CultureInfo]::InvariantCulture, [ref]$ccVal)
                Write-Host "[GPU Probe] Detected NVIDIA GPU: '$gpuName' (Compute Capability $ccVal)" -ForegroundColor Green
                if ($ccVal -ge 7.5) {
                    Write-Host "[GPU Probe] Compute Capability >= 7.5 (RTX class) -> Selecting 'nvidia' profile (onnxruntime-gpu)." -ForegroundColor Green
                    return "nvidia"
                } else {
                    Write-Host "[GPU Probe] Compute Capability < 7.5 (Maxwell/Pascal e.g. GTX 950M) -> Selecting 'igpu' profile (onnxruntime-directml DirectX 12)." -ForegroundColor Yellow
                    return "igpu"
                }
            }
        } catch {
            Write-Host "[GPU Probe] nvidia-smi query failed, falling back to DirectML profile." -ForegroundColor Yellow
        }
    }
    Write-Host "[GPU Probe] No RTX-class CUDA GPU detected -> Selecting 'igpu' profile (DirectX 12 DirectML + CPU)." -ForegroundColor Yellow
    return "igpu"
}

$SelectedProfile = Resolve-HardwareProfile -Requested $Profile
$ReqFile = if ($SelectedProfile -eq "nvidia") {
    Join-Path $DeployDir "requirements_win_nvidia.txt"
} else {
    Join-Path $DeployDir "requirements_win_igpu.txt"
}

if (-not (Test-Path $VenvDir)) {
    Write-Host "[1/4] Creating virtual environment at $VenvDir ..."
    & $PythonExe -m venv $VenvDir
} else {
    Write-Host "[1/4] Reusing existing virtual environment at $VenvDir ..."
}

$VenvPy = Join-Path $VenvDir "Scripts\python.exe"
Write-Host "[2/4] Upgrading pip, setuptools, wheel ..."
& $VenvPy -m pip install --upgrade pip setuptools wheel

# Prevent provider clash if switching between DirectML and CUDA in an existing venv
if ($SelectedProfile -eq "nvidia") {
    & $VenvPy -m pip uninstall -y onnxruntime onnxruntime-directml 2>$null | Out-Null
} else {
    & $VenvPy -m pip uninstall -y onnxruntime onnxruntime-gpu 2>$null | Out-Null
}

Write-Host "[3/4] Installing dependencies from $(Split-Path -Leaf $ReqFile) ..."
& $VenvPy -m pip install -r $ReqFile

Write-Host "[4/4] Verifying hardware backend & ONNX SHA-256 integrity ..."
Push-Location $RepoParent
try {
    & $VenvPy -c "import adas_app; from adas_app.inference.trt_engine_builder import detect_host_hardware_profile; from adas_app.inference.onnx_exporter import verify_onnx_sha256sums; print('[Hardware Profile]', detect_host_hardware_profile()); sums = adas_app.ONNX_DIR / 'SHA256SUMS.txt'; print('[ONNX SHA256 Verified]', verify_onnx_sha256sums(sums) if sums.is_file() else 'No SHA256SUMS.txt staged yet')"
} finally {
    Pop-Location
}

if ($CreateDesktopShortcuts) {
    try {
        $VenvPyw = Join-Path $VenvDir "Scripts\pythonw.exe"
        $RunnerExe = if (Test-Path $VenvPyw) { $VenvPyw } else { $VenvPy }
        $DesktopDir = [Environment]::GetFolderPath("Desktop")
        if ($DesktopDir -and (Test-Path $DesktopDir)) {
            $Wsh = New-Object -ComObject WScript.Shell
            $S1 = $Wsh.CreateShortcut((Join-Path $DesktopDir "KLTN-ADAS.lnk"))
            $S1.TargetPath = $RunnerExe
            $S1.Arguments = "-m adas_app.main"
            $S1.WorkingDirectory = $RepoParent
            $S1.Description = "KLTN-ADAS Real-Time Vision Collision & Lane Warning"
            $S1.Save()

            $S2 = $Wsh.CreateShortcut((Join-Path $DesktopDir "KLTN-ADAS Cockpit.lnk"))
            $S2.TargetPath = $RunnerExe
            $S2.Arguments = "-m adas_app.main --cockpit"
            $S2.WorkingDirectory = $RepoParent
            $S2.Description = "KLTN-ADAS In-Vehicle Fullscreen Cockpit Mode"
            $S2.Save()
            Write-Host "[Desktop Shortcuts] Created 'KLTN-ADAS' & 'KLTN-ADAS Cockpit' on Desktop." -ForegroundColor Green
        }
    } catch {
        Write-Host "[Desktop Shortcuts] Skipped shortcut creation ($($_.Exception.Message))." -ForegroundColor Yellow
    }
}

Write-Host ""
Write-Host "Setup complete! Launch GUI with:" -ForegroundColor Green
Write-Host "  `"$VenvPy`" `"$AppRoot\main.py`"" -ForegroundColor White
Write-Host "Or launch In-Vehicle Cockpit mode with:" -ForegroundColor Green
Write-Host "  `"$VenvPy`" `"$AppRoot\main.py`" --cockpit" -ForegroundColor White
