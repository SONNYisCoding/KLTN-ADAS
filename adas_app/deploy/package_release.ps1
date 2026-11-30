<#
.SYNOPSIS
    KLTN-ADAS Multi-Target Release Packager Launcher (`win-dml`, `win-rtx`, `jetson-bundle`).
.DESCRIPTION
    Invokes `package_release.py` to build one of three deployment editions:
      - `win-dml`       : Universal Windows x64 DirectX 12 `.exe` + `.zip` (GTX 950M / Intel / AMD)
      - `win-rtx`       : High-Performance Windows x64 NVIDIA RTX `.exe` + `.zip` (CUDA / TensorRT)
      - `jetson-bundle` : Clean POSIX `.tar.gz` deployment bundle for NVIDIA Jetson Orin Nano
    Omit `-Target` to open an interactive selection menu.
#>
param(
    [ValidateSet("", "win-dml", "win-rtx", "jetson-bundle")]
    [string]$Target = "",
    [string]$PythonExe = "python",
    [switch]$NoModels,
    [switch]$NoZip,
    [switch]$UseCurrentPython
)

$ErrorActionPreference = "Stop"
$DeployDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ScriptPy = Join-Path $DeployDir "package_release.py"

$CliArgs = @($ScriptPy)
if ($Target -ne "") {
    $CliArgs += @("--target", $Target)
}
if ($NoModels) {
    $CliArgs += "--no-models"
}
if ($NoZip) {
    $CliArgs += "--no-zip"
}
if ($UseCurrentPython) {
    $CliArgs += "--use-current-python"
}

& $PythonExe @CliArgs
if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}
