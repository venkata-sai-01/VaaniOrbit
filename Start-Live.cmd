@echo off
setlocal
cd /d "%~dp0"
echo VaaniOrbit Live - local Windows setup
echo Requires Python 3.12 with Tk and the Python launcher.
echo Setup installs dependencies into a private virtual environment.
if not exist ".live-env\Scripts\python.exe" (
    py -3.12 -m venv .live-env
    if errorlevel 1 goto failed
)
set "PY=.live-env\Scripts\python.exe"
if not exist ".live-env\ready-08" (
    "%PY%" -m pip install -r requirements.txt
    if errorlevel 1 goto failed
    "%PY%" -c "import tkinter,pyautogui,win32gui,rapidocr_onnxruntime,PIL"
    if errorlevel 1 goto failed
    echo OK>.live-env\ready-08
)
"%PY%" live.py
if errorlevel 1 goto failed
exit /b 0
:failed
echo Setup stopped. Check Python 3.12, your internet connection and LIVE.md.
pause
exit /b 1
