@echo off
setlocal
cd /d "%~dp0"
if not exist ".live-env\Scripts\python.exe" (
    echo Run Start-Live.cmd first.
    pause
    exit /b 1
)
echo Installing local voice support. First use downloads model weights.
".live-env\Scripts\python.exe" -m pip install "sounddevice>=0.5,<1" "faster-whisper>=1.1,<2"
if errorlevel 1 (
    echo Installation failed.
    pause
    exit /b 1
)
echo Restart Live and select Whisper on/off.
pause
