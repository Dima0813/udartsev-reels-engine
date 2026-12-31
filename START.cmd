@echo off
setlocal
set PYTHONUTF8=1
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" goto deps
py -3.12 -m venv .venv || python -m venv .venv || goto fail
:deps
if exist "wheels\" (
  ".venv\Scripts\python.exe" -m pip install --no-index --find-links "wheels" --disable-pip-version-check -r requirements.txt || goto fail
) else (
  ".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -r requirements.txt || goto fail
)
".venv\Scripts\python.exe" render.py demo.json reel.mp4 || goto fail
start "" "reel.mp4"
exit /b 0
:fail
echo Render failed. Check Python 3.12 and the error above.
pause
exit /b 1
