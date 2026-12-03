# Exploratory temperature feature experiment

On the same 143 rolling pre-holdout weeks as the [holiday experiment](holiday-experiment.md), we compared the shared holiday model with and without two weather predictors. These were the mean temperature during the corresponding shift one week earlier and the average of the corresponding shifts over the previous four weeks. We used the temperature column from a CSV converted directly from the pinned RData source. This rerun corrects the earlier workbook conversion, which corrupted 168 temperature values. A shift was eligible for temperature features when all eight hourly observations were present.

The same-shift one-week lag finishes by issue time even for the last forecast shift on day seven. The control model used the same eligible training and scoring rows. Altering temperatures at and after one forecast issue time left every temperature input for that 21-shift forecast identical. Observed target-shift temperature was used only to group residuals after scoring. Cold and hot cutoffs were the 10th and 90th percentiles of observed shift temperatures before the experiment began.

| Evaluation slice | Scored shifts | Holiday model MAE | Holiday model + past temperatures MAE |
| --- | ---: | ---: | ---: |
| All shifts | 3,003 | 6.155 | 6.170 |
| Coldest historical decile | 142 | 5.863 | 5.828 |
| Hottest historical decile | 339 | 6.476 | 6.482 |

MAE is in arrivals per eight-hour shift. The saved control forecasts matched exactly. Lagged temperatures did not improve overall accuracy in this comparison. The small differences in temperature subgroups are descriptive. This experiment evaluated past temperatures. Archived weather forecasts issued before the ER forecast would be a different input to evaluate separately.

```bash
OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 python src/weather_experiment.py data/raw/uihc_ed_arrivals.csv --output data/processed/weather-experiment
```

The existing final holdout and deployed dashboard were unchanged. Implementation and verification were prepared with Codex for Catarina. Team review is pending.
