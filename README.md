# Microtonality for M-VAVE FM1

**v0.1.0-alpha — experimental, unofficial firmware patch and microtonal composition tools.**

Microtonality lets the FM1 play custom tuning systems standalone. Microtonal Keyboard Studio makes it possible to design, audition, evolve and combine tunings using a conventional piano keyboard.

## Features

- Scala SCL and KBM import via USB MIDI, arbitrary 128-key pitch tables, including duplicate or nonascending pitches.
- Sixteen named persistent custom slots; eight factory tuning defaults and stock 12-TET.
- Harmonic-series mode generation, periodic evolution, note locks and ancestry.
- Arbitrary periodic and nonperiodic maps; independent regional tuning, e.g. just intonation in the bass and neutral intervals in the treble.
- Local note/chord audio preview; session and frequency CSV export.

## Read before flashing

**Experimental firmware can render your device unusable. We strongly recommend m-bootloader, a verified full same-device backup and verified recovery-mode access. Actual emergency recovery has NOT been tested by this project. Bootloader installation itself carries risk.** Only one newer UC25HQ80 FM1 with m-bootloader 2.4-395e6cc and M-Flasher 0.12.1 has been physically tested. The older P25Q80 revision was emulator-tested only. Chain Edit is intentionally disabled. Do not assume compatibility with stock bootloaders, other hardware or firmware versions.

Read [installation and recovery](INSTALLATION.md) and [known limitations](KNOWN-ISSUES.md) before proceeding. No complete firmware is distributed. The patcher requires the exact official V16 FWSC obtained independently and creates a new file; it does not flash hardware.

## Quick start (Windows)

1. Install [64-bit Python 3.12.10](https://www.python.org/downloads/release/python-31210/) with pip and Tcl/Tk enabled.
2. Download and extract the release ZIP, or clone this repository.
3. For local musical exploration, double-click `Studio/Launch Studio.bat`. First launch installs dependencies in a private environment. See [Studio guide](STUDIO.md) and [Python setup](Studio/QUICKSTART.md). No modified device needed for local preview.
4. If you choose to modify hardware, follow the full installation guide, then run `Patcher/Launch Patcher.bat` and use the upstream M-Flasher workflow described there.

## Developer resources

The [FM1 V16 Reverse Engineering Compendium](research/README.md) includes addresses, storage formats, memory layout, protocol and historical findings. Current patcher and Studio source are included. Historical mixed-origin firmware source is retained privately; the exact binary patch is reproducible, but a full assembly-source build is not currently available.

## Credits and rights

Independent project; not affiliated with, endorsed by or supported by M-VAVE. All rights to the original firmware remain with their respective owners. See [third-party credits](THIRD_PARTY_NOTICES.md) and [licence scope](LICENSING.md). For rights-holder concerns, please contact the repository maintainer through GitHub. Free experimental software, without warranty.

See [verification](VERIFICATION.md) and [changelog](CHANGELOG.md). Report bugs with device revision, bootloader, application version and steps; never attach private flash backups or proprietary firmware.
