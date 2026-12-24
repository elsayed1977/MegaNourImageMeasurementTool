# Documentation index

MNIMT **0.244.0** is a corrected development candidate with a real, tested manual
measurement implementation. It is not yet a DOI-bearing archival release.

| Document | Audience | Status |
|---|---|---|
| [`../README.md`](../README.md) | All readers | Current overview, install, workflow, limitations |
| [`user-manual-en.md`](user-manual-en.md) | Operators | Manual workflow, calibration, screening, export |
| [`architecture.md`](architecture.md) | Developers, reviewers | Module responsibilities and enforced invariants |
| [`export-format.md`](export-format.md) | Data users, statisticians | Complete CSV data dictionary and semantics |
| [`validation-protocol.md`](validation-protocol.md) | Researchers, reviewers | **Draft protocol only — study not yet conducted** |
| [`publication-status.md`](publication-status.md) | Authors, reviewers | What is complete and what remains before DOI |
| [`measurement-integrity.md`](measurement-integrity.md) | Researchers, reviewers | Internally re-audited working note — not independently validated or for citation as accuracy proof |
| [`../CHANGELOG.md`](../CHANGELOG.md) | All readers | Version history and defects corrected |
| [`../CITATION.cff`](../CITATION.cff) | Citation tools | Archived pre-release metadata for 0.244.0 with version and concept DOIs |

## Documents deliberately not claimed

- No Arabic user manual: the 0.244.0 interface is English-only.
- No automatic-detection guide: that capability is removed from the corrected workflow.
- No Excel export guide: export is CSV only.
- No validated accuracy report yet: `validation-protocol.md` is only a plan for an
  independent study; it contains no empirical results.

The former preliminary export specification described provenance and flag columns that
did not exist in v0.243. The actual corrected schema is now documented in
[`export-format.md`](export-format.md).
