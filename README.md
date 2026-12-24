# Mega Nour Image Measurement Tool (MNIMT)

> **Publication status — 22 December 2026; CI verification updated 24 December 2026**
>
> **This repository is a documentation and metadata scaffold. It is not the released
> application, it contains no runnable MNIMT source code or executable, and it has no
> DOI.** Do not cite this repository as a released v1.0.0 software package. The desktop
> baseline associated with the research record is **v0.243**, described below; it has
> not yet been deposited in this repository or archived with a DOI.

This file was corrected after a technical and scientific-integrity review. Earlier
revisions advertised a completed v1.0.0, a bilingual interface, provenance fields,
physical-plausibility validation, Excel export, a downloadable executable and a DOI.
None of those existed in the repository at the time of review. They are goals or claims
from an internal working plan, not verified features of the software.

**Verification update (24 December 2026):** GitHub Support confirmed that the
account-level billing lock had been cleared. Workflow run `51180212198` was rerun as
attempt 2 and all three jobs completed successfully (Ubuntu Python 3.12, Windows Python
3.12, and repository metadata checks). This confirms that the scaffold workflow now
executes; it does not mean the missing application or measurement-core tests exist.

---

## 1. What is in this repository now?

| Item | Present? | Notes |
|---|---|---|
| Documentation and licence | Yes | This README, a draft measurement-integrity note, contribution guidance, MIT licence |
| Publication metadata | Provisional only | `CITATION.cff` and `pyproject.toml` now identify the v0.243 desktop baseline; no public package or release exists |
| Runtime source package (for example `src/mnimt`) | **No** | `python -m mnimt` does not work and no console entry point is declared |
| Windows executable | **No** | No executable is tracked and no release asset exists |
| Tests of the measurement core | **In the repository as placeholders only** | They are skipped when `mnimt.core` is absent; they do not verify the available desktop build |
| Continuous-integration result | **Workflow executes** | Rerun attempt 2 of run `51180212198` succeeded on 2026-12-24 for Ubuntu, Windows and metadata jobs; see §6 |
| Release, tag, or archived artifact | **No** | `main` has documentation/scaffold commits only |
| DOI | **No** | See §5 |

The repository is public so that the status, metadata and limitations can be inspected
and corrected. It must not be represented as a ready-to-use or validated v1.0 software
release.

---

## 2. Version of record for the earlier research measurements

The internal research record identifies the **legacy desktop build v0.243** as the
version that produced manual length and width measurements. The executable and its
matching source are on the author's desktop machine and are not yet included in a public
GitHub release.

Fingerprints of the audited local baseline (for identification, not a claim that the
artifact has been published here):

| Artifact | Size | SHA-256 |
|---|---:|---|
| `ImageMeasurementToolv243.exe` | 119,458,543 bytes | `0044086EFB19752794AFBD84C8D3FE578842A47836B405778180885ABB9A9B94` |
| `ImageMeasurementToolv243 - SHIPPED.py` | 124,583 bytes | `026E65BFAAE417631EB925935FA8A3CEF32337C2F9D2CFEB6C57D4A8A1D987D8` |

The research record says that v0.243 was used for manual two-point measurements. That
does not establish that the program, its calibration procedure or its exported values
were independently validated. Any study using it should state the version actually used,
the calibration protocol, the measurement uncertainty assessment, and any later data
corrections.

---

## 3. What v0.243 actually does

The following is based on a static audit of the shipped source. The GUI and executable
were not rerun as part of that audit.

- It is a Windows desktop application with an **English-only Tkinter interface**.
- The operator loads an image, sets a pixel-to-unit scale by drawing a known reference
  and entering its length (or by typing a scale factor), then draws two endpoints for a
  length and two endpoints for a width.
- Distances are Euclidean pixel distances. Calibrated values are the pixel distance
  divided by the current scale factor.
- Export is to **CSV only**. It contains endpoint coordinates, pixel dimensions and
  calibrated dimensions; when unit detection metadata would have been populated by the
  disabled automatic path, those columns are blank. It does not export MD5 fingerprints,
  timestamps, software version, plausibility ranges or flag columns.

### Known limitations and defects in the audited desktop baseline

