@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set PYTHONUTF8=1
echo Checking Reels Engine. Please wait for PASS or FAIL...
call :check >CHECK.txt 2>&1
if errorlevel 1 goto failed
type CHECK.txt
if /I "%~1"=="--ci" exit /b 0
start "" "check-demo.mp4"
pause
exit /b 0
:check
if exist ".venv\Scripts\python.exe" goto ready
py -3.12 -m venv .venv && goto ready
python -m venv .venv || exit /b 1
:ready
set "PY=.venv\Scripts\python.exe"
"%PY%" -m pip install --only-binary=:all: --disable-pip-version-check -r requirements.txt || exit /b 1
"%PY%" -m unittest -v || exit /b 1
"%PY%" -u check_engine.py || exit /b 1
exit /b 0
:failed
echo FAIL - see CHECK.txt. If Python is missing install Python 3.12 x64.>>CHECK.txt
type CHECK.txt
if /I not "%~1"=="--ci" pause
exit /b 1
