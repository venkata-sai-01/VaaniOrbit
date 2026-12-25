@echo off
cd /d "%~dp0"
if not exist .session-env\Scripts\python.exe goto install
if exist .ready goto launch
:install
py -3.12 session_setup.py
if errorlevel 1 goto failed
echo ready>.ready
:launch
.session-env\Scripts\python.exe orbit_session.py
if not errorlevel 1 exit /b 0
:failed
pause
exit /b 1
