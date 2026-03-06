# Note
- The tool only supports operations such as takeoff, landing, receiving rewards, and assigning crew. Operations like purchasing flight slots, ground service vehicles, etc., are still buy manually.
- It is MANDATORY to enable the automatic aircraft parking assignment feature (Dellevery features).
- If automatic takeoff and landing are not activated, the tool will prioritize takeoff first.

# WOA BlueStack Automation - Setup & Run Guide

This guide explains how to set up the environment and run `woa_bluestack_automation.py` on Windows.

## 1) Prerequisites

Install the following first:

- Python 3.10+ (3.11 recommended)
- BlueStacks installed and running
- ADB enabled in BlueStacks (so `127.0.0.1:5555` is reachable)
- Tesseract OCR for Windows

### Tesseract requirement

This script uses `pytesseract`, which needs the **Tesseract OCR executable** installed on Windows.

1. Install Tesseract (for example from UB Mannheim builds).
2. Confirm it works from terminal:

```powershell
tesseract --version
```

If `tesseract` is not found, add its install folder to your `PATH`.

---

## 2) Create a virtual environment

Open PowerShell in this project folder:

```powershell
cd C:\Users\lechau\woa_automation
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run once:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

---

## 3) Install Python dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If you see warning `RequestsDependencyWarning: Unable to find acceptable character detection dependency`, run:

```powershell
pip install charset-normalizer
```

---

## 4) Connect BlueStacks ADB

The app defaults to this connection in the GUI:

```python
u2.connect("127.0.0.1:5555")
```

You can change this value in the **Connection** field before clicking **Start**.

Make sure ADB is available and connected:

```powershell
adb connect 127.0.0.1:5555
adb devices
```

You should see `127.0.0.1:5555` in the device list.

---

## 5) Run the script

```powershell
python woa_bluestack_automation.py
```

---

## 6) Build standalone EXE (optional)

Use the provided build script:

```powershell
.\build_exe.ps1
```

Output will be in:

- `dist\woa_bluestack_automation.exe`

Note: The exe still requires system-level tools at runtime (especially ADB and Tesseract OCR).

### Troubleshooting: `Resource assets/u2.jar not found in uiautomator2 package`

This happens when PyInstaller does not bundle `uiautomator2` package data.
Use the provided build script (already configured with `--collect-all uiautomator2`) and rebuild:

```powershell
.\build_exe.ps1
```