# Independent accuracy and repeatability validation protocol

**Status: PROTOCOL DRAFT — study not yet conducted; no empirical accuracy result exists.**

**Target software:** MNIMT 0.244.x manual workflow (record exact tagged build/commit and
SHA-256 when the study is run).

**Purpose:** provide a pre-specified, reproducible plan for estimating bias,
repeatability and agreement of manual two-point measurements against independent
reference values. Passing the software's synthetic workflow tests is not a substitute
for this study.

## 1. Roles and independence

- An operator performs image measurements without seeing the reference value
  ("blinded" to calliper readings).
- A second person, where available, obtains independent reference lengths/widths with a
  calibrated instrument and records them separately.
- A data analyst who did not perform the measurements joins coded exports to reference
  values and computes the outcomes. One person may fill multiple roles for a thesis,
  but the deviations from blinding/independence must be disclosed.

## 2. Materials and calibration hierarchy

1. Use objects whose length and width span the intended application range. For the
   garlic case this should be justified from the actual population rather than assuming
   that 25–45 mm is a hard range. Include small, typical and large specimens.
2. Measure the physical reference with a calibrated calliper/micrometer (record make,
   model, resolution, calibration certificate/date and measurement force if relevant).
   The physical measurement is the independent ground truth, not a number derived from
   the image's own mm/scale columns.
3. Place a rigid, traceable scale or reference of known length in the same object plane
   and include it visibly in each image. Keep the camera axis perpendicular to the
   plane, control working distance/focus, and document lighting and lens/zoom. Avoid
   parallax between reference and object.
4. Use MNIMT's **Calibrate** from the in-image reference for each image; record the
   original reference pixel distance and known millimetres in the export. Do not
   reconstruct scale from exported pixels/mm ratios.
5. Power on/warm up equipment as specified, and keep identities/measurements
   confidential.

## 3. Randomisation, blinding and repeats

1. Predefine the target sample size from the precision required for the mean bias and
   repeatability (a pilot or statistical adviser should be consulted; record the
   calculation). The sample must include the full intended size range and both
   dimensions.
2. Give each specimen a coded identifier. The operator must not know the calliper
   values. Randomise specimen/image order with a saved random seed.
3. Acquire images under the finalised physical set-up; keep raw images read-only with
   SHA-256 recorded. Avoid editing them after acquisition.
4. Each operator measures each specimen for length and width in MNIMT 0.244.x. Repeat
   each measurement in separate measurement sessions at least three times, clearing
   in-memory measurements between repeats while keeping the same image. If re-opening
   the image is required by the workflow, record the new image hash/calibration event.
5. If feasible, include at least two operators to estimate reproducibility between
   observers. Do not discuss measured values between operators during the experiment.
6. The reference operator measures physical length and width independently, ideally in
   random order and without seeing MNIMT outputs. Repeat calliper readings to estimate
   reference repeatability.

## 4. Primary outcomes for each dimension (length and width separately)

For specimen \(i\), let \(m_i\) be the MNIMT value and \(r_i\) the independent reference
mean. Define error \(e_i = m_i - r_i\). Report at least:

- sample count and missing/excluded cases with reasons;
- mean bias \(\bar e\) with 95% confidence interval;
- standard deviation of errors and RMSE;
- mean absolute error and limits of agreement (e.g. Bland–Altman bias ± 1.96 SD with
  confidence intervals), with a plot of error versus mean;
- proportional/systematic bias assessment (e.g. regression/trend of error on reference
  magnitude, interpreted cautiously);
- repeatability: within-operator standard deviation and coefficient of variation across
  repeats; if two operators, between-operator reproducibility and an appropriate
  agreement statistic;
- the fraction of errors within a tolerance chosen **before** data collection from the
  research application, not after seeing results.

For the dataset that motivated the project, also report raw data orientation, whether
any L/W swap rule is used, the number swapped, and summary sensitivity with and without
that rule. Do not reuse `mean(Length_px/Length_mm, ...)` as an independent calibration
accuracy check.

## 5. MNIMT-specific quality observations

- Confirm each exported row's `Image_SHA256` equals the saved source image hash.
- Confirm `Timestamp_UTC`, `Software_Version`, `Scale_px_per_mm` and calibration
  reference fields are populated and plausible.
- Confirm the exported full-precision values match an analysis copy to floating
  precision; keep original CSV unmodified.
- Report how many optional plausibility ranges were declared and how many rows were
  flagged. A flag/within-range status is screening only and is not an accuracy outcome.
- Document any software failure, crash, accidental recalibration attempt, non-positive
  scale rejection, incomplete row or unexpected warning, with the run/version.

## 6. Data integrity and analysis

- Freeze the planned analysis script and sample-size/tolerance choices before opening
  the outcome data. Record amendments with dates and reasons.
- Preserve raw calliper records, original images, unmodified MNIMT CSV exports, the
  analysis script and environment versions. Keep identifiable/confidential raw files
  in access-controlled storage; publish only appropriately de-identified data or an
  approved protocol/summary.
- Do not silently exclude outliers. Predefine exclusion criteria based on data quality
  (e.g. blurred image, lost reference, recording error), retain a flow of included and
  excluded observations, and report sensitivity analyses if exclusions matter.
- No claims of accuracy or uncertainty may be made from the synthetic unit tests alone.
  Results should be reported regardless of whether they favour the software.

## 7. Reporting checklist

Report the exact MNIMT version/commit/build hash, study dates, equipment/calibration,
sampling and sample-size rationale, blinding/randomisation, operators, reference
measurement uncertainty, all outcomes above with confidence intervals, missing data,
deviations from protocol and limitations. Include the analysis code and a data
availability statement. Only after this evidence exists should the validation claim
and final archival DOI release be approved.

## 8. Current status

No empirical accuracy/repeatability study has been performed or supplied to this
repository at the time of writing. Sections 1–7 are a protocol to be executed; they are
not results. The existing automated checks cover software arithmetic and workflow on
synthetic inputs only.
