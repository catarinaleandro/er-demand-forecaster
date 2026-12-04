# Week 14 evidence

## Historical dashboard

The historical view uses the residual-calibrated intervals from Week 13. The selected week displays 21 eight-hour shifts with the point forecast, lower and upper prediction bounds, and observed arrivals. Users can switch between boosting and the weekday-and-shift baseline. A table exposes the same chart values.

The staffing controls use the three capacities and four cost ratios tested in the simulation. Four policies are ranked by relative cost for the selected week and for all 567 validation shifts. The dashboard shows the high-demand upper-bound misses and describes the cost units and capacity assumption. The generated view contains only the available validation origins, March 27 through September 25, 2017. The dashboard uses validation outcomes. The final holdout is reported separately below.

The HTML export was generated from the validation interval CSV. Automated checks verified that all 27 week choices expose 21 shifts and that model, week, capacity, and cost changes update the expected table or chart state. The default simulation reproduced the boosting point policy cost of 599.4. At capacity 12, changing the cost ratio from 3:1 to 5:1 changed the leading policy from the weekday-and-shift point forecast to the boosting point forecast. These checks ran on the data and with a simulated DOM. The live Streamlit launcher and visual browser layout still need a run on the presentation machine.

See the [run and offline export commands](../../README.md#reproduce-the-submission). Keep the generated HTML local because it includes shift-level validation outcomes. Implementation and verification were prepared with Codex for Catarina. Team review is pending.

## Final holdout and robustness

The frozen comparison evaluated the weekday-and-shift average and seven-leaf gradient boosting, their rolling residual 80% intervals, and the same point and upper-bound staffing rules used on validation. Models were refit on the expanding history available at each issue date. Residual calibration was seeded from validation and incorporated only completed shifts before each forecast issue time. The high-demand cutoff remained 77 arrivals, set before the validation period. The comparison used 25 complete forecast weeks, October 2, 2017 through March 25, 2018, totaling 525 eight-hour shifts. The final six observed days were outside the complete seven-day forecast window. The model settings and staffing policies were fixed before scoring.

| Holdout model | MAE | RMSE | Seasonal MASE | Weekly MAE SD | 80% interval coverage | Mean interval width |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Weekday-and-shift average | 6.414 | 8.385 | 0.751 | 1.297 | 76.0% | 19.93 |
| Seven-leaf boosting | 6.517 | 8.406 | 0.763 | 1.202 | 78.3% | 20.00 |

MAE, RMSE, and width are in arrivals per shift. Seasonal MASE divides holdout MAE by the mean absolute same-shift, prior-week difference in pre-holdout data. Boosting won 12 of 25 paired weeks. Its weekly MAE was higher by 0.103 arrivals on average with a sample standard deviation of 0.367. The validation improvement did not reproduce on the later period. The weekday-and-shift average has stronger evidence as the default point forecast, and both interval methods fell below nominal holdout coverage.

Among 57 shifts with at least 77 observed arrivals, point-forecast MAE was 11.62 for the baseline and 11.53 for boosting. The corresponding upper bounds were exceeded on 47.4% and 56.1% of those shifts. The two methods retain a peak-demand weakness. Holiday MAE was near 10 arrivals per shift for both models across 18 shifts. Game-day, historical cold and hot decile, and high-arrival subgroup metrics are produced by the script. Observed temperatures are used solely for that retrospective diagnostic.

At 10 assumed arrivals per physician and a 3:1 shortage cost, the boosting point rule had simulated cost 580.7 versus 582.5 for the baseline point rule. It used 37 more physician-shifts and produced 97 fewer arrivals above capacity. This is a 0.3% cost difference under hypothetical assumptions. The same parameter grid is included in the generated staffing metrics.

### Missing arrivals fallback

On the September 25 validation origin, removing one hourly input from the prior week triggered one fallback. Removing all 168 hourly observations from that week triggered 21 fallbacks. Both replays produced all 21 point forecasts and intervals. The fallback uses the weekday-and-shift point forecast and its calibrated interval whenever the boosting forecast is unavailable. Test-week MAE was 6.82 with complete history, 6.89 with one missing hour, and 6.84 with a missing week. This is one injected outage example. The holdout had no fallback events on the supplied complete data.

The pinned RData-derived CSV reproduced point MAE, interval coverage, fallback checks, and staffing metrics. It corrects the earlier spreadsheet's temperature diagnostics. The final holdout contains only one shift above the pre-validation hot-decile cutoff when the original temperatures are used. See the [run command](../../README.md#reproduce-the-submission). Implementation and verification were prepared with Codex for Catarina. Team review is pending.

## Forecast limitations and next tests

### What the evaluation showed

We compared seasonal baselines, Poisson regression, random forest, and gradient boosting during validation. Boosting performed best during validation, but the **weekday-and-shift average** had the lowest mean absolute error in the final holdout comparison: **6.41 arrivals per eight-hour shift**, compared with **6.52** for boosting. The average captures recurring demand patterns, and boosting’s validation advantage did not carry over to the holdout. Based on that result, we would keep the weekday-and-shift average as the default. [Final holdout results](#final-holdout-and-robustness)

Both finalists struggled on unusually busy shifts. On the 57 holdout shifts with at least 77 arrivals, the average absolute error was about 12 arrivals for both models. Their nominal 80% prediction intervals covered **76% of all shifts for the baseline** and **78% for boosting**. On high-demand shifts, actual arrivals exceeded the upper bound **47% of the time for the baseline** and **56% for boosting**. The project uses data from one emergency department from 2013 to 2018. We would request a recent extract of the same hourly arrival counts to see whether these weaknesses persist under current conditions. [Project data audit](../../DATA.md)

### What we would test next

- **Recent arrivals by mode.** We would request hourly counts split by ambulance and walk-in arrivals, if available. We would test whether recent changes in either group help predict busy shifts beyond what the total counts already tell us.
- **Planned changes in local care access.** We would request dated records of changes such as scheduled ambulance rerouting or nearby urgent-care closures. We would test whether changes known when a forecast was issued help explain shifts that turn out busier than usual.
- **Archived weather forecasts.** The original dataset contains temperatures actually recorded each hour, and the project already tested using past temperatures. In the next experiment, a forecast issued on Monday for Friday’s arrivals would use **Monday’s weather prediction for Friday**. This would test whether advance notice of severe weather helps predict departures from the usual demand pattern. [Dataset documentation](https://cran.r-project.org/web/packages/fastTS/refman/fastTS.html#uihc_ed_arrivals) · [Project experiments](https://github.com/catarinaleandro/er-demand-forecaster/pull/1)

These features could help with demand peaks that have a signal available in advance. We would test each feature individually on the same rolling seven-day forecast windows, comparing it with the seasonal baseline and with the same model without that feature. We would also test recalibrating the prediction intervals on recent data. We would compare overall error, error on high-demand shifts, and how often actual arrivals exceed the upper bound. We would report interval width alongside coverage and confirm any gains on a later period reserved for final testing.

### What the dashboard demonstrates

The dashboard shows how arrival forecasts can support **ED staffing and capacity planning**. In a historical replay, users can see how expected demand and uncertainty vary across shifts, compare forecasts with actual arrivals, and explore how different physician coverage levels affect estimated capacity shortfalls.

The staffing scenarios are illustrative. Before using the dashboard for operational planning, ED medical and staffing leadership would need to validate it on recent local data and review the coverage assumptions against actual workload, including staffing hours, patient acuity, and patients waiting for inpatient beds. UI Health Care would confirm the required reviewers and approve any operational use through its internal review process. [UI Health Care guidance](https://ai.uiowa.edu/ai-clinical-settings)
