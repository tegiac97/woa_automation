$ErrorActionPreference = "Stop"

Write-Host "[1/5] Move to script directory"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ScriptDir

Write-Host "[2/5] Create virtual environment if missing"
if (-not (Test-Path ".venv\Scripts\python.exe")) {
    python -m venv .venv
}

$PythonExe = Join-Path $ScriptDir ".venv\Scripts\python.exe"

Write-Host "[3/5] Install/upgrade build dependencies"
& $PythonExe -m pip install --upgrade pip
& $PythonExe -m pip install -r requirements.txt

Write-Host "[4/5] Build standalone exe with PyInstaller"
& $PythonExe -m PyInstaller `
    --noconfirm `
    --clean `
    --onefile `
    --name woa_bluestack_automation `
    --collect-all uiautomator2 `
    --collect-all adbutils `
    --add-data "icons;icons" `
    woa_bluestack_automation.py

Write-Host "[5/5] Done"
Write-Host "EXE: dist\woa_bluestack_automation.exe"
