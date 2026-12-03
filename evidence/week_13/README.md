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

The workbook run reproduced both point forecast series. Tests verified that changing arrivals after issue time left the issued bounds unchanged. The final holdout begins October 2, 2017 and was excluded from scoring. See the [reproduction command](../../README.md#reproduce-the-submission). Implementation and validation were prepared with Codex for Catarina. Team review is pending.

## Historical staffing simulation

We compared four policies on the same 567 validation shifts across 27 weekly forecast origins. Each policy took either the point forecast or the calibrated interval's upper bound from one of the two leading models. The policy divided that forecast by assumed arrivals per physician-shift and rounded up. After setting the simulated roster, we compared its capacity with observed arrivals. There was no observed roster or throughput measure to estimate actual physician capacity.

The primary illustrative scenario assumes 10 arrivals per physician-shift and a 3:1 cost ratio for shortage versus unused capacity. We also tested 8 and 12 arrivals per physician-shift and ratios of 1:1, 2:1, and 5:1. Relative cost is the cost ratio times arrivals above capacity plus unused arrival capacity, divided by assumed arrivals per physician-shift. It is expressed in capacity-equivalent units with the cost of one entirely unused physician-shift set to one. Excess whole physician-shifts are reported separately by comparing each simulated roster with the roster that would exactly cover observed arrivals after rounding up.

| Policy at capacity 10 and ratio 3:1 | Total physician-shifts | Shifts with shortages | Arrivals above capacity | Excess whole physician-shifts | Relative cost |
| --- | ---: | ---: | ---: | ---: | ---: |
| Boosting point estimate | 3,412 | 141 | 821 | 180 | 599.4 |
| Weekday-and-shift point estimate | 3,267 | 194 | 1,284 | 110 | 639.6 |
| Weekday-and-shift upper bound | 3,900 | 27 | 109 | 537 | 802.6 |
| Boosting upper bound | 3,997 | 18 | 70 | 624 | 884.0 |

At the primary assumptions, the boosting point estimate reduced simulated relative cost by 6.3% and arrivals above capacity by 36.1% versus the baseline point estimate, while using 145 more physician-shifts. On the 83 high-demand shifts, switching from the boosting point estimate to its upper bound reduced shifts with shortages from 66 to 15, and arrivals above capacity from 513 to 62.

At a 3:1 ratio, the boosting point estimate had the lowest relative cost at capacities of 8 and 10. The weekday-and-shift point estimate won at capacity 12. At 1:1 the baseline point estimate won at all three capacities, and at 5:1 the boosting point estimate won at all three. The upper-bound policies reduced simulated shortages and had higher costs across this grid than the lowest-cost point estimate in each scenario.

This exercise models arrivals against hypothetical capacity within individual eight-hour shifts. It does not measure actual staffing needs, untreated patients, waiting times, clinical outcomes, or cross-shift queues. The final holdout remains reserved. See the [reproduction command](../../README.md#reproduce-the-submission). Implementation and validation were prepared with Codex for Catarina. Team review is pending.
