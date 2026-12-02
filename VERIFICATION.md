# Release assembly verification

Current assembly: 38 Studio unit tests passed (Linux Python 3.13.5, NumPy 2.3.5; not the pinned Windows environment). 11 patcher regression checks passed, including byte-identical archived output. No new firmware image included. Prior Windows launcher, audio, MIDI, saving and physical tuning tests were reported by the project tester. No new physical or Windows execution in this assembly. The release patcher changes only messages and default output filename. The project tester subsequently confirmed a fresh pinned installation and successful launch on Windows with Python 3.12.10. MIDI and local audio worked in the preceding setup; not separately retested in the fresh environment. Mixed-origin patch redistribution rights remain unverified; see LICENSING.md.

See test logs.
