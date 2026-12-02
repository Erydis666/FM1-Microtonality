@echo off
setlocal
cd /d "%~dp0" || goto fail
if exist ".venv\Scripts\python.exe" goto ready
py -3 -c "import sys, tkinter; assert sys.version_info >= (3,10)" >nul 2>&1
if not errorlevel 1 (
    py -3 -m venv .venv || goto fail
    goto ready
)
python -c "import sys, tkinter; assert sys.version_info >= (3,10)" >nul 2>&1
if errorlevel 1 goto missing
python -m venv .venv || goto fail
:ready
set "PY=.venv\Scripts\python.exe"
"%PY%" -c "import tkinter" || goto fail
"%PY%" -m pip --version >nul 2>&1
if not errorlevel 1 goto checkdeps
"%PY%" -m ensurepip --upgrade || goto fail
:checkdeps
"%PY%" -c "import mido, rtmidi, numpy, sounddevice" >nul 2>&1
if not errorlevel 1 goto launch
echo Updating pip in the private Studio environment...
"%PY%" -m pip install --upgrade pip || goto fail
echo Installing MIDI and audio dependencies...
"%PY%" -m pip --disable-pip-version-check install -r requirements.txt || goto fail
"%PY%" -c "import mido, rtmidi, numpy, sounddevice" || goto fail
:launch
echo Starting Microtonal Keyboard Studio...
"%PY%" studio.py || goto fail
exit /b 0
:missing
echo Install Python 3.10 or newer with Tcl/Tk and pip from https://www.python.org/downloads/windows/
echo See QUICKSTART.md, then run this launcher again.
pause
exit /b 1
:fail
echo Setup or launch failed. Copy the full error above for troubleshooting.
pause
exit /b 1
