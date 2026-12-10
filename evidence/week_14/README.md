# Week 14 evidence

## Historical dashboard

The historical view uses the residual-calibrated intervals from Week 13. The selected week displays 21 eight-hour shifts with the point forecast and prediction bounds. Historical replay reveals the observed arrivals for those shifts. Users can switch between boosting and the weekday-and-shift baseline. A table exposes the same chart values.

The staffing controls use the three capacities and four cost ratios tested in the simulation. Four policies are ranked by relative cost for the selected week and for all 567 validation shifts. The dashboard shows the high-demand upper-bound misses and describes the cost units and capacity assumption. The generated view contains only the available validation origins, March 27 through September 25, 2017. The dashboard uses validation outcomes. The final holdout is reported separately below.

The HTML export was generated from the validation interval CSV. Automated checks verified that all 27 week choices expose 21 shifts and that model, week, capacity, and cost changes update the expected table or chart state. The default simulation reproduced the boosting point policy cost of 599.4. At capacity 12, changing the cost ratio from 3:1 to 5:1 changed the leading policy from the weekday-and-shift point forecast to the boosting point forecast. These checks ran on the data and with a simulated DOM. The live Streamlit launcher and visual browser layout still need a run on the presentation machine.

See the [run and offline export commands](../../README.md#reproduce-the-submission). Keep the generated HTML local because it includes shift-level validation outcomes. Implementation and verification were prepared with Codex for Catarina. Team review is pending.

## Final holdout and robustness

Validation selected seven-leaf gradient boosting as the final candidate (6.136 validation MAE versus 6.275 for the pre-specified weekday-and-shift benchmark over 39 weeks). The frozen holdout evaluation ran the selected candidate and the benchmark with their rolling residual 80% intervals and the pre-specified staffing rules. The validation-selected candidate's final holdout MAE was **6.517 arrivals per shift over 525 shifts**. The benchmark scores below show whether the candidate improved on the existing rule. Models were refit on the expanding history available at each issue date. Residual calibration was seeded from validation and incorporated only completed shifts before each forecast issue time. The high-demand cutoff remained 77 arrivals, set before the validation period. The comparison used 25 complete forecast weeks, October 2, 2017 through March 25, 2018, totaling 525 eight-hour shifts. The final six observed days were outside the complete seven-day forecast window. The model settings and staffing policies were fixed before scoring.

| Holdout model | MAE | RMSE | Seasonal MASE | Weekly MAE SD | 80% interval coverage | Mean interval width |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Weekday-and-shift average | 6.414 | 8.385 | 0.751 | 1.297 | 76.0% | 19.93 |
| Seven-leaf boosting | 6.517 | 8.406 | 0.763 | 1.202 | 78.3% | 20.00 |

MAE, RMSE, and width are in arrivals per shift. Seasonal MASE divides holdout MAE by the mean absolute same-shift, prior-week difference in pre-holdout data. Boosting won 12 of 25 paired weeks. Its weekly MAE was higher by 0.103 arrivals on average with a sample standard deviation of 0.367. The validation improvement did not reproduce on the later period. The proposal's fallback rule retained the weekday-and-shift benchmark for the historical replay. Both interval methods fell below nominal holdout coverage.

**Descriptive holdout breakdown by shift start**

These slices describe where forecast errors varied. A model switch based on the slices would need evaluation on a fresh future period.

| Shift start | Holdout shifts | Weekday-and-shift average | Seven-leaf boosting |
| --- | ---: | ---: | ---: |
| 00:00 | 175 | **3.934** | 4.315 |
| 08:00 | 175 | **7.610** | 7.768 |
| 16:00 | 175 | 7.700 | **7.468** |

Among 57 shifts with at least 77 observed arrivals, point-forecast MAE was 11.62 for the baseline and 11.53 for boosting. The corresponding upper bounds were exceeded on 47.4% and 56.1% of those shifts. The two methods retain a peak-demand weakness. Holiday MAE was near 10 arrivals per shift for both models across 18 shifts. Game-day, historical cold and hot decile, and high-arrival subgroup metrics are produced by the script. Observed temperatures are used solely for that retrospective diagnostic.

At 10 assumed arrivals per physician and a 3:1 shortage cost, the boosting point rule had simulated cost 580.7 versus 582.5 for the baseline point rule. It used 37 more physician-shifts and produced 97 fewer arrivals above capacity. This is a 0.3% cost difference under hypothetical assumptions. The same parameter grid is included in the generated staffing metrics.

### Missing arrivals fallback

On the September 25 validation origin, removing one hourly input from the prior week triggered one fallback. Removing all 168 hourly observations from that week triggered 21 fallbacks. Both replays produced all 21 point forecasts and intervals. The fallback uses the weekday-and-shift point forecast and its calibrated interval whenever the boosting forecast is unavailable. Test-week MAE was 6.82 with complete history, 6.89 with one missing hour, and 6.84 with a missing week. This is one injected outage example. The holdout had no fallback events on the supplied complete data.

Across 27 validation weeks, we simulated the final Sunday shift's arrival counts being unavailable at Monday forecast issue time. All 21 point forecasts and prediction intervals were still issued each week, with the boosting model using the weekday-and-shift fallback once per week. Boosting MAE increased from 6.043 to 6.087 arrivals per shift, and its interval coverage fell from 80.8% to 79.9%. The weekday-and-shift average stayed at 6.252 MAE to three decimal places, with coverage of 80.6% in both scenarios.

To reproduce the 27-week late-data check, follow the [repository setup and pinned RData conversion](../../README.md#reproduce-the-submission), then run this command from the repository root:

```bash
OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 python src/late_data_stress.py data/raw/uihc_ed_arrivals.csv --output data/processed/late-data-stress
```

The script leaves the first 12 validation weeks for interval calibration and scores March 27 through October 1, 2017. It replays each delay independently, withholding the previous Sunday's 16:00 shift from the point forecasts and interval calibration at Monday's issue time. The observed arrivals are used for scoring after each forecast. Compare MAE and coverage in `late_data_summary.csv`, and check forecast, interval, and fallback counts for each week in `late_data_by_week.csv`. Coverage is recorded as a fraction.

The pinned RData-derived CSV reproduced point MAE, interval coverage, fallback checks, and staffing metrics. It corrects the earlier spreadsheet's temperature diagnostics. The final holdout contains only one shift above the pre-validation hot-decile cutoff when the original temperatures are used. See the [run command](../../README.md#reproduce-the-submission). Implementation and verification were prepared with Codex for Catarina. Team review is pending.

See the [Forecast Limitations and Validation Plan](../forecast-limitations.md) for proposed follow-up experiments and requirements for operational use.
