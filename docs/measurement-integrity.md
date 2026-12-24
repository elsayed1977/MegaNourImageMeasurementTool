# Measurement integrity: internally re-audited working note

> **Status: INTERNALLY RE-AUDITED WORKING NOTE — NOT INDEPENDENTLY VALIDATED OR FOR CITATION AS ACCURACY PROOF (24 December 2026).**
>
> The aggregate figures below were recomputed read-only from measurement files held by
> the author. The audit reproduced the counts and descriptive statistics on the
> available files and clarified what the "corrected" compilation is. It does **not**
> establish physical measurement accuracy. The raw data and the complete original
> analysis pipeline are not deposited in this repository, so external readers cannot
> reproduce the audit from GitHub alone. No independent accuracy/validation study is
> claimed.

This page explains the measurement-integrity motivation for MNIMT. It previously
carried an internal draft with unreconciled numbers; this revision records what the
24 December 2026 audit established and what remains unresolved.

## 1. Purpose and what changed in the software

The methodological principle is sound: separate raw pixel observations from calibrated
physical values, record the original calibration, and check outcomes against information
independent of the calibration arithmetic. The corrected **0.244.0 candidate** implements
optional dimension-specific range flags as a screening aid and records the applied
calibration and provenance in every row. A flag is not proof of accuracy, and the
software cannot repair an undocumented data-selection or measurement protocol.

The audited legacy v0.243 desktop source did not implement these integrity controls
(§5). The new implementation does not retroactively become the software that produced
the historical measurements.

## 2. Aggregates reproduced from the available files

| Item | Earlier export | Final `Master_DataFrame_Fresh.xlsx` |
|---|---:|---:|
| Rows / garlic-clove measurements | 5,133 | 5,311 |
| Mean length (mm) | 16.8408 | **27.9720** |
| Median length (mm) | 13.2327 | **27.3300** |
| Mean width (mm) | 7.8389 | **12.8037** |
| Median width (mm) | 6.2645 | **12.1100** |
| Length below 20 mm | 67.991% | **12.201%** |
| Length below 25 mm | 78.453% | **37.112%** |
| Length within [25, 45] mm | — | **60.874%** |
| Length above 45 mm | — | **2.015%** |

For the final file the standard deviation of length is 7.297 mm, the range is
9.18–72.81 mm, the interquartile range is 22.82–32.405 mm, and there are no missing,
non-positive or non-finite values in the five measurement columns. There are 45 source
files and 5,311 unique `(Source_File, ID)` keys.

**Clarification of the 22.34 mm figure.** It is not the mean of the whole corrected
compilation. It is the mean of one treatment/grade file, `V1A1G1`:

| V1A1G1 statistic | Value |
|---|---:|
| Measurements | 345 (earlier export: 282) |
| Mean length (mm) | **22.3424** (earlier export: 6.7504) |
| Standard deviation (mm) | 5.0640 |
| Median (mm) | 22.27 |
| Range (mm) | 11.08–37.34 |
| Below 25 mm | **72.464%** |
| Within [25, 45] mm | 27.536% |

## 3. The 25–45 mm range cannot be a hard per-clove acceptance range

A hard lower bound of 25 mm is arithmetically incompatible with a group mean of
22.34 mm and with 72.464% of that group's 345 values lying below 25 mm. At the level of
the whole corrected compilation, 37.112% of values lie below 25 mm and 2.015% above
45 mm. Thus the claim "22.34 mm is logical because it lies in 25–45 mm" is false, and
the proposed interval cannot simultaneously be a strict acceptance range for every
measured clove and describe this dataset.

Before any scientific use, one of these must be established from an external agronomic
source: (a) 25–45 mm is a non-exclusive reference/typical range for a different
population; or (b) the compilation still contains many values outside the intended
range and requires investigation. A plausibility range must be chosen and justified in
advance; it is a screening heuristic, not an accuracy certificate.

## 4. What the internal audit established about provenance

1. **The final numbers are an exact aggregate of a later re-measurement export, not an
   algebraic rescaling of the old rows.** The old 5,133-row export and the new
   19-column export (5,311 rows in `DATA2/V#A#/...G#.csv`, timestamped 8–13 January
   2026) have different pixel lengths. For V1A1G1 the first-clove `Length_px` is 41.79
   in the old export and 177.26 in the new export. Row counts changed in 39 of 45 files:
   21 increased and 18 decreased, net +178. The protocol that selected/re-measured cloves
   and excluded/included cases is not documented in the public repository.
