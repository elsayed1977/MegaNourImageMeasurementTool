# Changelog

All notable changes to the public documentation of **Mega Nour Image Measurement Tool**
are recorded here. Entries distinguish the legacy desktop baseline from the repository
scaffold; they are not a claim that a downloadable release exists.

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
