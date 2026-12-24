# Reproducible local Windows build

> **Candidate build procedure.** An executable produced here is not an official
> release asset until its interactive GUI has been verified, its checksum recorded in
> the release metadata and the validation gate in `docs/publication-status.md` is met.

The corrected package uses Python 3.12+ with Tkinter and the pinned runtime in
`requirements.txt`. The candidate tested on the author's machine used Windows x64,
Python 3.14.7, Pillow 12.3.0 and PyInstaller 6.22.3. To build a fresh candidate from
the repository root:

```powershell
python -m pip install -r requirements.txt
python -m pip install pyinstaller==6.22.3
powershell -ExecutionPolicy Bypass -File packaging\build_windows.ps1 -Python python
```

The script reads `mnimt.__version__`, packages `packaging/mnimt_launcher.py` as a
**one-folder** windowed executable named `MNIMT-v<version>-win64.exe`, and writes a
portable `MNIMT-v<version>-win64-portable.zip` plus its SHA-256 beside it. The
executable must stay next to its `_internal` directory; extract the whole ZIP before
launching. Intermediate files go under ignored `build/pyinstaller/`; output defaults to
ignored `dist/`. Use `-OutputDirectory` to choose another location or `-NoClean` to
reuse a cache.

**Why one-folder, not one-file:** the earlier 0.244.0-rc1 one-file attempt failed on the
owner's Windows machine with PyInstaller's dialog “Could not create temporary
directory!”. Its bootloader tried to create a `_MEI…` directory in `%TEMP%` before any
application code ran. A debug bootloader reproduced the failure in 0.1 s. The
one-folder build was verified to return `0.244.0` for `--version` and to open a
responsive Tk window titled `Mega Nour Image Measurement Tool 0.244.0`, without any
`_MEI` extraction directory. Do not restore `--onefile` without testing on a clean
Windows user profile and investigating the bootloader extraction failure.

The candidate is **not code-signed**. Windows SmartScreen/Defender may require an
explicit user decision before launch; automated agents must not bypass that prompt.
After build, verify at least: extraction of the full ZIP, startup, opening a synthetic
image, calibration, length then width, undo, export CSV and clean exit. A local
desktop launch by the author is still needed for the complete workflow; the automated
packaging check covered `--version`, window creation/title/responsiveness and clean
close.

For a final public release, archive the source at an identified commit with the
executable checksum, confirm the tagged build was manually smoke-tested, and only then
create the archival DOI deposit. The build is local to Windows; the measurement core
and its tests are platform-independent.
