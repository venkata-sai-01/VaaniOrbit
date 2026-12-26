@echo off
setlocal
cd /d "%~dp0"
if exist .vaaniqora-ready if exist .session-env\Scripts\python.exe goto run
py -3.12 session_setup.py --full
if errorlevel 1 goto end
echo ready>.vaaniqora-ready
:run
.session-env\Scripts\python.exe vaaniqora.py
:end
pause
