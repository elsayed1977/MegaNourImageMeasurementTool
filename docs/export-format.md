# CSV export format — MNIMT 0.244.0

`write_csv` writes UTF-8, comma-separated text with a header row and one row per complete
measurement. Column order is fixed by `mnimt.export.EXPORT_COLUMNS`. Blank optional
fields are empty strings. Booleans in `Flagged` are lowercase `true`/`false`.

| Column | Type | Meaning |
|---|---|---|
| `Measurement_ID` | integer | Sequential identifier within the current image session |
| `Image_ID` | text | Source file name only (not a filesystem path) |
| `Image_SHA256` | 64 hex chars | SHA-256 of the source file bytes at load time |
| `Image_Bytes` | integer | Source file size in bytes |
| `Timestamp_UTC` | ISO-8601 UTC text | When the length observation created the record, e.g. `2026-12-24T18:00:00Z` |
| `Software_Version` | text | Version of MNIMT that created the record |
| `Scale_px_per_mm` | float | Positive pixels per millimetre applied to this record |
| `Calibration_Reference_px` | float or blank | Clicked distance between calibration endpoints, in pixels |
| `Calibration_Reference_mm` | float or blank | User-entered true reference length in millimetres |
| `Length_Start_X`, `Length_Start_Y` | float | Original-image pixel coordinates of length start |
| `Length_End_X`, `Length_End_Y` | float | Original-image pixel coordinates of length end |
| `Length_px` | float | Euclidean pixel distance between length endpoints |
| `Length_mm` | float | `Length_px / Scale_px_per_mm`, full precision |
| `Width_Start_X`, `Width_Start_Y` | float | Original-image pixel coordinates of width start |
| `Width_End_X`, `Width_End_Y` | float | Original-image pixel coordinates of width end |
| `Width_px` | float | Euclidean pixel distance between width endpoints |
| `Width_mm` | float | `Width_px / Scale_px_per_mm`, full precision |
| `Length_Plausible_Range_mm` | text or blank | Declared inclusive interval, e.g. `25-45`; blank means none declared |
| `Width_Plausible_Range_mm` | text or blank | Declared inclusive interval; blank means none declared |
| `Flagged` | `true`/`false` | `true` if a declared range was exceeded by a derived dimension |
| `Flag_Reason` | text or blank | Which dimension and value fell outside which declared range |

## Important semantics

- Values are written from the model's floats, not from rounded values displayed in the
  GUI table. Python's shortest round-trip float representation is used; reading it back
  as a binary double recovers the same value.
- `Flagged=true` is a **screening flag only**. `Flagged=false` does not prove accuracy.
  A flag can arise from miscalibration, data entry error, wrong range or genuine outlier.
- The record's calibration and range were fixed for the image session before the first
  measurement. Loading another image starts a new session with new provenance.
- Coordinates are in original source-image pixels. They are not display-window pixels.
- Export requires every record to have a width. An open length triggers
  `IncompleteMeasurementError`; no partial CSV is produced or silently truncated.
- Output is written atomically. If export fails, an existing output file is preserved.

## Example

For a 100 px reference entered as 20 mm, the scale is 5 px/mm. A length measuring
155.8 px is exported as `Length_px=155.8` and full-precision `Length_mm=31.16` (with the
binary floating representation as serialised by Python). A width of 60 px is 12.0 mm.
Such synthetic values are test data only and are not empirical research results.
