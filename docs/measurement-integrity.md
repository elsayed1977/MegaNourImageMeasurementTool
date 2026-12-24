# Measurement integrity: an unverified working note

> **Status: UNVERIFIED DRAFT — NOT FOR CITATION AS EVIDENCE (checked 2026-12-22).**
>
> This page is retained from an internal research working record to explain the
> motivation for better measurement controls. It is **not** a validated case report.
> The repository includes neither the raw measurements nor an analysis script that
> would allow its numbers or causal claims to be reproduced. The internal record does
> describe a calibration error and a re-measurement effort; the summary below cannot be
> independently checked from GitHub. The previously stated numbers are also internally
> inconsistent (see §2). Do not use this page as proof of an accuracy claim, as a
> validated result, or as evidence that the tool itself detected the problem.

> **Implementation note (24 December 2026):** the corrected 0.244.0 candidate
> implements optional, dimension-specific range flags as a screening aid, recorded in
> each export row. This does **not** validate the numerical narrative below and does not
> turn the range check into proof of accuracy. The 25–45 mm versus 22.34 mm
> inconsistency remains unresolved until the raw data and analysis are audited.

## 1. Purpose

The working note argues for separating raw pixel observations from calibrated physical
values and for checking results against information independent of the calibration
calculation. That methodological point remains worth testing. It is different from
claiming that the v0.243 desktop software already implements such controls; it does not
(§4).

## 2. What the internal record reports — and why it is not yet evidence

The internal working record describes garlic-clove measurements from an earlier
measurement campaign. Its reported figures are reproduced **only as unverified claims
to be checked**, not as established results:

| Item | Earlier export (reported, unverified) | Later "corrected" compilation (reported, unverified) |
|---|---:|---:|
| Cloves | 5,133 | 5,311 |
| Scale representation | one constant per file, reported as 5.67 px/mm | column described as per image, around 5.58 px/mm |
| Median length (mm) | 13.23 | 27.33 |
| Median width (mm) | 6.26 | 12.11 |
| Values shorter than 20 mm | 68.0% | 12.2% |

The record also says that one treatment had a mean reported length of 6.75 mm in the
affected export versus 22.34 mm in the corrected compilation, and states that the
botanical length range for the cultivar is **25–45 mm**.

### The internal inconsistency

A mean of 22.34 mm is **below** the stated lower bound of a 25 mm hard acceptance range.
If every accepted clove were at least 25 mm long, their arithmetic mean could not be
22.34 mm. Moreover, a reported 12.2% of corrected values below 20 mm would all lie
outside a 25–45 mm range, before even counting values between 20 and 25 mm. Therefore at
least one of the following must be true:

- the "corrected" compilation still contains measurements outside the proposed range;
- 25–45 mm is not a hard per-clove acceptance range (for example, it may refer to a
  different population, a typical interval, or a subset); or
- a reported number or label is wrong.

This is a documentary and numerical inconsistency, not proof of what the raw data
contain. Resolving it requires the actual data, the exact inclusion/exclusion rules, the
code that produced each table and descriptive statistics, and a pre-specified definition
of the plausibility interval. Until then the table above must not be cited as a
corrected validated dataset and "22.34 mm is logical because it lies in 25–45 mm" would
be arithmetically false.

The record also mentions a different measurement/selection result before and after the
correction (for example a first-clove pixel length changing from about 41.79 to 177.26),
which suggests more happened than multiplying exported values by another factor. A
reproducible pipeline is needed to say how much of the change came from re-measurement,
which images or rows were selected, and how missing cases were handled. Those details
are absent from the public repository.

## 3. Why recomputing a scale from exported pairs is circular

The mathematical criticism of the following operation is valid when the values came
from the same measurement and calibration:

```
scale_estimated = mean(Length_px / Length_mm, Width_px / Width_mm)
```

If the program originally wrote `Length_mm = Length_px / scale_original`, then

```
Length_px / Length_mm = scale_original
```

and the average reproduces the original scale whether that scale was correct or wrong.
It is a self-consistency identity, not an independent calibration check. The same issue
applies to comparing two columns derived from one another: perfect agreement does not
show that either matches the physical object.

An independent check instead requires external information, for example a calibrated
reference at the image plane, an independent instrument such as a calliper, or a
validation sample with documented ground truth. A biological "plausible range" can flag
impossible values or gross errors, but it is only a screening heuristic: a value can be
biologically plausible and still biased, and a value outside the chosen range can be a
real small specimen rather than a scale error. The range and its rationale must be
defined in advance and its sensitivity reported. This paragraph is the methodological
principle; no empirical performance of these checks is demonstrated by this repository.

## 4. What the audited v0.243 desktop build actually implements

Static inspection of the shipped source found the following. It did **not** find the
controls that earlier revisions of this page attributed to the tool.

| Proposed control | Finding in v0.243 |
|---|---|
| Physical-plausibility check on every derived dimension | Not found. No range input, flagged column, out-of-range report or equivalent control was present in the shipped source. |
| Calibration stored per image | Not implemented as described. One mutable `scale_factor` (default 1.0, unit `pixels`) is shared in the session and is not visibly reset when a new image loads. |
| Image fingerprint, timestamp, software version and interval in every export | Not found. The source contains no MD5 hashing, timestamp field or version-tagged provenance group. |
| Pixel and calibrated values exported separately | Columns for both pixel and calibrated dimensions are present in the CSV exported from the table. |
| No silent data loss; export count asserted against memory | No assertion of this kind was found. Export reads the GUI table; displayed values are rounded. |
| Accurate automatic contour/AI analysis | Automatic detection is nonfunctional because several called methods/attributes do not exist. The measurements in v0.243 are manual two-point measurements. |

Any plausibility inspection reported in the internal narrative was therefore an
external analysis step, not a validated feature of the v0.243 program. It should be
documented in Methods with its code/version and not attributed to software that does
not contain it.

## 5. What would make this note citable evidence

1. Preserve the raw exports and define the provenance of each file, including software
   version/build and which image each row belongs to. Publish a de-identified analytic
   dataset or a reproducible synthetic reconstruction if raw data cannot be shared.
2. State the calibration equation and units explicitly; verify that pixel inputs and
   millimetre outputs are paired and that per-file versus per-image scale labels match
   the generating code.
3. Define the botanical or physical acceptance range in advance and report how many
   values fall outside it at each stage. Reconcile the 25–45 mm range with the corrected
   mean of 22.34 mm and the reported 12.2% below 20 mm.
4. Provide the complete correction and analysis scripts, deterministic environment and
   output checksums so every number in the table can be regenerated from the input.
5. Report independent accuracy and repeatability: compare measurements with a reference
   instrument on a defined sample, with blinding/randomisation where appropriate, and
   quantify bias, limits of agreement and observer contribution rather than asserting an
   approximate click uncertainty.
6. Revise this draft with audited numbers, or withdraw the case report if the evidence
   cannot be made available. No "accompanying technical note" has an identifiable
   citation or DOI in this repository, and the earlier claim of validation on 5,311
   cloves was not supported by code, data or analysis here.

## 6. Citation status

There is **no DOI for this note or for the software**. This draft must not be cited as
proof of measurement-accuracy claims. See
[`publication-status.md`](publication-status.md) for the release gate.
