# Installation and recovery — read before flashing

## Compatibility and risk
Microtonality is experimental. It can render a device unusable. One M-VAVE FM1 with UC25HQ80 (B36014), 1 MiB flash, m-bootloader 2.4-395e6cc and M-Flasher 0.12.1 was physically tested. P25Q80 (856014) was emulator-tested only. Other models, firmware versions and stock bootloader installations are outside the tested configuration. Do not assume compatibility with rebrands.

**We strongly recommend m-bootloader before installing Microtonality.** Read the upstream documentation and chip-specific warnings first. Installing a bootloader is itself risky; do not install blindly or upgrade a working bootloader merely to match our version. The project verified REC download access, PLAY recovery menu and two identical full flash reads, but never performed emergency restoration. Recovery is not guaranteed. If you cannot establish recovery access, stop.

Upstream: https://github.com/jvitkauskas/m-bootloader ; https://github.com/jvitkauskas/m-flasher ; https://github.com/jvitkauskas/m-flasher/blob/main/docs/usage.md . Use instructions applicable to your exact version. Historical release warnings about UC25HQ80 should not be ignored; one successful device is not general certification.

## Prepare
1. Obtain your own exact official V16 FWSC from a legitimate source. SHA256: `d017fb65e70aca97ee29d944470c3515a74581df5c0576bf70de917c7b2b61d5`. Other V16 packages may differ; the patcher rejects them.
2. Install 64-bit Windows Python with Tcl/Tk and pip. See https://www.python.org/downloads/windows/ . Python 3.12.10 is the tested Windows interpreter; use it for the pinned Studio dependencies. Patcher requires Python 3.10+ and no pip packages.
3. Extract the whole archive. Run `Patcher/Launch Patcher.bat`, choose original FWSC, choose a new output file. Expected SHA256 `813e18815969bfc8d843ade6410a7b57d99885590b4b5a42847038374e2553ec`. Never force an input or output hash mismatch. Existing files are protected even if the OS file dialog offers overwrite.
4. Before bootloader or application changes, use M-Flasher to create a complete same-device raw 1 MiB backup and retain its metadata. Store copies separately. With the tested recovery-equipped device, power-on REC enters download mode and power-on PLAY enters recovery menu. Follow upstream for your version. Confirm both, and make two independent full reads without booting between them. Compare SHA256 and bytes. Never use another unit's backup.
5. Review the restore preview without writing. It is not a successful restoration test. Preserve the known-good backup with the bootloader you intend to retain.

## Controlled installation
For a device with exact stock V16 application and tested bootloader configuration, use M-Flasher's application firmware install workflow, preserving the bootloader. Do not use a bootloader install command or M-UPGRADE for this operation. Enable backup and verification. Review the proposed changes before committing. Against exact V16 the expected changed physical sectors are 04000, 09000, 13000, 14000, 1B000, 24000, 29000, 48000, 95000, A8000 (hexadecimal). No changes to boot area 00000–03FFF or native storage beyond A8FFF should be planned. If the preview differs, stop; do not force writes. Use stable USB/power; do not disconnect during writing. If M-Flasher reports identical firmware, do not force reinstall.

Where supported, capture a full readback in download mode before first application boot. `python readback.py STOCK.fwsc TARGET.fwsc BEFORE.bin AFTER.bin --mode install` from Patcher checks exact expected bytes. BEFORE must be same-device stock application backup. Ordinary startup may change native data, so post-boot differences require investigation rather than automatic erasure. `python audit.py STOCK.fwsc TARGET.fwsc --backup BEFORE.bin` is a read-only preflight. Neither tool touches hardware.

Boot normally with low volume. Test 12-TET first, then Global page 3 K4 Tuning. Select a factory tuning and play. Save Globe and reboot to test persistence. See STUDIO.md for uploads. If any boot, CRC, flash verification, or unexpected storage issue occurs, stop.

## Recovery (proposed, not tested here)
If the modified application fails, do not choose Boot anyway on CRC failure or blindly erase sectors. Enter the documented download mode if accessible, use M-Flasher's same-device backup restore workflow, review the plan, and verify a full readback before reboot. `readback.py ... --mode restore` checks equality against a known-good stock-application backup; it does not perform restoration. If download mode is unavailable or any check fails, stop and consult upstream recovery documentation. Do not experiment with arbitrary bootloader writes. Actual recovery and interrupted-write safety remain unverified.
