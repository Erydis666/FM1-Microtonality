# Known limitations
- Chain Edit intentionally disabled due to native heap allocation failure; ordinary sequencer features tested in emulator, not comprehensively on hardware.
- Bohlen–Pierce factory preset spreads 13 degrees over 19 keys and includes repeated pitches by design. Not a conventional 13-key EDT mapping.
- Pitch bend uses chromatic cent displacement; no custom cent range or aftertouch CC remapping added.
- Direct SysEx/UI selection synchronization not comprehensively verified. No upload acknowledgement; verify sound and recall.
- Physical recovery, interrupted writes, long-term stability, older flash revision and exhaustive physical cache/VM behavior untested. Exact physical post-install readback not supplied.
- Harmonic scoring is heuristic, evolution periodic only, no automatic cross-region optimization. Preview uses short synthetic sounds. All 128 pitches must pass firmware bounds; no silent folding.
- Windows setup validated on one PC, including a fresh pinned installation and launch with Python 3.12.10. MIDI and audio worked in the prior setup; not separately retested in the newest pinned environment.
- Historical firmware build chain has missing 7f2/7g1/7g2 sources; exact binary patch reproduction works.
