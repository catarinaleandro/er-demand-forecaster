# Week 10 evidence

## Iowa data and seasonal baselines

The audit found 41,640 hourly rows, 5,205 complete shifts, and zero missing or duplicate hours on the source hour grid. See [data provenance](../../DATA.md) for the workbook and export fingerprints, temperature discrepancy, and timezone limitation.

We issued a seven-day forecast each Monday starting January 2, 2017 and scored 39 weeks through October 1, 2017 inclusive. The initial history ends January 1, 2017. At each issue date, the weekday-and-shift average uses all complete shifts observed before that date. The seasonal naive forecast uses the corresponding shift exactly seven days before the target. Both baselines were scored on the same 819 shifts.

| Validation baseline | MAE | RMSE | Scored shifts |
| --- | ---: | ---: | ---: |
| Historical average by weekday and shift | 6.275 | 7.949 | 819 |
| Same shift one week earlier | 8.424 | 10.643 | 819 |

Errors are in arrivals per eight-hour shift. The weekday-and-shift average is the validation benchmark for the first regression. October 2, 2017 through March 31, 2018 is reserved for final evaluation. Weekly holdout scoring can use the 25 full forecast weeks and report the final six days as outside the complete-horizon window.

The workbook and CSV runs generated identical forecasts and scores. Missing and duplicate hours were injected into a copy to check affected shift exclusion. Changing arrivals on and after a forecast issue date left both forecasts identical. The workbook run used Python 3.12.14, pandas 2.2.3, NumPy 2.3.5, and openpyxl 3.1.5. See the [run command](../../README.md#reproduce-the-submission).

Implementation and validation runs were prepared with Codex for Catarina. Team review is pending.
