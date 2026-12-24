# Publication status and release gate

**Status checked:** 25 December 2026

**Current status:** corrected implementation published as **`v0.244.0-rc3` public
pre-release validation candidate**, archived by Zenodo. Version DOI
**10.5281/zenodo.25615582**; concept DOI **10.5281/zenodo.25615581**. This archival DOI
identifies the software source snapshot and is **not a claim of independent accuracy or
repeatability validation**, which remains pending.

This page separates implemented and tested capabilities from the validation and
archival work that remains.

## What exists now

- A tested Python package under `src/mnimt/` with pure measurement calculations,
  image-scoped session state, provenance and atomic full-precision CSV export.
- A corrected English-only manual Tkinter workflow. It replaces the legacy monolith; no
  automatic detection or Excel export is exposed.
- Real automated tests covering calibration and geometry, invalid scales, per-image
  isolation, strict length-then-width pairing, undo/reset, plausibility flags,
  SHA-256/UTC provenance, CSV round-tripping, failed-export atomicity and the Tk workflow.
- A byte-exact archival copy of the historical v0.243 shipped source under
  `legacy/v0.243/`, with its SHA-256 and the original executable's SHA-256 recorded.
- A passing expanded GitHub Actions run on this implementation: `51670469304` on
  `a8733ba` succeeded for all three jobs on 24 December 2026. Ubuntu Python 3.12
  reported **`104 passed`**, no skips, and 88.69% total coverage. Hosted Windows
  Python 3.12 reported `103 passed, 1 skipped` and 87.47% coverage; the skip is
  GUI instantiation only because that runner's Python lacks usable Tcl/Tk `init.tcl`.
  Every measurement, session, export and CLI test ran on Windows. The local Windows
  Python 3.14 run passed all 104 tests with 90.04% coverage (core/export 100%, session
  97%, Tk presentation 81%). CI enforces the 85% coverage minimum and pins Pillow
  12.3.0 on both platforms.
- **Packaging failure found and corrected (24 December 2026).** The rc1 *one-file*
  candidate built by the earlier script was tried by the owner and showed PyInstaller's
  dialog “Could not create temporary directory!” before any application code ran. A
  console bootloader-debug build reproduced the failure in 0.1 s while creating the
  `_MEI…` directory under `%TEMP%`. The failed rc1 asset was withdrawn before rc2 was
  published. `packaging/build_windows.ps1` now produces a **one-folder portable bundle**
  (`_internal` beside the executable) in a ZIP and does not perform one-file extraction
  at startup. The extracted ZIP was verified by the author's agent: `--version` returned
  `0.244.0`; a real window opened with title `Mega Nour Image Measurement Tool 0.244.0`,
  was responsive and closed gracefully; no `_MEI` directory was created. Full packaged
  full packaged workflow test remains pending. The corrected candidate is
  `0.244.0-rc2`, published 24 December 2026 as a public pre-release with artifact hashes
  and explicit candidate limitations in its release notes.
