# Changelog

All notable changes to **Mega Nour Image Measurement Tool** are recorded here. Entries
distinguish the historical desktop baseline, repository documentation and corrected
implementation; an entry is not a claim that a downloadable release exists.

## [0.244.0] — corrected research candidate (archived public pre-release `v0.244.0-rc3`, 24 December 2026)

This is a clean manual implementation archived on Zenodo as a research-software
pre-release. Version DOI **10.5281/zenodo.25615582**; concept DOI
**10.5281/zenodo.25615581**. The DOI identifies the source snapshot and is not a claim
of independently validated measurement accuracy.

### Added

- Pure `mnimt.core`: validated Euclidean distance, px→mm conversion, calibration value
  objects and optional range-based plausibility flags.
- Image-scoped `MeasurementSession` with SHA-256 identity, UTC timestamps, software
  version and immutable full-precision records.
- Corrected manual Tk desktop workflow in `mnimt.gui`, launched through
  `python -m mnimt` or the `mnimt` console entry point.
- Deterministic CSV export with explicit provenance columns, full-precision values and
  atomic replacement that leaves an existing file untouched on failure.
- Real unit, workflow, export and GUI tests. No measurement test is skipped.
- English user manual, architecture, export-format reference and synthetic-example
  generator.
- Draft independent accuracy/repeatability validation protocol (no study results yet).
- Byte-exact historical v0.243 source snapshot under `legacy/v0.243/` with recorded
  SHA-256 hashes.

### Fixed (relative to the audited v0.243 baseline)

- Replaced broken clear-measurements path with a fresh per-image session lifecycle.
- Reset calibration and ranges on image change; require explicit positive calibration
  and never silently fall back to pixels.
- Enforced one width for each completed length and blocked a second length until then.
- Locked calibration/ranges while records exist; undo now has deterministic state.
- Exported full-precision model values rather than rounded table text.
- Removed the nonfunctional automatic-detection route from the corrected interface.

### Verification

- Local Windows run on Python 3.14: `104 passed`, including all Tk workflow tests,
  with 90.04% total line coverage (100% core/export, 97% session, 81% GUI); Ruff clean.
- GitHub Actions run `51670469304` on `a8733ba` passed Ubuntu Python 3.12, Windows
  Python 3.12 and repository metadata jobs, with Pillow 12.3.0 pinned and the 85%
  coverage gate enforced. Ubuntu: `104 passed`, 88.69% coverage. Hosted Windows:
  `103 passed, 1 skipped`, 87.47% coverage — the skip is GUI instantiation only
  because that hosted Python lacks usable Tcl/Tk `init.tcl`; all measurement tests ran.
- Packaging repair after owner testing: the rc1 PyInstaller *one-file* candidate failed
  before any application code with “Could not create temporary directory!”. A debug
  bootloader reproduced the `_MEI…` creation failure in 0.1 s. The rc1 binary was
  withdrawn before publication. `packaging/build_windows.ps1` now builds a
  **one-folder** windowed bundle packaged as `MNIMT-v0.244.0-win64-portable.zip`.
  The ZIP was extracted to a fresh folder; `--version` returned `0.244.0`, the real Tk
  window opened with the expected title, stayed responsive and closed gracefully, and no
  `_MEI` directory was created. The full mouse-driven workflow in the packaged build
  still awaits detailed verification. This is an archival pre-release, not a stable
  validated release; independent accuracy validation remains outstanding.
- `cffconvert` validated `CITATION.cff` against CFF 1.2.0. Source and wheel builds
  completed and both passed `twine check`; their checksums accompany the public
  `v0.244.0-rc2` pre-release. rc3 was published after Zenodo integration was enabled
  and archived with the DOI above. It remains a validation candidate, not a claim of
  accuracy.

### Internal dataset audit — 24 December 2026

- Re-read all 45 files through the available old export, later 19-column export,
  NEWDATA2, AnalysisResults and final Fresh workbook; raw data were not copied or
  modified. Reproduced the reported counts and descriptive statistics.