2. **Internal lineage was reproduced exactly.** All 45 new raw exports have the expected
   19-column header and total 5,311 rows. The six-column `NEWDATA2` files retain the
   exported `Length_px`, `Length_mm`, `Width_px`, `Width_mm` exactly (maximum absolute
   difference 0.0). `AnalysisResults` and the final `Fresh` workbook match those rows
   after the transformation in item 3, with 5,311/5,311 rows matched and zero numeric
   difference in the five measurement fields.
3. **A dimension-swap rule affects 55 rows (1.036%).** The analysis script swaps length
   and width when raw `Width_px > Length_px` in 55 of 5,311 rows across 26 files. Before
   the swap the weighted mean px-based lengths/widths are 27.8882/12.8875 mm; after the
   final workbook shows 27.9720/12.8037 mm. The rule may be defensible, but its rationale,
   impact on individual grading and sensitivity with/without the rule must be documented.
4. **The published `scale_px_per_mm` column is a post-hoc derived quantity, not an
   original per-image calibration log.** It equals
   `mean(Length_px/Length_mm, Width_px/Width_mm)` to floating precision from already
   exported, two-decimal-rounded values. Its value differs per row (all 345 values in
   V1A1G1 are unique; no file has a constant value), reflecting the calculation/rounding
   rather than a recorded image-level calibration event. It must be labelled as a
   reconstructed row-level estimate, not independent evidence that calibration was right.
5. **The old workbook name is misleading.** `Master_DataFrame_Corrected.xlsx` still holds
   5,133 old rows; its `Length_mm_corrected` and `Width_mm_corrected` equal the original
   columns exactly. The final audited compilation is `Master_DataFrame_Fresh.xlsx`.

The internal audit is aggregate-only; raw records and images are not included here.
Hashes of the audited files and a reproducible local audit script are held with the
author's private review records.

## 5. Why recomputing a scale from exported pairs is not independent validation

If the program originally wrote `Length_mm = Length_px / scale_original`, then

```
mean(Length_px / Length_mm, Width_px / Width_mm)
```

reproduces the original scale whether it was correct or wrong. The identity in item 4
is therefore self-consistency, not a calibration check. An independent check requires
external information: a traceable reference at the object plane, an independent
instrument such as a calibrated calliper, repeated readings and a pre-specified
comparison that quantifies bias, repeatability and limits of agreement.

## 6. What the audited v0.243 desktop build implements

| Proposed legacy control | Finding in the shipped v0.243 source |
|---|---|
| Plausibility check/flag per derived dimension | Not found in the shipped source; any such checking was an external analysis step. |
| Calibration stored per image | Not implemented. One mutable scale (default 1.0, unit pixels) is shared by the session and not visibly reset on image change. |
| SHA-256/MD5, timestamp, version provenance | Not found. |
| Pixel and calibrated values exported separately | Present, but export reads rounded GUI table text. |
| Count assertion/no silent loss | Not found. |
| Reliable automatic detection | Not functional; measurements are manual two-point measurements. |

MNIMT 0.244.0 implements the controls in the new code path, documented with tests.
The historical v0.243 file remains archived unchanged for reproducibility of the old
software, not as a validated analysis solution.

## 7. What is required before citing this case as validated evidence

1. Preserve the original old and new exports read-only with hashes; document the
   re-measurement dates, selection/exclusion criteria and operator protocol, and why
   counts changed in both directions in 39 files.
2. Justify or remove the automatic L/W swap; report grading and summary sensitivity.
3. Relabel the reconstructed scale honestly or recover the original per-image reference
   measurements/calibration logs. Quantify rounding uncertainty.
4. Correct the scientific narrative: 22.34 mm is one group's mean, overall mean is
   27.972 mm, and 25–45 mm is not a hard range satisfied by the final data.
5. Deposit a de-identified reproducible analysis or an approved aggregate protocol;
   publish code version/checksums without exposing sensitive raw images/records.
6. Conduct the independent accuracy/repeatability study. Only then can accuracy or
   uncertainty be claimed. The present audit verifies arithmetic and file lineage, not
   physical truth.

## 8. Citation status

This note itself is an internally audited working record, not a peer-reviewed validated
result and not proof of measurement accuracy. The software has an archival research
pre-release DOI, [10.5281/zenodo.25615582](https://doi.org/10.5281/zenodo.25615582)
(concept DOI `10.5281/zenodo.25615581`), but that DOI records the software artifact and
does **not** validate the measurement-integrity numbers or accuracy claims in this note.
See [`publication-status.md`](publication-status.md) and the candidate implementation in
[`architecture.md`](architecture.md).
