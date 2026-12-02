# Studio quick start

Install 64-bit Python from https://www.python.org/downloads/windows/ with pip and Tcl/Tk enabled. Add Python to PATH if offered. Python 3.12.10 is the tested Windows interpreter for the pinned dependencies.

Extract the archive into a writable folder. Double-click `Studio/Launch Studio.bat`. It creates `.venv`, installs pip if missing, upgrades pip when dependencies are absent, and installs requirements. Subsequent launches skip installation if imports work; it does not enforce pins in an existing environment. For a genuinely clean test use a new extracted folder. If pip is missing run `py -3 -m ensurepip --upgrade`. See the terminal error if setup fails. No administrator access normally required.

1. Connect the FM1 normally over USB; select its MIDI output port in Studio.
2. Generate a harmonic mode or import an SCL (optionally KBM). Use local Play mode and chord preview to explore without changing hardware.
3. Audition (RAM) uploads the current table temporarily. The firmware does not acknowledge uploads: verify by ear. Save to FM1 writes a named slot; confirm overwrite only when intended. Slots 1–8 have factory defaults; 9–16 initially empty. Custom records override factory defaults.
4. Select the saved tuning in Global page 3, K4. Save Globe to persist the selection and reboot to verify. Keep independent session or CSV backups on the computer.
5. Try Regional designer → Example: C2–B3 JI / C4–C6 neutral. This is the musical reference idea called Ancient Oracle; POWRSYN EG was the patch used for the user's improvisation. The exact private session/recording is not bundled. The example uses current C3 pitch reference and respects locks. Save your own session.

For details see Studio/README.md (historical development notes, with old installation/testing status superseded by this guide). Spectral Dorian and the 31-EDO Alien Mode examples are included. For nonperiodic maps use CSV/session export. Local preview is not an FM1 patch emulation.
