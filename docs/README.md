# Documentation index

The project is currently at the documentation-scaffold stage. Only the documents below
exist. References to a full user manual, architecture guide, detection guide, export
specification or separate Arabic manual have been removed because those files were never
written and the features they would describe were not implemented in v0.243.

| Document | Audience | Language | Status |
|---|---|---|---|
| [`../README.md`](../README.md) | Researchers, reviewers, users | English | Corrected 2026-12-22: repository and v0.243 limitations disclosed |
| [`publication-status.md`](publication-status.md) | Authors, reviewers, maintainers | English | Release gate; repository not DOI-ready |
| [`measurement-integrity.md`](measurement-integrity.md) | Researchers, reviewers | English | **Unverified draft — not for citation as evidence** |
| [`../CHANGELOG.md`](../CHANGELOG.md) | All readers | English | Corrected history and known defects |
| [`../CONTRIBUTING.md`](../CONTRIBUTING.md) | Contributors | English | Applicable to the documentation phase |
| [`../CITATION.cff`](../CITATION.cff) | Citation tools | English | Provisional v0.243 metadata; **no DOI, no released artifact** |

## What is not documented here

- There is no reference manual for a v1.0 interface because that implementation is not
  present.
- There is no validated architecture or export-format specification for unimplemented
  features. The earlier "preliminary export specification" described planned provenance
  and flag columns that v0.243 does not export.
- The earlier claim of a separate technical note is not resolvable from this repository;
  no citation or DOI for it is available here.

Actual v0.243 capabilities and defects, where static review could establish them, are
summarised in the root README and CHANGELOG. Those summaries are not a substitute for
runtime validation with the desktop artifact.
