# Contributing to Mega Nour Image Measurement Tool

The corrected 0.244.0 implementation contains real measurement code, tests and a manual
Tk interface. Contributions that improve correctness, reproducibility or documentation
are welcome through GitHub Issues and pull requests.

## Development setup

```bash
git clone https://github.com/elsayed1977/MegaNourImageMeasurementTool.git
cd MegaNourImageMeasurementTool
python -m venv .venv
# Windows:
.venv\Scripts\activate
python -m pip install -e ".[dev]"
pytest -q
ruff check .
```

On headless Linux the GUI test needs `xvfb-run -a pytest -q`. CI uses Python 3.12.

## What to contribute

- Bug reports with the exact version, operating system, Python version, reproduction
  steps and expected/observed behaviour.
- Tests for measurement, calibration, session-state, export or GUI workflow changes.
- Corrections to scientific documentation with verifiable evidence.
- Accessibility and usability improvements that preserve the measurement invariants.

## Non-negotiable measurement integrity rules

1. Never silently substitute pixel values for a missing/invalid physical calibration.
2. Never round values used for research export; display rounding belongs only to the UI.
3. Calibration and plausibility ranges take effect before measurement; do not let a
   single exported record mix those settings without explicit versioned representation.
4. Keep length-to-width pairing unambiguous. Never attach a width to the wrong row.
5. Do not weaken a failing test or reintroduce unconditional `importorskip` to make CI
   look green. A missing required module should fail.
6. Preserve provenance: do not drop SHA-256, timestamp, version, calibration or range
   fields from exported records without a versioned format decision.
7. Flagging is screening only; do not market it as accuracy validation.

## Pull request checklist

- [ ] Focused change with tests covering behaviour.
- [ ] `pytest -q` and `ruff check .` pass locally.
- [ ] No real research data, private specimen images, credentials or personal data added.
- [ ] Documentation updated for user-visible or export-format changes.
- [ ] Legacy file under `legacy/v0.243/` remains byte-exact; never edit it as a fix.
- [ ] Claims match implemented and verified capabilities; no invented DOI or validation.

## Reporting integrity concerns

Describe whether the finding is from static review, a reproducible runtime test or
hypothesis. Never attach confidential/unpublished data; a synthetic example is preferred.

## Licence of contributions

By submitting a pull request you agree that your contribution is licensed under the
**MIT License** (see [`LICENSE`](LICENSE)).
