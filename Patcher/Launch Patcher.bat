@echo off
setlocal DisableDelayedExpansion
cd /d "%~dp0" || goto fail
py -3 -c "import sys, tkinter; assert sys.version_info >= (3,10)" >nul 2>&1
if not errorlevel 1 goto usepy
python -c "import sys, tkinter; assert sys.version_info >= (3,10)" >nul 2>&1
if errorlevel 1 goto missing
python launch_patcher.py
if errorlevel 1 goto fail
exit /b 0
:usepy
py -3 launch_patcher.py
if errorlevel 1 goto fail
exit /b 0
:missing
echo Install Python 3.10 or newer with Tcl/Tk enabled from python.org.
echo No pip packages are needed for this patcher.
pause
exit /b 1
:fail
echo Patcher failed. Read the error above. Do not flash incomplete output.
pause
exit /b 1
