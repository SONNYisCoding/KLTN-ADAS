<#
.SYNOPSIS
    Package KLTN-ADAS into a standalone Windows x64 `--onedir` distribution (`KLTN_ADAS.exe`).
.DESCRIPTION
    Supports explicit edition selection (`-Edition auto|win-dml|win-rtx`):
      - `auto`    : Auto-detects NVIDIA RTX (`SM >= 7.5` -> `win-rtx`) vs DirectX 12 (`win-dml`).
      - `win-dml` : Bundles `onnxruntime-directml` (GTX 950M / Intel / AMD universal Windows build).
      - `win-rtx` : Bundles `onnxruntime-gpu` (NVIDIA RTX high-performance CUDA/TensorRT build).
    Delegates to `package_release.py` so `configs/`, `docs/`, `models/exported_onnx/`,
    `models/engine_cache/`, and `recordings/` remain external beside `KLTN_ADAS.exe`.
#>
param(
    [ValidateSet("auto", "win-dml", "win-rtx")]
    [string]$Edition = "auto",
    [string]$PythonExe = "python",
    [bool]$CopyOnnxModels = $true,
    [switch]$CreateZip,
    [switch]$UseCurrentPython
)

$ErrorActionPreference = "Stop"
$DeployDir = Split-Path -Parent $MyInvocation.MyCommand.Path

function Resolve-WindowsEdition {
    param([string]$Req)
    if ($Req -ne "auto") {
        return $Req
    }
    $smi = Get-Command "nvidia-smi" -ErrorAction SilentlyContinue
    if ($null -ne $smi) {
        try {
            $raw = & nvidia-smi --query-gpu=compute_cap --format=csv,noheader 2>$null | Select-Object -First 1
            $cc = 0.0
            if ($raw -and [double]::TryParse($raw.Trim(), [System.Globalization.CultureInfo]::InvariantCulture, [ref]$cc)) {
                if ($cc -ge 7.5) {
                    Write-Host "[Auto Edition] NVIDIA GPU Compute Capability $cc >= 7.5 -> 'win-rtx'" -ForegroundColor Green
                    return "win-rtx"
                }
            }
        } catch {}
    }
    Write-Host "[Auto Edition] Selecting universal DirectX 12 edition -> 'win-dml'" -ForegroundColor Yellow
    return "win-dml"
}

$ResolvedTarget = Resolve-WindowsEdition -Req $Edition
$PackagerPy = Join-Path $DeployDir "package_release.py"

$PyArgs = @($PackagerPy, "--target", $ResolvedTarget)
if (-not $CopyOnnxModels) {
    $PyArgs += "--no-models"
}
if (-not $CreateZip) {
    $PyArgs += "--no-zip"
}
if ($UseCurrentPython) {
    $PyArgs += "--use-current-python"
}

& $PythonExe @PyArgs
if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}
