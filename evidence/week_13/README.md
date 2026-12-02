# Week 13 evidence

## Prediction intervals and high-demand shifts

We evaluated central 80% prediction intervals around the leading weekday-and-shift baseline and seven-leaf boosting forecast. For residual intervals, we used the empirical 10th and 90th percentiles of signed out-of-sample errors observed by the current forecast issue time. The first 12 weekly origins accumulated calibration errors. The residual distribution then expanded each week, using shifts whose eight-hour observation period had ended. The quantiles were pooled across shift types and lead days.

For direct quantile boosting, we fitted two separate models using the seven-leaf configuration and quantile losses at 0.10 and 0.90. Each model used only earlier observations. All lower bounds were constrained to be nonnegative. There were zero crossed direct quantile bounds across the full validation run.

We compared all three intervals on the same 567 shifts across 27 origins, March 27 through October 1, 2017. High demand was defined as at least 77 observed arrivals in an eight-hour shift, using the rounded-up 90th percentile of shift arrivals before January 2, 2017. The interval sample contained 83 high-demand shifts. The cutoff defines this retrospective diagnostic and does not represent a staffing trigger.

| Interval | Overall coverage | Mean width | Mean pinball loss | Overall above upper bound | High demand above upper bound |
| --- | ---: | ---: | ---: | ---: | ---: |
| Weekday-and-shift mean with residual calibration | 80.6% | 19.68 | 1.329 | 11.1% | 61.4% |
| Seven-leaf boosting with residual calibration | 80.8% | 19.50 | 1.343 | 9.7% | 53.0% |
| Direct quantile boosting | 79.2% | 19.63 | 1.315 | 11.3% | 49.4% |

Width is in arrivals per eight-hour shift. Mean pinball loss averages the losses for the lower and upper bounds. Coverage is empirical on rolling forecasts.

| Point forecast on high-demand shifts | MAE | Underprediction rate |
| --- | ---: | ---: |
| Weekday-and-shift mean | 13.18 | 100% |
| Seven-leaf boosting | 10.74 | 100% |

Boosting reduced the average shortfall on this retrospectively selected high-demand group by 2.43 arrivals per shift. The residual-calibrated boosting interval is the primary band candidate for the historical demo because it covered 80.8% overall, had the narrowest mean width, and had the lowest overall upper-bound miss rate. Direct quantile boosting had the lowest pinball loss and the fewest upper misses among the high-demand shifts. Both interval methods missed roughly half of the largest observed demand shifts, so the dashboard should make the high-demand failure visible.

The workbook run reproduced both point forecast series. Tests verified that changing arrivals after issue time left the issued bounds unchanged. The final holdout begins October 2, 2017 and was excluded from scoring. See the [reproduction command](../../README.md#local-setup). Implementation and validation were prepared with Codex for Catarina. Team review is pending.
