<#
.SYNOPSIS
    Package KLTN-ADAS into a standalone Windows x64 `--onedir` distribution (`KLTN_ADAS.exe`).
.DESCRIPTION
    Follows Section 8.1 of `DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md`:
    Uses `PyInstaller --onedir --noconsole` while keeping `configs/`, `models/exported_onnx/`,
    `models/engine_cache/`, `recordings/`, and `assets/sounds/` as external editable folders
    directly beside `KLTN_ADAS.exe` so users can edit `.yaml` profiles or update `.onnx` weights
    without rebuilding the executable.
#>
param(
    [string]$PythonExe = "python",
    [switch]$CopyOnnxModels = $true
)

$ErrorActionPreference = "Stop"
$DeployDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$AppRoot = Split-Path -Parent $DeployDir
$RepoParent = Split-Path -Parent $AppRoot
$DistRoot = Join-Path $AppRoot "dist"
$BuildRoot = Join-Path $AppRoot "build_pyinstaller"
$OutBundleDir = Join-Path $DistRoot "KLTN_ADAS"

Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "  KLTN-ADAS PyInstaller (--onedir --noconsole) Builder" -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan

& $PythonExe -c "import PyInstaller" 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "[PyInstaller] Installing pyinstaller>=6.0 into current Python environment ..." -ForegroundColor Yellow
    & $PythonExe -m pip install "pyinstaller>=6.0.0"
}

$EntryScript = Join-Path $AppRoot "main.py"
Push-Location $RepoParent
try {
    & $PythonExe -m PyInstaller `
        --noconfirm `
        --clean `
        --onedir `
        --noconsole `
        --name "KLTN_ADAS" `
        --paths $RepoParent `
        --distpath $DistRoot `
        --workpath $BuildRoot `
        --specpath $BuildRoot `
        --collect-submodules "adas_app" `
        --collect-data "adas_app.ui" `
        $EntryScript
} finally {
    Pop-Location
}

Write-Host "[Stage External Folders] Populating editable runtime folders beside KLTN_ADAS.exe ..." -ForegroundColor Green
$ExtConfigs = Join-Path $OutBundleDir "configs"
$ExtOnnx = Join-Path $OutBundleDir "models\exported_onnx"
$ExtCache = Join-Path $OutBundleDir "models\engine_cache"
$ExtRec = Join-Path $OutBundleDir "recordings"
$ExtSounds = Join-Path $OutBundleDir "assets\sounds"

New-Item -ItemType Directory -Force -Path $ExtConfigs, $ExtOnnx, $ExtCache, $ExtRec, $ExtSounds | Out-Null
Copy-Item -Recurse -Force (Join-Path $AppRoot "configs\*") $ExtConfigs

$SrcSounds = Join-Path $AppRoot "assets\sounds"
if (Test-Path $SrcSounds) {
    Copy-Item -Recurse -Force (Join-Path $SrcSounds "*") $ExtSounds -ErrorAction SilentlyContinue
}

if ($CopyOnnxModels) {
    $SrcOnnx = Join-Path $AppRoot "models\exported_onnx"
    if (Test-Path $SrcOnnx) {
        Get-ChildItem -Path $SrcOnnx -File | ForEach-Object {
            Write-Host "  -> Staging model file: $($_.Name)"
            Copy-Item -Force $_.FullName (Join-Path $ExtOnnx $_.Name)
        }
    }
}

# Create convenience launchers for Cockpit mode and Headless CLI verification
Set-Content -Encoding ASCII -Path (Join-Path $OutBundleDir "Launch_Cockpit_Fullscreen.bat") -Value "@echo off`r`nstart `"`" `"%~dp0KLTN_ADAS.exe`" --cockpit`r`n"

Write-Host ""
Write-Host "Build succeeded! Standalone distribution ready at:" -ForegroundColor Green
Write-Host "  $OutBundleDir\KLTN_ADAS.exe" -ForegroundColor White
