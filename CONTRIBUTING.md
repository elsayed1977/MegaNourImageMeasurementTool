# Contributing to Mega Nour Image Measurement Tool

Thank you for helping improve the accuracy of this project's public record.

## Current phase: documentation and metadata only

The public repository is a scaffold. It does **not** yet contain the MNIMT application
source package or a downloadable executable, and the legacy v0.243 desktop baseline is
not yet archived here. Contributions that correct factual inaccuracies, broken links,
citation metadata or the release checklist are welcome through GitHub Issues and pull
requests during this phase.

There is currently no development setup for an application because no application
package is present. `python -m mnimt`, `pip install -r requirements.txt` followed by
running the tool, and the CI badge are not working routes to the software. Do not submit
a pull request that presents metadata-only tests as validation of a measurement core.

## Issues that are useful now

- A statement in the documentation that is not supported by the artifact.
- A broken link or a referenced file that does not exist.
- Missing disclosure of a limitation or defect in v0.243.
- A reproducible method or result that would substantiate a measurement-integrity claim.
- Corrections to author identifiers, licence metadata or archiving instructions.

Please include the page and sentence, what you observed and, where applicable, a
reproducible example. A synthetic or non-confidential example is sufficient.

## Do not upload research data

Never attach unpublished measurement spreadsheets, identifiable laboratory records,
specimen images that are not cleared for release, credentials or other personal data to
an Issue or pull request. Do not paste private local paths or account details.

## Reporting a measurement-integrity concern

Correctness concerns about calibration, unit conversion, exported values, image
identity or claimed validation are important. Open an Issue describing the concern and
the evidence available for checking it. Please do not label an unverified allegation as
a confirmed defect; distinguish static inspection, runtime reproduction and speculation.

## When source code is contributed later

Source will be reviewed only once it is actually included in the repository. At that
stage contributions should include tests for behavioural changes, disclose changes to
calibration or unit arithmetic, avoid committing research data, and follow the licence.
The current tests under `tests/` are scaffold checks; the measurement-core module is
skipped because `mnimt.core` is absent.

## Licence of contributions

By submitting a pull request you agree that your contribution is licensed under the
**MIT License** (see [`LICENSE`](LICENSE)).
