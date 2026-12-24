MNIMT 0.244.0 — PORTABLE WINDOWS BUNDLE
======================================

IMPORTANT: Extract the ENTIRE ZIP first. Do not run the .exe directly from inside
the ZIP. The executable needs the _internal folder that sits beside it.

This is a draft validation candidate, not an independently validated release and
not a DOI-archived version.

How to start
1. Right-click the downloaded ZIP -> Extract All -> choose a local folder.
2. Open that folder and run MNIMT-v0.244.0-win64.exe.
3. This build is unsigned; Windows SmartScreen may ask for your decision. Only run it
   if you accept that decision. No administrator rights or Python installation are
   required.
4. Generate a synthetic test image (optional):
     python examples/make_synthetic_image.py synthetic_ruler.png
   Then in MNIMT: Open image -> Calibrate (100 px = 20 mm) -> Length -> Width ->
   Undo once and repeat -> Export CSV -> close.

If it does not start
- Make sure you extracted all files and did not move only the .exe.
- Report the exact dialog text and whether the window title appeared. Do not bypass
  security warnings or disable antivirus.

Checksum
Verify the downloaded portable ZIP against the .sha256 asset published with the
release. The extracted executable's own SHA-256 is in SHA256SUMS.txt beside it.

Licence: MIT. No raw research data are included. No empirical accuracy or
repeatability claim is made by this candidate.
