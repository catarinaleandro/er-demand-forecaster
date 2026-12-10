# Data provenance and access

The submission uses a CSV converted locally from the pinned fastTS RData. The project owner confirmed permission to publish the 27-week validation replay on the live dashboard.

## Source register
| Item | Record before use |
| --- | --- |
| Dataset and provider | University of Iowa Hospitals and Clinics ED hourly arrivals, bundled in `fastTS` |
| Official source URL and version | [Original RData](https://github.com/petersonR/fastTS/blob/9cd20ae6dc2f220b59f5e7b203f1eb53a2c35e0a/data/uihc_ed_arrivals.RData) and [package data documentation](https://rdrr.io/cran/fastTS/man/uihc_ed_arrivals.html) |
| License / data-use agreement | The `fastTS` package declares GPL (>= 3). Confirm dataset-specific redistribution conditions before sharing any extracts. |
| Access | Download the bundled data from the source above. Use it under its applicable terms and team permissions. |
| Redistribution | The project owner confirmed permission to host validation aggregates and forecasts in the live demonstration. Raw source data and final-holdout output files stay local. |
| Coverage | 2013-07-01 through 2018-03-31, UIHC ED, on the source's hour grid. Timezone and daylight-saving conventions remain unverified. |
| Unit and schema | One row records the arrival count and covariates for one hour. See the package data documentation for field definitions. |
| Target | Arrivals per eight-hour shift, 21 shifts issued weekly for a seven-day horizon. |
| Quality | 41,640 hourly rows, zero missing or duplicate hours on the source grid, and 5,205 complete shifts. Hourly arrivals range from 0 to 24. |
| Reproducibility | See the source fingerprint and conversion below. |

## Local storage
Keep permitted inputs in data/raw/ and derived files in data/processed/ locally. Both are ignored. Each authorized teammate obtains data independently through the provider's approved process. Never store credentials, patient identifiers, row-level records, restricted extracts, trained artifacts containing sensitive data, or restricted screenshots in GitHub. Do not send restricted data to AI tools.

If access is unavailable, agree an openly licensed aggregate dataset or clearly labeled synthetic demonstration with the instructor. Synthetic results are not evidence of real hospital performance. Do not silently substitute datasets.

## Evaluation controls
Define chronological development and final holdout periods before evaluation. Select the model, transformations, and settings during development. The frozen evaluation protocol issues a new forecast each week. At each origin, fit and calibrate using only shifts completed by issue time, including completed earlier holdout weeks as they become available. Keep each forecast week's outcomes out of its inputs. Compare models against the pre-specified benchmark on validation. Use the final holdout report to estimate the previously selected boosting model's error and interval coverage. Reserve a fresh period for evaluating any change prompted by holdout results.

## Sharing review
Before every commit inspect staged files and notebook outputs. Share only permitted, disclosure-reviewed aggregates. Document any small-cell suppression required by the provider. .gitignore is a convenience, not an access-control system; it does not remove already tracked files. If restricted material is committed, stop sharing and follow the provider/institution incident process.

## Source fingerprint and export correction

- Original RData SHA-256: `54c45c1854be765ff29e2e40c2c4904a86a810f92a9acf7ecfa5a5faf50fdc06`.
- Its Git blob SHA is `ebf3ef274b7a6a3eb037e1a53f4d0c82b8f40bc1` in the pinned upstream commit.
- The local CSV used in the release check was written by R 4.4.2 with base `write.csv`. SHA-256: `154fac6118b8fb6b80f83129e659d7c67cfb116ef025015f6fd0c52daa158bc8`. See the [conversion command](README.md#reproduce-the-submission).

The earlier spreadsheet matched the RData export on all 16 non-temperature fields. Its `temp` field contained 168 corrupted values after conversion. In each affected cell the spreadsheet retained the digits but lost the decimal point, shifting the magnitude by a factor of 10¹² to 10¹⁴. This is consistent with a decimal/thousands-separator mismatch during import. The weather and final-evaluation commands reject implausible temperatures and direct the user to the verified RData conversion. The original RData contains temperatures between −20 and 84 on the source's scale. The release uses the RData-derived CSV for temperature diagnostics and experiments. Arrival forecasts and staffing scores reproduced because the frozen forecast uses arrival history and calendar features without temperature.
