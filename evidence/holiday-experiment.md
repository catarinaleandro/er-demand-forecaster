# Exploratory holiday feature experiment

The original holdout analysis found larger holiday errors. As an exploratory follow-up to that observation, we tested whether holidays known at issue time improve the forecast using 143 rolling weeks from January 5, 2015 through October 1, 2017. This exploratory rerun included earlier Christmas and Thanksgiving periods. It used 3,003 shifts, including 45 holiday shifts across nine issue weeks. The October 2, 2017 onward holdout was excluded from fitting and scoring for this experiment. Any feature choice based on this follow-up would need an independent future evaluation.

The comparison held the seven-leaf boosting settings, arrival lags, origins, and available target rows fixed. The shared flag combined the dates for Christmas and the day after, Thanksgiving and the day after, New Year's Eve and Day, and Independence Day. The separate variant gave each of those four families its own flag. The flags are computed from the calendar. Their values matched the original source indicators on all rows checked.

| Model | All shifts MAE | Holiday MAE | Christmas and day after MAE |
| --- | ---: | ---: | ---: |
| Weekday-and-shift average | 6.273 | 10.379 | 11.255 |
| Original seven-leaf boosting | 6.173 | 10.319 | 10.869 |
| Boosting with one shared holiday flag | 6.155 | 9.560 | 10.059 |
| Boosting with four separate holiday flags | 6.173 | 10.319 | 10.869 |

Errors are in arrivals per shift. The shared flag reduced MAE by 7.35% on the 45 holiday shifts and by 0.30% overall, relative to the matched boosting model. The Christmas subset contains 12 shifts across two Christmas periods. The separate flags yielded identical predictions to original boosting under these settings. Each separate family had fewer than 30 flagged shifts in the available pre-holdout history, below the existing minimum leaf size for a pure holiday split.

The shared flag is worth carrying forward as an exploratory candidate. The holiday sample is small and the existing final holdout had already been examined when we chose to investigate holidays. Use a fresh later period to confirm an improvement before changing the dashboard default. This experiment did not evaluate a new staffing policy.

```bash
OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 python src/holiday_experiment.py data/raw/uihc_ed_arrivals.csv --output data/processed/holiday-experiment
```

The recorded run used the matching local CSV export. Implementation and verification were prepared with Codex for Catarina. Team review is pending.
