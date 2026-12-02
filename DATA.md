# Data provenance and access

Status: the Iowa workbook and its CSV export were audited locally and used for historical baseline validation. Redistribution verification is pending.

## Source register
| Item | Record before use |
| --- | --- |
| Dataset and provider | University of Iowa Hospitals and Clinics ED hourly arrivals, bundled in `fastTS` |
| Official source URL and version | [Original RData](https://github.com/petersonR/fastTS/blob/main/data/uihc_ed_arrivals.RData) and [package data documentation](https://rdrr.io/cran/fastTS/man/uihc_ed_arrivals.html) |
| License / data-use agreement | The `fastTS` package declares GPL (>= 3). Confirm dataset-specific redistribution conditions before sharing any extracts. |
| Access approval | Record who may access, approval date, and required training |
| Redistribution | Unverified; do not upload source data |
| Coverage | 2013-07-01 through 2018-03-31, UIHC ED, on the source's hour grid. Timezone and daylight-saving conventions remain unverified. |
| Unit and schema | Row meaning, field definitions, units, timestamp semantics |
| Target | Arrivals per eight-hour shift, 21 shifts issued weekly for a seven-day horizon. |
| Quality | 41,640 hourly rows, zero missing or duplicate hours on the source grid, and 5,205 complete shifts. Hourly arrivals range from 0 to 24. |
| Reproducibility | Retrieval date, source version, local checksum, preprocessing commit |

## Local storage
Keep permitted inputs in data/raw/ and derived files in data/processed/ locally. Both are ignored. Each authorized teammate obtains data independently through the provider's approved process. Never store credentials, patient identifiers, row-level records, restricted extracts, trained artifacts containing sensitive data, or restricted screenshots in GitHub. Do not send restricted data to AI tools.

If access is unavailable, agree an openly licensed aggregate dataset or clearly labeled synthetic demonstration with the instructor. Synthetic results are not evidence of real hospital performance. Do not silently substitute datasets.

## Evaluation controls
Use chronological training, validation, and untouched test periods; record exact boundaries. Fit transformations on training data only. Lag and rolling features must use information available at forecast time. Record missing-data handling and any embargo needed for overlapping horizons. Tune on validation data, not the test set. Report MAE and RMSE against seasonal-naive baselines; define any additional metric before use.

## Sharing review
Before every commit inspect staged files and notebook outputs. Share only permitted, disclosure-reviewed aggregates. Document any small-cell suppression required by the provider. .gitignore is a convenience, not an access-control system; it does not remove already tracked files. If restricted material is committed, stop sharing and follow the provider/institution incident process.

## Local copies

The audited workbook and CSV agree in all 16 non-temperature fields across 41,640 rows. The CSV `temp` field differs from the workbook in 168 rows after accounting for numeric precision. Use the workbook or original RData if evaluating weather features. The baselines use arrival counts and calendar timestamps.

Audited workbook SHA-256: `3072b7376bde9c1f71e71a01309f72f9f6317c4b397ed03d319645fc7e84fb8a`.

Audited CSV SHA-256: `3440077b095f7ce6137ab7c53f1378541e1ef57167298963face67201853a617`.
