# Mega Nour Image Measurement Tool (MNIMT) 0.244.0

**Offline manual two-point measurement with per-image calibration, recorded provenance
and optional plausibility flags — for agricultural, materials and other image-based
research.**

> **Release status (25 December 2026):** `v0.244.0-rc3` is a **public pre-release
> validation candidate** on [GitHub Releases](https://github.com/elsayed1977/MegaNourImageMeasurementTool/releases/tag/v0.244.0-rc3)
> and is **archived by Zenodo**. The version-specific DOI is
> [**10.5281/zenodo.25615582**](https://doi.org/10.5281/zenodo.25615582); the concept DOI
> for all versions is [10.5281/zenodo.25615581](https://doi.org/10.5281/zenodo.25615581).
> Zenodo archives the repository source snapshot; the attached Windows portable ZIP and
> Python distributions remain available on the GitHub release. The supported binary is
> a one-folder ZIP: extract the entire archive before running. Independent physical
> accuracy/repeatability validation has **not** been done; this archival DOI is not a
> claim of validated accuracy. The original v0.243 desktop baseline is preserved
> separately under [`legacy/v0.243/`](legacy/v0.243/README.md) with its original SHA-256
> hash.

---

## What changed from v0.243?

Version 0.244.0 is a clean, tested successor built around the manual workflow. It does
not carry forward the broken automatic-detection controls or the legacy monolith.

| Area | Corrected behaviour in 0.244.0 |
|---|---|
| Calibration | Stored per loaded image; opening another image clears measurements, calibration and ranges. Measurement is blocked until the image is calibrated. |
| Invalid scales | Zero, negative, NaN or infinite scales raise a clear error. There is no silent fallback to pixel values under a physical-unit heading. |
| Workflow order | A length opens exactly one record; that record must be completed by one width before another length can begin. Undo removes the last record cleanly. |
| Changing calibration or screening ranges | Locked while measurements exist, so one export cannot silently mix protocols. Undo existing records first. |
| Export precision | CSV is written from the in-memory double-precision values, not rounded table text. |
| Export safety | Incomplete records are refused. Writing is atomic: a failed export does not overwrite an earlier complete file. |
| Provenance | Every row records image name and byte size, **SHA-256**, UTC timestamp, software version, calibration reference and raw coordinates. |
| Plausibility | Optional dimension-specific ranges flag out-of-range lengths/widths and give a reason. A flag is a screening aid, not proof of accuracy. |
| Automatic detection | Not included. This release is explicitly manual-only. |

The complete historical source remains unchanged in the legacy directory; the corrected
implementation lives in [`src/mnimt/`](src/mnimt/).

---

## Install and run from source

Requires **Python 3.12 or newer** with Tkinter and Pillow. The runtime is Windows
desktop-oriented, but the tested core is platform-independent.

```bash
git clone https://github.com/elsayed1977/MegaNourImageMeasurementTool.git
cd MegaNourImageMeasurementTool
python -m venv .venv
# Windows:
.venv\Scripts\activate
python -m pip install -e .
python -m mnimt
```

Check the version without opening the interface:

```bash
python -m mnimt --version
# 0.244.0
```

No official pre-built executable is currently published. Build instructions will be
provided with the tested release artifact; do not rename an ad-hoc build as the official
release.

---

## Manual workflow

1. **Open image…** — PNG, JPEG, TIFF or BMP. A fresh image-scoped session starts and the
   SHA-256 is computed from the source file bytes.
2. **Calibrate** — click two distinct endpoints on a known reference, then enter its
   real length in millimetres. The scale in px/mm is attached to that image's records.
3. **(Optional) plausibility ranges** — enter e.g. length `25-45` and/or width `10-20`
   before the first measurement. Blank means no range declared. Ranges lock once
   measuring begins.
4. **Measure length** — click two endpoints along the object's length. The row remains
   incomplete until its width is entered.
5. **Measure width** — click two endpoints across the same object. The row is completed;
   any out-of-range dimension flags the record and records the reason.
6. **Export CSV…** — writes only complete rows, with full precision and provenance.
   Press **Esc** to cancel pending clicks; **Undo last** removes the most recent record.

The GUI table rounds values for readability only. The CSV is the authoritative
full-precision export.

---

## What the exported CSV contains

See [`docs/export-format.md`](docs/export-format.md) for the complete data dictionary.
The columns cover:

- **Record identity:** `Measurement_ID`, `Image_ID`, `Image_SHA256`, `Image_Bytes`,
  `Timestamp_UTC`, `Software_Version`.
- **Calibration:** `Scale_px_per_mm`, `Calibration_Reference_px`,
  `Calibration_Reference_mm`.
- **Manual observations:** length and width endpoint coordinates, `Length_px`,
  `Length_mm`, `Width_px`, `Width_mm` (full precision; no rounded table strings).
- **Screening:** declared ranges for length/width, `Flagged` (`true`/`false`) and
  `Flag_Reason`.

Example of a deliberately flagged synthetic check is in
[`examples/README.md`](examples/README.md). No real research data are committed.

---

## Verification status

On 24 December 2026 the local Windows test run completed with all tests passing,
including real measurement-core tests and end-to-end Tk workflow tests on synthetic
images. The suite covers pixel distances, px→mm conversion, invalid scales, per-image
state isolation, strict length/width pairing, calibration locking, plausibility flags,
SHA-256 provenance, UTC timestamps, full-precision CSV round-tripping, atomic export
failure and the GUI workflow. Run them with:

```bash
python -m pip install -e ".[dev]"
pytest -q
ruff check .
```

GitHub Actions runs the suite on Python 3.12 for Ubuntu (under Xvfb for the GUI tests)
and Windows, plus repository metadata checks. The expanded suite now has **104 tests**.
The local Windows Python 3.14 run and Ubuntu CI run `51670469304` on `a8733ba` both
reported `104 passed` with no skips. On hosted Windows Python 3.12 the same run reported
`103 passed, 1 skipped`: only GUI instantiation was skipped because that runner's
Python lacks usable Tcl/Tk (`init.tcl`); every measurement, session, export and CLI
test ran and passed. Local total line coverage is **90.04%** (100% for `core.py` and
`export.py`, 97% for `session.py`, 81% for Tk presentation); CI enforces an 85%
minimum and reported 88.69% on Ubuntu and 87.47% on Windows. The runtime is pinned to
Pillow 12.3.0 and installs that exact version on both CI platforms. Ruff is a blocking
CI step. `CITATION.cff` validates against CFF schema 1.2.0 with `cffconvert`;
`python -m build` produces the sdist and wheel and both pass `twine check`.
An earlier CI failure was caused by an account-level billing lock; GitHub Support
cleared it on 24 December 2026. Status is tracked in
[`docs/publication-status.md`](docs/publication-status.md).

**What this does and does not mean.** Passing these tests shows that the implemented
manual calculations and application workflow behave as specified on synthetic inputs.
It is **not** an empirical calibration/accuracy validation, and it does not establish the
physical accuracy of the historical measurements.

An **internal read-only audit on 24 December 2026** recomputed the aggregate figures in
[`docs/measurement-integrity.md`](docs/measurement-integrity.md) from the author's local
files. It clarified that 22.34 mm is the mean of one group (V1A1G1; overall mean
27.9720 mm) and showed that the proposed 25–45 mm interval cannot be a hard per-clove
range for this compilation: 37.112% of final values are below 25 mm and 2.015% above
45 mm. The audit also verified the internal data lineage and identified a 55-row L/W
swap and a post-hoc reconstructed scale column. The raw data and full original
pipeline are not public, so the note remains **not independently validated or for
citation as proof of accuracy**; the re-measurement/selection protocol and range
definition still require the author's scientific resolution.

---

## Known limitations and remaining work

- English-only desktop interface; no Arabic RTL interface or Excel export in this
  release. These are not prerequisites for trustworthy manual measurement and are not
  claimed here.
- Manual measurement only; no automatic particle detection.
- Accuracy, repeatability, observer agreement and measurement uncertainty must be
  established by an independent validation study following
  [`docs/validation-protocol.md`](docs/validation-protocol.md); no empirical uncertainty
  value is claimed by this repository.
- The numeric aggregates were reproduced internally, but 25–45 mm is incompatible with
  a hard range for the final data; the range definition and undocumented
  re-measurement/selection protocol still need scientific resolution.
- A DOI has not been assigned. No placeholder DOI should be used.

See [`docs/publication-status.md`](docs/publication-status.md) for the release gate.

---

## Repository map

| Path | Purpose |
|---|---|
| `src/mnimt/core.py` | Pure geometry, unit conversion and plausibility functions |
| `src/mnimt/session.py` | Image-scoped state, calibration, records and provenance |
| `src/mnimt/export.py` | Deterministic full-precision atomic CSV export |
| `src/mnimt/gui.py` | Corrected Tkinter manual workflow |
| `src/mnimt/__main__.py` | `mnimt` / `python -m mnimt` entry point |
| `tests/` | Real unit, session, export, GUI and repository-invariant tests |
| `legacy/v0.243/` | Byte-exact historical source snapshot and hashes |
| `docs/` | User manual, export format, architecture, validation protocol, release status, internally audited integrity note |
| `examples/` | How to generate a non-research synthetic check image |
| `packaging/` | Reproducible one-folder PyInstaller Windows portable ZIP, launcher and extracted-use instructions (unsigned candidate) |
| `.zenodo.json` | Zenodo deposit metadata used for the archived `v0.244.0-rc3` pre-release |

## Citation and licence

MNIMT is archived on Zenodo as a **research-software pre-release**, not as a validated
accuracy claim. The version-specific DOI for the archived `v0.244.0-rc3` source snapshot
is [**10.5281/zenodo.25615582**](https://doi.org/10.5281/zenodo.25615582); cite this DOI
for the archived version. The concept DOI
[10.5281/zenodo.25615581](https://doi.org/10.5281/zenodo.25615581) identifies all
versions and should be used only when a version-independent citation is intended. The
Zenodo deposit contains the GitHub source snapshot; use the GitHub pre-release for the
compiled portable ZIP and wheel/sdist. Metadata for citation is also in
[`CITATION.cff`](CITATION.cff). The DOI records the software artifact; it does not
certify measurement accuracy.

The code and the v0.243 baseline are released under the **MIT License**; see
[`LICENSE`](LICENSE).

## Author

**Elsayed Ali Elsayed Ali** · ORCID [0000-0003-1839-7571](https://orcid.org/0000-0003-1839-7571)

Biosystem Engineering Department, Agricultural Engineering Research Institute (AEnRI),
Agricultural Research Center (ARC), Dokki, Giza 12611, Egypt
