"""Offline file picker for the unchanged Beta 2c patcher."""
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox
import patcher


def main():
    root = tk.Tk()
    root.withdraw()
    try:
        src = filedialog.askopenfilename(parent=root, title='Select your original official V16 firmware', filetypes=[('FWSC firmware', '*.fwsc'), ('All files', '*')])
        if not src:
            return 0
        dst = filedialog.asksaveasfilename(parent=root, title='Save patched Microtonality firmware (new file only)', initialdir=str(Path(src).parent), initialfile='Microtonality-v0.1.0-alpha.fwsc', defaultextension='.fwsc', filetypes=[('FWSC firmware', '*.fwsc')])
        if not dst:
            return 0
        if Path(dst).exists() or Path(dst).is_symlink():
            messagebox.showerror('Output exists', 'Choose a new filename. Existing files are never overwritten.', parent=root)
            return 1
        if not messagebox.askokcancel('Experimental firmware', 'This only creates a patched file; it does not flash your device.\n\nExperimental alpha: m-bootloader is strongly recommended. Actual emergency recovery is untested. Read the installation and recovery instructions before flashing.\n\nCreate the patched file?', parent=root):
            return 0
        status = patcher.main([src, '-o', dst])
        if status:
            messagebox.showerror('Patching failed', 'See the terminal for the exact error. Do not use any incomplete output.', parent=root)
        else:
            messagebox.showinfo('Verified patch created', f'{dst}\n\nSHA256: {patcher.TARGET}\n\nNo hardware has been accessed. This is the exact experimental build tested on one physical FM1. Recovery is untested.', parent=root)
        return status
    finally:
        root.destroy()


if __name__ == '__main__':
    raise SystemExit(main())
