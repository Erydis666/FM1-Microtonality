> Historical development documentation for 8b2/8b3. For public alpha installation, pinned dependencies and current test status see ../STUDIO.md and ../KNOWN-ISSUES.md. Historical optional installer filenames may no longer be present.

# FM1 Microtonal Keyboard Studio — Alpha 8b2

Desktop-only upgrade to the physically accepted 8b1 prototype. No firmware or SysEx protocol changes. Extract into a fresh directory, keep 8b1 and your original session files as backups. Launch Studio.bat runs `python studio.py`. The existing mido/python-rtmidi installation is still used for FM1 transfers. For optional local audio, run Install Audio Dependencies.bat or `python -m pip install numpy sounddevice` using the same Python installation. The app can launch and edit/export without either optional dependency; audio output needs an actual working PortAudio device.

## Quick start
- Periodic harmonic mode: set root harmonic, keys per period (1–128), and period ratio (e.g. 2/1, 3/1, 3/2). The root must provide enough distinct integer harmonics within the period. Start with root 127 and 19 keys/period. C4/MIDI 60 is degree zero; physical A4/MIDI 69 is 440 Hz. Evolution protects the reference degree so locking a degree keeps its absolute pitch fixed during mutations. You can manually edit other degree assignments, including duplicates and reversals. The root degree is fixed.
- The piano canvas spans MIDI 0–127, with conventional white and black key geometry, harmonic number and rounded cents relative to each tuning period, or Hz for independent mappings. Scroll or use navigation buttons. Root keys are highlighted and lock outlines indicate protected degrees/keys. Physical labels always describe MIDI key position, not actual sounding note.
- Play mode: click a key to preview a short local note. Shift-click toggles chord selection; Play selected chord plays all selected pitches (up to 24 voices, newest/highest retained if more are selected). Edit mode: click a key, enter harmonic number or Hz and Apply pitch. No device write is made by local preview or editing. Stop audio clears current preview voices. Sine, Triangle and FM bell are local synthesized approximations, not FM1 presets. Audio preview has a fixed short duration (not hold/release performance).
- Nonperiodic: Generate curve makes all 128 frequencies directly, with A4 anchored to 440 Hz, adjustable total span and interval curvature. Detach current → 128 keys preserves the current frequencies but makes each key independently editable. Imported Scala/KBM and CSV files also become independent tables based on the exact compiled FM1 pitch words. This intentionally allows further individual edits.
- Evolution: weights are preferences, not absolute constraints. A low weight relaxes a preference rather than positively rewarding its opposite. Regular degree placement means proximity to equal spacing within the chosen period, not necessarily ordinary twelve-tone keyboard harmony. The simple-ratio score uses approximate ratios and physical 3/4/7-key chord offsets across period boundaries. Novelty rewards distance from conventional 100-cent positions relative to the root. Evolution is currently for periodic harmonic modes only. Back to parent and ancestry dropdown retain branches and locks.
- Export periodic modes as SCL, arbitrary mappings as `midi,hz` CSV. Unedited SCL imports with the default mapping can be re-exported as original SCL. Imported KBM mappings and edited independent tables should be exported as CSV or session JSON. Save session preserves ancestry, locks and weights. Old 8b1 sessions can be opened; save them under a new filename if you want to keep backward compatibility (8b1 cannot read 8b2 files).
- FM1 transfers use the previous verified compiler's pitch range check and unchanged sender timing. Audition (RAM) is temporary, Save to FM1 requires explicit overwrite confirmation. Local audio preview is much faster because it sends no MIDI. The firmware does not acknowledge uploads. Verify successful reception by playing and recalling. Some short repeating scales span too many octaves across all 128 MIDI keys: the editor warns and the uploader refuses them rather than clipping or folding silently. Use a smaller period, more degrees, or detach and edit out-of-range frequencies. Local audio itself also rejects frequencies outside its preview range.

## Validation and known limitations
`python -m unittest -v` runs 20 inherited and 8 new tests (numpy needed for audio render test). Tests cover 1–128 degree generation, exact Scala-to-CSV pitch word agreement for six representative valid configurations, lock preservation, nonascending/duplicate pitches, nonperiodic tables, exact detach, range rejection, local render bounds and previous protocol tests. Linux Tk virtual-display GUI smoke test exercises 5/19-note generation, ancestry and independent mapping. Real audio output, Windows layout and physical 8b2 upload still require testing. The MIDI sender and compiler files are byte-identical to 8b1.

Not yet included: regional generators, nonperiodic evolution, arbitrary EDO generation, multiple offspring, crossbreeding, sustained preview or computer keyboard playing. No firmware update needed for future work here. Keep 8b1 as known-good baseline.

# Alpha 8b3 — Regional harmonic designer

This update supersedes 8b2 for desktop experimentation only. Firmware, MIDI sender,
Scala compiler and audio preview engine are unchanged. Keep your 8b2 installation.

## First experiment

1. Launch Studio as before. Click **Regional designer…** in the Nonperiodic row.
2. Click **Example: C2–B3 JI / C4–C6 neutral** and close the dialog.
3. Scroll to C3 and C4. Green keys use a 5-limit chromatic just-intonation scale;
   purple keys use a neutral/undecimal scale with some septimal intervals.
4. Play C3–E3–G3 and add E4, F#4 or A#4. These upper notes have ratios
   11/9, 11/8 and 7/4 relative to C4. The example uses the original C3 frequency
   as a shared reference. It changes MIDI 36–84 only (except locked keys).
5. Audition locally, then use Audition (RAM) to send the entire table if desired.
   Save to an expendable FM1 slot only after checking the sound.

## Customize regions

The inclusive first/last MIDI key fields identify a physical range; the live
summary shows their conventional note names. Reference MIDI key establishes
which key would be degree zero, even outside the range. Reference Hz can be
explicit or blank to use that key's current pitch. For a common reference across
multiple regions, reuse both reference key and explicit Hz. This is a shared
pitch anchor, not a guarantee of simple ratios between every pair of notes.
The three named templates are experimental fixed chromatic ratio sets (not
adaptive just intonation); all repeat at 2:1 within the selected region only.
Balanced harmonic series supports custom root, length and period as in 8b2.

Applying a region converts a repeating mapping into an independent 128-key
frequency table. Every pitch outside the range stays exactly unchanged; existing
periodic degree locks become locks on every corresponding physical key. Locked
keys within the region are skipped. Lock/unlock range changes the locks without
changing any pitches. Region operations create ancestry nodes. Manual pitch edits
clear the region label on that key. Colors show the most recent generated template
for each key, not immutable zone boundaries. The selection highlight can obscure
these colors. The session saves the exact mapping, labels, locks and ancestry.
Export CSV (not repeating SCL) for a lossless independent mapping.

Regional generation is deterministic; evolutionary mutation remains periodic-only.
There is no automatic transition smoothing, cross-region optimization, or region
crossbreeding yet. Extreme lengths/periods can create out-of-range frequencies:
existing upload validation still rejects those mappings. A4 is not forcibly
reanchored after a region operation. Local playback and upload are unchanged.

## Verification

`python -m unittest discover -v`: 38 tests passed (28 inherited + 10 regional).
Linux virtual-display GUI smoke test: example generation, exact untouched
ranges, FM1 word compilation, ancestry return/restore passed. Windows and
physical regional transfer remain to be tested by the user. No recovery or
firmware changes in this release.
