# Windows quick start

1. Install 64-bit Python 3.12.10 from https://www.python.org/downloads/release/python-31210/. Keep pip and Tcl/Tk enabled and select Add Python to PATH if offered.
2. Extract the entire Studio ZIP to a writable folder, not Program Files.
3. Double-click **Launch Studio.bat**. On the first run it creates a private `.venv` and upgrades pip when dependencies are missing and installs MIDI and audio dependencies. Internet access is required for installation. Later launches skip installation if imports succeed.
4. Connect your FM1 in normal operating mode and select its MIDI output in Studio. Local editing and preview do not require modified hardware. Uploading custom tunings requires compatible FM1 Microtonal firmware.

## If pip is missing
Open PowerShell and run `py -3 -m pip --version`. If pip is missing, run `py -3 -m ensurepip --upgrade`. If `py` is not available, use `python` instead. If Python itself or Tk is missing, install or repair Python using the official installer. Do not download random pip installers.

## Manual setup / troubleshooting
In the extracted Studio folder, run:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe studio.py
```

If setup fails, retain the error text. If the private environment is damaged, close Studio, rename `.venv` to `.venv-old` and rerun the launcher. Session files outside that folder are unaffected. No administrator access is needed for the app's dependency installation. The launcher does not flash firmware.

Dependencies are pinned to the tester’s reported working Windows environment. The project tester confirmed fresh installation and launch with the pinned set on Windows, Python 3.12.10. Existing environments skip installation if imports succeed.
