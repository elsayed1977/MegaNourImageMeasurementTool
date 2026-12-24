# Publication status and release gate

**Status checked:** 24 December 2026

**Current status:** corrected implementation **0.244.0 development candidate**; not yet
archived, not yet released, **no DOI**.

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
- A working scaffold CI workflow. GitHub Support confirmed on 24 December 2026 that the
  account billing lock was cleared. A new run on this implementation is still needed to
  validate the added GUI test on Ubuntu and Windows Python 3.12.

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

## What remains before a DOI

1. **Run and review CI on this implementation.** The earlier billing lock is cleared,
   but the new code/tests must pass GitHub Actions on Python 3.12 on Ubuntu and Windows.
2. **Decide what gets archived.** Recommended: archive exact v0.243 separately as a
   historical baseline, and release the corrected 0.244.0 only when the gate below is
   met. Do not call the corrected implementation v1.0.0 without its remaining validation.
3. **Build and smoke-test an official executable** in a clean, pinned environment;
   publish its SHA-256 with the source. The legacy exe is not a 0.244.0 build.
4. **Independent scientific validation.** Document reference traceability, calibration
   at the object plane, accuracy against an independent instrument, repeatability,
   observer agreement and uncertainty. No empirical accuracy figure is claimed yet.
5. **Reconcile the scientific case note.** The 25–45 mm range, reported corrected mean
   of 22.34 mm and 12.2% below 20 mm remain internally inconsistent. Reanalyse raw data
   with reproducible scripts before citing those figures.
6. **Finalize version and metadata.** Set the actual release date, validate
   `CITATION.cff`, and ensure repository description/README describe only delivered
   features. No placeholder DOI.
7. **Mint the DOI after archiving.** Create a tagged GitHub Release, archive it through
   Zenodo or another recognised archive, verify the DOI resolves to the correct files
   and metadata, then add it to the citation metadata and manuscript.

## Release gate checklist

- [x] Licence confirmed by the owner (MIT, including v0.243 baseline).
- [x] Historical source archived unchanged with matching checksum.
- [x] Real core and workflow tests written; no measurement test is skipped.
- [x] Local lint clean and complete local suite passes.
- [ ] GitHub Actions passes for this implementation on Python 3.12 (Ubuntu + Windows).
- [ ] Official executable built, smoke-tested and checksummed.
- [ ] Independent accuracy/repeatability validation documented.
- [ ] Numerical inconsistency in legacy case note resolved or claim withdrawn.
- [ ] Final documentation, version, release date and archival metadata verified.
- [ ] DOI assigned and resolver checked; only then added to README/CFF/paper.

No DOI exists for this candidate. The GitHub URL is not a DOI. Until a genuine archival
record exists, do not cite a placeholder or invent a DOI.
