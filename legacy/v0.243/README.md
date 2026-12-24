# v0.243 historical source snapshot

This directory preserves the Python source that shipped with the legacy Windows build
`ImageMeasurementToolv243.exe`. It is kept **unmodified** as the version of record for
earlier measurements and as the starting point for the corrected successor.

| Artifact | Bytes | SHA-256 |
|---|---:|---|
| `ImageMeasurementToolv243.py` (in this directory) | 124583 | `026e65bfaae417631eb925935fa8a3cef32337c2f9d2cfeb6c57d4a8a1d987d8` |
| `ImageMeasurementToolv243.exe` (desktop archive, not committed) | 119458543 | `0044086efb19752794afbd84c8d3fe578842a47836b405778180885abb9a9b94` |

The executable is intentionally not stored in Git. It is an original PyInstaller
Windows build; the source above matches the shipped file and is not the new package in
`src/mnimt`.

## Status of this snapshot

This is **legacy code with known defects**, archived for provenance. It is not what the
`mnimt` console entry point runs. The principal findings from static review are:

- automatic detection calls undefined methods and a mode reset makes its trigger
  unreachable;
- `MeasurementManager.clear_measurements` uses undefined state/methods;
- the scale factor is session-level, defaults to 1.0 in pixels, and is not reset per
  image;
- direct scale entry accepts non-positive values and the calculation paths silently
  fall back to pixels;
- exported pixel/calibrated values come from rounded table text;
- measurements lack image hashes, timestamps, software version, plausibility flags and
  durable logs.

The raw file here is deliberately byte-for-byte identical to the shipped source; do not
edit it to fix those defects. The corrected, tested implementation lives under
`src/mnimt`. The MIT licence confirmed by the copyright holder covers this baseline.
