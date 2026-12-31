@echo off
setlocal
set PYTHONUTF8=1
cd /d "%~dp0" || exit /b 1
if exist ".venv\Scripts\python.exe" goto deps
py -3.12 -m venv .venv || python -m venv .venv || goto fail
:deps
set "PY=.venv\Scripts\python.exe"
if exist "wheels\" (
  "%PY%" -m pip install --no-index --find-links "wheels" --only-binary=:all: --disable-pip-version-check -r requirements.txt || goto fail
) else (
  "%PY%" -m pip install --only-binary=:all: --disable-pip-version-check -r requirements.txt || goto fail
)
"%PY%" -u editor.py || goto fail
exit /b 0
:fail
echo Editor failed. See the error above. For network issues see docs/windows-offline.md.
pause
exit /b 1