| Area | What was found in the shipped v0.243 source |
|---|---|
| Automatic detection | Not functional. The code calls a `detect_particle` method that does not exist in `ParticleDetector`, calls a missing `add_auto_detection_data` method on `MeasurementManager`, and clears `measurement_mode` before the condition intended to launch detection. No automated measurement result should be attributed to this build. |
| Clearing measurements | `MeasurementManager.clear_measurements` refers to attributes/methods that the class does not define. Because loading an image invokes this path, the load/clear workflow has a defect; this is a static finding that requires runtime confirmation. |
| Calibration scope | One mutable `scale_factor` (default `1.0`, unit `pixels`) is shared by the session. Loading another image clears measurements but does not visibly reset or archive the scale. It is not a per-image calibration record. |
| Input validation | The direct scale-factor entry accepts any float. Values less than or equal to zero trigger a silent fallback to raw pixel values in the measurement and table code instead of raising an error; the unit label can then be misleading. |
| Export precision | CSV export reads the displayed Tk table values, where pixel and calibrated dimensions have two decimal places and coordinates one decimal place. The full-precision values held in memory are not exported. |
| Provenance and integrity controls | No image hash, timestamp, software-version field, durable log, physical-range check, flagged-value column or automated test of the measurement calculation was present in the shipped v0.243 source. |
| Measurement uncertainty | No empirical repeatability or accuracy study is included in this repository. A click-error estimate in internal notes is not a substitute for measured uncertainty. |

These findings do not by themselves prove that a particular measurement is wrong.
They do mean that any published description of the tool should disclose these
limitations and that the actual workflow and outputs require independent verification.

---

## 4. Design goals not implemented in v0.243

Internal planning documents discussed future features: a bilingual Arabic/right-to-left
interface, per-image provenance with MD5 fingerprints and timestamps, plausibility-range
flagging, an "out-of-range" report, durable logging, multi-sheet Excel export, and a
more modular architecture. **Those were plans, not capabilities of the available desktop
baseline and not code in this repository.** They must not be listed as completed
features in a paper, README, CV or grant report until implemented and tested in a
clearly identified later version.

---

## 5. Citation and DOI

**No DOI has been assigned.** Zenodo and DataCite searches for the exact tool title
returned no matching record on the audit date. Earlier revisions contained an invalid
placeholder DOI string; it has been removed from the current metadata. A placeholder is
not a DOI and must never be placed in a manuscript's references, data-availability
statement or software citation.

`CITATION.cff` now carries provisional, accurate metadata for the v0.243 baseline, with
no DOI and no claimed public release date. It is not evidence of an archived release.
The repository is ready to be cited only after:

1. a stable version of record and licence are confirmed (the owner has confirmed that
   the v0.243 baseline is the author's work and is to be released under MIT);
2. the actual source and a tested executable are deposited and tagged in a public
   release (or otherwise archived as the release artifact);
3. a DOI is minted by a recognised archive such as Zenodo; and
4. the citation metadata and README are updated with the resolved DOI.

See [`docs/publication-status.md`](docs/publication-status.md) for the release gate.

---

## 6. Verification status

A local run of the repository's checks on the audited commit gave **14 passed,
1 skipped**. The passing checks inspect repository metadata and files. The skipped item
is the whole measurement-core test module: it calls `pytest.importorskip("mnimt.core")`
and that module is absent, so none of its calibration, distance or plausibility tests
ran. A green-looking local result therefore does not validate a measurement program.

The CI workflow in `.github/workflows/ci.yml` did not run for earlier attempts because
GitHub reported an account-level billing lock. GitHub Support cleared that lock on
24 December 2026. Run `51180212198` was then rerun as attempt 2: the metadata job and
the Python 3.12 jobs on Ubuntu and Windows all completed successfully, with their setup,
dependency-installation and test steps executed. This confirms the workflow works for
the scaffold. The successful CI result still does not validate a measurement program:
the measurement-core module is absent, its tests remain skipped, and the application
source, release artifact and DOI are still missing.

---

## 7. Documentation and licence

- [`docs/publication-status.md`](docs/publication-status.md) — present status, evidence
  limits and release gate.
- [`docs/measurement-integrity.md`](docs/measurement-integrity.md) — unverified working
  narrative retained for discussion; **not a validated case report and not for citation
  as evidence**.
- [`CHANGELOG.md`](CHANGELOG.md) — corrected history and known defects.
- [`CONTRIBUTING.md`](CONTRIBUTING.md) — how to help with the documentation phase.
- [`LICENSE`](LICENSE) — MIT License.

The copyright holder has confirmed ownership of the v0.243 desktop baseline and his
agreement to release it under the MIT License. No source-code release is implied merely
by this documentation repository; an archival deposit is still outstanding.

---

## 8. Author

**Elsayed Ali Elsayed Ali** · ORCID [0000-0003-1839-7571](https://orcid.org/0000-0003-1839-7571)

Biosystem Engineering Department, Agricultural Engineering Research Institute (AEnRI),
Agricultural Research Center (ARC), Dokki, Giza 12611, Egypt
