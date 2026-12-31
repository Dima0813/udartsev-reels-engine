@echo off
setlocal
set PYTHONUTF8=1
cd /d "%~dp0" || exit /b 1
echo Installing optional free Russian Piper voice. Internet required once.
if not exist ".voicevenv\Scripts\python.exe" (
  py -3.12 -m venv .voicevenv || goto fail
)
set "PY=%CD%\.voicevenv\Scripts\python.exe"
if exist "voice-wheels\" (
  "%PY%" -m pip install --no-index --find-links voice-wheels piper-tts==1.9.3 onnxruntime==1.26.0 || goto fail
) else (
  "%PY%" -m pip install --only-binary=:all: piper-tts==1.9.3 onnxruntime==1.26.0 || goto fail
)
if not exist voices mkdir voices
"%PY%" -m piper_tts.download_voices --download-dir voices ru_RU-dmitri-medium || goto fail
echo Piper is ready. Open START_EDITOR.cmd and choose Piper.
pause
exit /b 0
:fail
echo Installation failed. See the error above. Core editor still works.
pause
exit /b 1
