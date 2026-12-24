# MNIMT 0.244.0 — English user manual

This manual describes the corrected **manual** desktop workflow. The program does not
perform automatic object detection and does not claim a validated measurement accuracy.

## 1. Starting the program

Install the package in a Python 3.12+ environment with Tkinter and Pillow:

```bash
python -m pip install -e .
python -m mnimt
```

The window title shows the version. `python -m mnimt --version` prints the version
without opening a window.

## 2. Opening and identifying an image

Choose **Open image…** and select a PNG, JPEG, TIFF or BMP file. The right panel shows
the file name, image dimensions and its SHA-256 content fingerprint. Opening a new image
starts a fresh image-scoped session: existing measurements and calibration in memory are
discarded after confirmation. Export first if needed.

The exported `Image_ID` is the file name; `Image_SHA256` is computed from the file bytes.
Use the hash, not the file name alone, to identify exactly which file was measured.

## 3. Calibrating the image

1. Click **Calibrate**.
2. Click the first endpoint of a known reference in the image.
3. Click its second endpoint.
4. Enter the real distance between those points in **millimetres**.

The calibration is positive pixels per millimetre:

```
scale_px_per_mm = reference_distance_in_pixels / known_length_in_mm
```

The status panel displays the resulting scale and the reference. Calibration belongs to
the currently loaded image; it is cleared when another image is loaded. It cannot be
changed while measurements exist. Use **Undo last** until no measurements remain if a
recalibration is necessary.

A zero, negative, non-finite or otherwise invalid value is rejected. The program never
silently reports raw pixels as millimetres.

## 4. Optional plausibility screening

Before the first measurement, optionally enter ranges in the two boxes:

- **Length range:** e.g. `25-45`
- **Width range:** e.g. `10-20`

Both values are millimetres, inclusive, and the lower bound must be below the upper
bound. Leave a box blank to declare no range for that dimension. Accepted separators are
`-`, an en/em dash, comma, colon or `to`.

The declared ranges are copied into every record of the session and lock together with
the calibration once measuring starts. An out-of-range value is flagged in the table and
the exported `Flag_Reason` explains which dimension was outside its declared range.

**Interpretation:** a plausibility flag is a screening aid only. An in-range value is
not certified accurate, and an out-of-range value is not automatically a calibration
error — it may be a real biological or material outlier. Choose and justify ranges from
independent knowledge before measuring.

## 5. Measuring

The only permitted order is **length first, then its width**:

1. Click **Measure length**, then click two distinct endpoints along the object's length.
2. The new row shows length values and is marked incomplete. **Measure length** is
   disabled and **Export** is disabled until the width is complete.
3. Click **Measure width**, then click two distinct endpoints across the same object.
4. The row is completed. Repeated measurements continue with a new length.

Pixel distance is the Euclidean distance between the two clicked points. Millimetres are
computed from the calibrated scale of the current image. Identical endpoints are rejected.
Press **Esc** at any time to cancel pending clicks without adding a record.

**Undo last** removes the most recent record. If it was complete, the previous complete
records remain valid. If it was an open length, it is removed and the pending-width
restriction is cleared. Calibration stays attached to the image until another image is
loaded.

## 6. Exporting results

Click **Export CSV…** and choose a destination. Only complete records can be exported;
an open length blocks export rather than producing a partial row. Writing is atomic: if
export fails, a pre-existing destination file remains unchanged.

The table rounds values for display only. The exported CSV uses the full-precision
floating-point values held in the immutable records plus provenance. See
[`export-format.md`](export-format.md) for the column definitions and an example of how
to read the fields.

## 7. Research use checklist

- Keep original images unchanged. Record the `Image_SHA256` from the exported rows.
- Describe the reference object, its known length, its traceability and why it lies at
  the object plane.
- Declare plausibility ranges in advance or explicitly state that none were used.
- Assess operator repeatability/blinding and independent accuracy separately; the
  software's computed values are not an uncertainty budget.
- Do not claim automatic detection, bilingual RTL interface or Excel export for this
  release; those features are not present in 0.244.0.
- Cite the exact archived version and its DOI. The Zenodo version DOI for the
  `v0.244.0-rc3` research pre-release is https://doi.org/10.5281/zenodo.25615582 ;
  concept DOI: https://doi.org/10.5281/zenodo.25615581 . The DOI records the software
  source snapshot and does not certify measurement accuracy.
