@echo off
setlocal
cd /d "%~dp0"
set "PY=.live-env\Scripts\python.exe"
if not exist "%PY%" goto failed
"%PY%" -m pip install -r speech.txt
if errorlevel 1 goto failed
"%PY%" ai_setup.py --only speech
if errorlevel 1 goto failed
echo Reopen Start-Live.cmd and select Whisper on/off.
pause
exit /b 0
:failed
echo Launch Start-Live.cmd once before enabling speech. See LIVE.md.
pause
exit /b 1
