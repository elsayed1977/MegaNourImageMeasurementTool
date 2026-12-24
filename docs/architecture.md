# Architecture of MNIMT 0.244.0

The corrected implementation separates pure calculations, stateful provenance and
presentation. It deliberately does not reuse the v0.243 Tk monolith; that file is kept
byte-exact in `legacy/v0.243/` for provenance only.

```
src/mnimt/
├── __init__.py       package version
├── core.py           pure functions and value objects; no Tk, files or globals
├── session.py        image identity, calibration, records and state invariants
├── export.py         deterministic full-precision atomic CSV writer
├── gui.py            thin Tkinter presentation; delegates all maths/state to above
└── __main__.py       argparse entry point (--version or launch GUI)
```

## core.py — pure calculations

- `two_point_distance(start, end)` computes Euclidean pixel distance after validating
  exactly two finite coordinates per point.
- `pixels_to_mm(pixels, scale_px_per_mm)` rejects negative/non-finite distance and any
  non-finite/non-positive scale. There is no pixel fallback.
- `PlausibleRange(low_mm, high_mm)` requires finite non-negative bounds with
  `high > low` and treats both endpoints as inclusive.
- `check_plausibility(value_mm, range)` returns an immutable result with `flagged` and a
  human-readable message. It is explicitly a screening heuristic.
- `PlausibilitySpec` holds optional independent length and width ranges.
- `parse_range(text)` implements the documented UI range syntax.

## session.py — one image, one protocol, immutable observations

`ImageIdentity.from_path()` streams the file through SHA-256 and records name, digest and
byte size. `Calibration` requires finite positive `px_per_mm`; a reference-derived
calibration also retains the reference pixel distance and millimetre length.

`MeasurementRecord` is frozen. It captures at the moment of the length observation:

- sequential measurement id, image identity, UTC timestamp (ISO-8601 with `Z`);
- software version and the exact calibration used;
- a copy of the declared plausibility specification;
- raw endpoint coordinates, pixel distance and calibrated length;
- optional width fields filled exactly once by `add_width()`.

`MeasurementSession` enforces the protocol in code, not merely by disabling buttons:

1. A measurement requires a loaded image and an explicit calibration.
2. Loading another image resets records, calibration and ranges. Hashing occurs before
   state replacement, so a failed load leaves the previous session intact.
3. Calibration and plausibility ranges cannot change while any records exist.
4. `add_length` is refused while the latest record lacks a width.
5. `add_width` is refused when there is no open record and completes exactly that record.
6. Zero-length endpoints are refused. `undo_last` removes only the latest record.
7. `require_complete` / export refuse any incomplete record.

`flagged` and `flag_reason` are derived from the recorded range and values. A record's
range is the one that was in force when the session began measuring.

## export.py — reproducible output

`EXPORT_COLUMNS` fixes column order and names. `measurement_to_row` converts an immutable
record to raw values without rounding. `write_csv` writes to a temporary file in the
destination directory, flushes and `fsync`s it, then replaces the destination atomically.
Incomplete input or write failure leaves any pre-existing destination untouched. Floats
are serialised with Python's round-trip representation; re-reading yields the same
binary double.

## gui.py — presentation and clicks only

The Tkinter interface stores no independent truth. Button availability reflects session
state, clicks are converted from displayed coordinates to original-image pixels using
the aspect-preserving display transform, and then call session methods. Errors from the
domain are shown to the operator. The image is displayed from a private in-memory copy;
the source file is never overwritten. Only manual two-point actions are exposed.

## Deliberate boundaries

- No automatic detection, network access, telemetry or background service.
- No Excel export or Arabic RTL interface in 0.244.0.
- No raw research data committed; tests use synthetic data generated at runtime.
- No claim of empirical accuracy; validation belongs to a separate documented study.
