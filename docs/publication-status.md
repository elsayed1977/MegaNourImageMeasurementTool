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
- A passing GitHub Actions run on this implementation: `51647500395` on `2ba24f5`
  succeeded for all three jobs on 24 December 2026. Ubuntu Python 3.12 reported
  `87 passed` (including GUI under Xvfb). Hosted Windows Python 3.12 reported
  `86 passed, 1 skipped`: the hosted Python lacked usable `tk.tcl`, so only GUI
  instantiation was skipped; all measurement, session and export tests ran. The full
  suite including GUI passed locally on Windows Python 3.14 (`87 passed`).
- A locally built, not-yet-published PyInstaller x64 candidate
  `MNIMT-v0.244.0-win64.exe` (34,204,739 bytes; SHA-256
  `ebabd62b8c316b919cafdc1a14a969e3a004272e94e2cd5b0d969da1e156eafd`).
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

## What remains before a DOI

1. **Review and retain the passing CI.** `51647500395` passed on Ubuntu and Windows
   Python 3.12 plus metadata; the one environment-specific GUI skip on hosted Windows
   must stay clearly disclosed. The local Windows 3.14 run exercised that GUI test.
2. **Decide what gets archived.** Recommended: archive exact v0.243 separately as a
   historical baseline, and release the corrected 0.244.0 only when the gate below is
   met. Do not call the corrected implementation v1.0.0 without its remaining validation.
3. **Verify the candidate executable interactively and publish it officially.** The
   local candidate was built from the corrected package, but automatic launch was
   stopped by a Windows SmartScreen decision that only the user can make. It is not an
   official release asset yet; no claim is made here that its GUI was launch-tested.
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
- [x] GitHub Actions passes for this implementation on Python 3.12 (Ubuntu + Windows;
  full GUI locally, hosted Windows GUI skipped for missing Tk data).
- [x] Candidate executable built locally and checksummed.
- [ ] Candidate executable launch-tested and published as an official release asset.
- [ ] Independent accuracy/repeatability validation documented.
- [x] Internal read-only audit reproduced aggregate statistics and traced 45-file lineage.
- [ ] Numerical inconsistency in legacy case note resolved or claim withdrawn.
- [ ] Final documentation, version, release date and archival metadata verified.
- [ ] DOI assigned and resolver checked; only then added to README/CFF/paper.

No DOI exists for this candidate. The GitHub URL is not a DOI. Until a genuine archival
record exists, do not cite a placeholder or invent a DOI.