- Clarified that 22.34 mm is the V1A1G1 group mean (n=345), not the overall mean
  (27.9720 mm, n=5311). Only 60.874% of final lengths lie in [25,45] mm; 37.112% are
  below 25 and 2.015% above 45, so 25–45 cannot be a hard per-clove range.
- Traced Fresh exactly to a later re-measurement export: row counts changed in
  39/45 files (net +178), and the analysis script swaps L/W labels in 55 rows (1.036%).
- Found that `scale_px_per_mm` equals a mean of px/mm ratios of already-rounded
  exported values (345 unique values in V1A1G1's 345 rows), so it is a post-hoc
  derived estimate, not an original per-image calibration record.
- Updated `docs/measurement-integrity.md` from "unverified numbers" to an internally
  audited working note. It remains non-independent, externally unreproducible without
  the private raw data, and not proof of physical measurement accuracy.

## [Unreleased] — repository documentation correction and CI verification (2026-12-22; verified 2026-12-24)

### Changed

- Replaced README and citation claims that described an unimplemented v1.0.0 as a
  released, validated, bilingual program with provenance and plausibility features.
- Identified the audited desktop baseline as v0.243 / provisional metadata version
  `0.243.0`; removed the unsupported v1.0.0 version and public-release date.
- Marked `docs/measurement-integrity.md` as an unverified working narrative, flagged its
  numerical inconsistency, and corrected its claims about what v0.243 implements.
- Corrected contribution and documentation guidance to reflect the files that actually
  exist.
- Removed unsupported descriptive claims and classifiers from provisional packaging
  metadata.
- Recorded GitHub Support's 2026-12-24 confirmation that the account-level billing lock
  had been cleared. Workflow run `51180212198`, attempt 2, completed successfully for
  the Ubuntu test, Windows test and repository metadata jobs.

### Clarified

- No runtime application package, executable, GitHub Release, tag or DOI is present.
  No automated measurement result should be attributed to v0.243.
- A successful scaffold CI run does not mean that the missing measurement core or its
  skipped scientific tests exist. The application source and tests remain outstanding.
- The owner confirms ownership of the v0.243 desktop baseline and agrees to its release
  under the MIT License.

## [0.243.0] — desktop baseline compiled 2025-11-29

This is the legacy Windows desktop build and matching source audited on the author's
machine on 2026-12-04 and re-examined on 2026-12-22. It is **not yet deposited as a
public release in this repository and has no DOI**.

### Present in the desktop baseline

- English-only Tkinter desktop interface.
- Manual calibration from a user-drawn reference of known length, or direct entry of a
  scale factor.
- Manual two-endpoint length and width measurements; Euclidean pixel distances divided
  by the current scale factor.
- CSV export of endpoint coordinates, pixel dimensions and calibrated dimensions.
- Area and automatic-detection controls exist in the interface/code paths, but the
  automatic-detection route is not functional (see below).

### Known defects and limitations

- Automatic detection is broken: `detect_particle` and
  `add_auto_detection_data` are called but not defined, and `measurement_mode` is reset
  before the detection condition is tested.
- `MeasurementManager.clear_measurements` refers to undefined state/methods; loading an
  image invokes this path. This is a static finding requiring runtime confirmation.
- A single session-level scale factor is used. It is not stored per image and is not
  visibly reset when a new image is loaded.
- Direct scale entry lacks a positive-value check; non-positive values lead to a silent
  fallback to pixel values.
- CSV export reads table text rounded to two decimals for pixel/calibrated dimensions
  and one decimal for coordinates.
- No source-image hash, timestamp, software-version field, plausibility range, flag
  column, durable log, multi-sheet Excel export or Arabic interface was found in the
  shipped source.
- No empirical uncertainty or independent accuracy study is included.

### Not delivered in this version

The previously announced v1.0.0 items — bilingual RTL interface, per-measurement
provenance, plausibility validation, Excel export, persistent logging, automated tests
and user manuals — were planning goals, not completed features of v0.243 or of this
repository.

## Earlier prototypes

Internal development records describe prototype iterations v0.0 through v0.26, including
experimental automatic-detection code. They were not public releases of this repository
and are not documented here as stable or validated. Their historical source is not
included in the public scaffold.