- **Zenodo archival record created:** version DOI
  [10.5281/zenodo.25615582](https://doi.org/10.5281/zenodo.25615582), concept DOI
  [10.5281/zenodo.25615581](https://doi.org/10.5281/zenodo.25615581). GitHub–Zenodo
  integration was enabled by the owner on 25 December 2026; `v0.244.0-rc3` was
  published afterward and archived as a source snapshot (one ZIP, 100,241 bytes;
  MD5 `a13c2127f393e8def483ea0709034c71`). Zenodo record `25615582` is published,
  findable and linked to the GitHub tag. DataCite confirms Software, MIT, ORCID
  `0000-0003-1839-7571`, version `0.244.0`, issued 2026-12-24. Compiled binaries are
  attached to the GitHub release, not included in the Zenodo source ZIP.
- Distribution checks: `CITATION.cff` validates against schema 1.2.0 using cffconvert;
  `python -m build` created the sdist and wheel; both passed `twine check`.
  Artifact-specific byte sizes and SHA-256 values are recorded with the GitHub
  pre-release rather than in source files (to avoid self-referential changes to package
  contents).
- An **internal read-only audit of the author's local garlic dataset** (24 December
  2026). It reproduced the 5,133/5,311 counts, medians, proportions and the 22.34 mm
  group mean; verified the 45-file lineage; and clarified that 25–45 mm cannot be a hard
  per-clove range for the final data. Raw records remain private and external
  reproducibility is not yet available; see `measurement-integrity.md`.
- A draft independent-validation protocol, `validation-protocol.md`, specifying
  blinding, reference traceability, sample-size rationale, bias/repeatability outcomes
  and data handling. **It is a plan, not evidence that the study was performed.**

## Defects corrected relative to v0.243

| Legacy problem | Corrected behaviour in 0.244.0 |
|---|---|
| Undefined state/methods in `clear_measurements` | Session reset is explicit and fully tested; opening another image creates a new session. |
| Calibration leaked across images | Calibration is reset per image and recorded with every measurement. |
| Non-positive scale silently fell back to pixels | Invalid scales raise; measurements require calibration. |
| Width could pair ambiguously | A length must be completed by exactly one width before another length. |
| Export used rounded table text | Export uses full-precision in-memory values. |
| No provenance or plausibility | Each row includes SHA-256, byte size, UTC time, version, calibration and optional range flags. |
| Broken automatic-detection controls | Removed from the corrected interface; manual-only is stated explicitly. |
| Prototype logging and error handling | Invalid inputs produce visible errors; no silent fallback. |

## Verification and remaining work after archival

1. **Review and retain the passing CI.** `51670469304` passed all 104 tests on Ubuntu
   Python 3.12 including GUI under Xvfb, and passed 103 of 104 on hosted Windows
   Python 3.12 with only one GUI instantiation skipped for missing Tcl/Tk data. Lint
   and metadata passed; the enforced 85% coverage floor was met (88.69% Ubuntu,
   87.47% Windows). Local Windows 3.14 passed all 104 including GUI.
2. **Archival record created.** The rc3 GitHub pre-release was published after the
   owner enabled Zenodo integration and was archived as a software source snapshot.
   Version DOI `10.5281/zenodo.25615582` and concept DOI `10.5281/zenodo.25615581`
   are published/findable. Zenodo contains the source snapshot ZIP; its GitHub release
   carries the byte-identical rc2 portable binaries and distributions. The archival
   record does not elevate the software to a stable validated release.
3. **Finish verification of the one-folder candidate.** rc1 failed before startup in
   PyInstaller one-file temp extraction and was withdrawn. The corrected rc2/rc3
   portable ZIP passed extracted `--version`, real window startup/responsiveness and
   graceful-close checks, with no `_MEI` extraction. Detailed confirmation of the full
   mouse-driven workflow in the packaged build remains a software-quality follow-up.
4. **Independent scientific validation.** Document reference traceability, calibration
   at the object plane, accuracy against an independent instrument, repeatability,
   observer agreement and uncertainty. No empirical accuracy figure is claimed yet.
5. **Resolve the audited data-provenance questions.** The internal audit reproduced the
   aggregates and found that 22.34 mm is the V1A1G1 group mean while the overall mean
   is 27.972 mm; 37.112% of final values are below 25 mm, so 25–45 mm cannot be a hard
   per-clove range. It also identified 55 rows whose L/W labels were swapped by the
   analysis and a per-row scale reconstructed from rounded exports rather than an
   original calibration log. Document the re-measurement/selection protocol, justify or
   remove the swap, relabel the derived scale, and reconcile the agronomic range before
   citing the case as validated evidence.
6. **Finalize metadata.** The citation and README now carry the real DOI; the archive
   date is 2026-12-24 and the release remains labelled as a pre-release research
   candidate. No placeholder DOI is used.
7. **Archival and identifier verification completed.** DataCite returned the record as
   Software, findable, MIT, version 0.244.0, creator ORCID `0000-0003-1839-7571`;
   related identifiers link the GitHub tag `v0.244.0-rc3` and concept DOI. The DOI
   registry API for the version DOI is active at Zenodo record `25615582`.

## Release gate checklist

- [x] Licence confirmed by the owner (MIT, including v0.243 baseline).
- [x] Historical source archived unchanged with matching checksum.
- [x] Real core and workflow tests written; no measurement test is skipped.
- [x] Local lint clean and complete local suite passes.
- [x] GitHub Actions passes on Python 3.12: Ubuntu 104/104 including GUI; hosted
  Windows 103 passed with only one GUI instantiation skipped for missing Tcl/Tk
  runner data. All measurement/session/export/CLI tests pass on both.
- [x] One-file rc1 failure reproduced before app startup; asset withdrawn.
- [x] Corrected one-folder portable ZIP built by checked-in script, extracted and
  startup-tested: version output, real titled responsive window, graceful close,
  no `_MEI` extraction.
- [ ] Full packaged mouse-driven workflow verified by owner; stable release published.
- [x] Corrected portable bundle published as explicitly labelled GitHub pre-releases
  with checksums and candidate limitations (rc2, then rc3 archived).
- [ ] Independent accuracy/repeatability validation documented.
- [x] Internal read-only audit reproduced aggregate statistics and traced 45-file lineage.
- [x] Runtime pinned (Pillow 12.3.0) and CI coverage floor 85% enforced and met.
- [x] Zenodo integration enabled; rc3 archived with published, findable Software DOI.
- [ ] Numerical inconsistency in legacy case note resolved or claim withdrawn.
- [x] Final documentation, version, release date and archival metadata verified.
- [x] DOI assigned and DataCite/DOI resolver checked; added to README and CITATION.cff.

**Citation:** Ali, E. A. E. (2026). *Mega Nour Image Measurement Tool (MNIMT) 0.244.0:
manual calibrated two-point image measurement with recorded provenance* (pre-release
`v0.244.0-rc3`) [Software]. Zenodo.
https://doi.org/10.5281/zenodo.25615582 . Cite the version-specific DOI for this
archived version; the concept DOI https://doi.org/10.5281/zenodo.25615581 links versions.
The record includes the source snapshot and does not claim independent accuracy
validation. The GitHub URL alone is not a DOI.
