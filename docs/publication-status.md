# Publication status and release gate

**Status checked:** 24 December 2026

**Current status:** documentation scaffold only — **not DOI-ready**.

This page records what can and cannot be claimed from the public repository at this
commit. It is meant to prevent another round of metadata getting ahead of the software.

## What exists

- A public GitHub repository with documentation, licence, provisional citation metadata,
  packaging metadata, a CI definition and repository-level tests.
- A working CI workflow for that scaffold. After GitHub Support cleared the account
  billing lock, run `51180212198` attempt 2 completed successfully on 2026-12-24 for
  Ubuntu Python 3.12, Windows Python 3.12 and the metadata job. This verifies only the
  existing repository checks, not a measurement core.
- A legacy **v0.243** Windows desktop build and its matching Python source on the
  author's machine. The owner confirms authorship/ownership and agrees to MIT licensing
  for that baseline.
- An internal working record associating v0.243 with earlier manual measurements.

## What does not exist in the public repository

- No MNIMT application source package, no `mnimt` module, no entry point that runs.
- No executable and no GitHub Release or tag.
- No DOI or archival preservation record.
- No executable validation report, calibration experiment, user manual or release notes
  based on a completed v1.0 implementation.
- No raw research data or reproducible analysis. Their absence is intentional for
  privacy, but it also means that quantitative claims in the measurement-integrity
  note cannot be checked from this repository.

## Claims corrected on 22 December 2026

The previous README, citation metadata and changelog were generated from a plan rather
than from the implemented artifact. They were edited to remove or qualify claims about:

- a released v1.0.0 and a release date of 22 September 2026;
- a bilingual Arabic/English interface with RTL layout;
- per-measurement image fingerprints, timestamps, software version and durable logs;
- physical-plausibility validation and flagged-value export columns;
- Excel export and automated measurement;
- completed manuals, an architecture document and automated tests of the measurement
  core;
- an executable asset that could be downloaded from Releases; and
- validation on 5,311 garlic cloves as a software capability.

The version string used in provisional metadata is `0.243.0`, the three-part SemVer
form of the audited desktop baseline `v0.243`. It is not a v1.0 release.

## Numeric inconsistency to resolve before using the integrity note as evidence

The working narrative reports a "corrected" mean clove length of 22.34 mm and also a
hard botanical range of 25–45 mm. A set whose values are all at least 25 mm cannot have
a mean of 22.34 mm. It also reports that 12.2% of corrected measurements are below
20 mm. Either the proposed range is not a hard acceptance range, or the corrected
dataset still contains values outside it. The narrative must be reconciled with the raw
measurements and an auditable analysis before it is cited. It is retained as an
**unverified draft**, not as a result.

## Minimum release gate

A future archival release should satisfy all of the following, in order.

1. **Version and licence decision recorded.** The owner has confirmed ownership and
   MIT licensing for v0.243. Decide whether the first public archival release is the
   legacy v0.243 baseline (with its limitations disclosed) or a later, fixed version.
   Do not label a later implementation v1.0.0 without the corresponding implementation
   and tests.
2. **Actual artifact included.** Put the matching source in the repository and attach a
   tested Windows executable to a tagged GitHub Release (or an equivalent recognized
   archive). Do not track unpublished data or credentials.
3. **Known defects triaged.** At minimum, test and address the load/clear defect,
   calibration scope, silent non-positive-scale fallback, export precision and whether
   nonfunctional automatic-detection controls are removed or clearly disabled. Publish
   a known-limitations section for anything not fixed.
4. **Tests become real.** Unit tests must exercise pixel distance, unit conversion,
   invalid scales, width pairing, per-image calibration and CSV export. A missing core
   must fail the suite rather than produce a skip that looks green. Pin the environment
   and retain a successful CI run. The 2026-12-24 rerun satisfies the workflow
   execution check for the scaffold but does not satisfy this testing requirement.
5. **Scientific claims are supported.** Document the calibration reference and
   procedure, independent accuracy/repeatability evidence and uncertainty. Reconcile
   and either substantiate or withdraw the 25–45 mm case-study numbers. Distinguish
   design goals from delivered features.
6. **Metadata matches the artifact.** Use one version, the actual release date, real
   authors/ORCID and an existing documentation set. `CITATION.cff` must validate and
   contain no placeholder DOI.
7. **DOI minting.** Connect the GitHub repository to Zenodo (or another accepted DOI
   archive), create the release, let the archive mint the DOI, verify that the DOI
   resolves to the correct record and files, and only then add the DOI to
   `CITATION.cff`, README and any manuscript. Record both the version DOI and concept
   DOI when available.

Until steps 1–6 are complete there is nothing that should receive a software DOI.
