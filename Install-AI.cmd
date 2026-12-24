@echo off
setlocal
cd /d "%~dp0"
echo VaaniOrbit Live 0.9.1 - Windows 11 x64
echo First run downloads several GB. Review any Windows installer prompts.
set "PY=.live-env\Scripts\python.exe"
set "BASE=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
if exist "%PY%" goto deps
py -3.12 -m venv .live-env
if exist "%PY%" goto deps
if exist "%BASE%" goto create
winget install --exact --id Python.Python.3.12 --scope user --source winget
if errorlevel 1 goto failed
:create
"%BASE%" -m venv .live-env
if errorlevel 1 goto failed
:deps
"%PY%" -m pip install -r requirements.txt -r speech.txt
if errorlevel 1 goto failed
"%PY%" -c "import tkinter,pyautogui,win32gui,rapidocr_onnxruntime,PIL,sounddevice"
if errorlevel 1 goto failed
echo OK>.live-env\ready-09
if exist "%LOCALAPPDATA%\Programs\Ollama\ollama.exe" goto check
where ollama.exe >nul 2>nul
if not errorlevel 1 goto check
winget install --exact --id Ollama.Ollama --source winget
if errorlevel 1 goto failed
:check
"%PY%" ai_setup.py
if errorlevel 1 goto failed
call Start-Live.cmd
exit /b %errorlevel%
:failed
echo Setup incomplete. Review the error above and LIVE.md. Retry Install-AI.cmd.
echo For typed commands only with Python installed use Start-Live.cmd.
pause
exit /b 1
