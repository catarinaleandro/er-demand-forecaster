# Week 14 evidence

## Historical dashboard

The historical view uses the residual-calibrated intervals from Week 13. The selected week displays 21 eight-hour shifts with the point forecast and prediction bounds. Historical replay reveals the observed arrivals for those shifts. Users can switch between boosting and the weekday-and-shift baseline. A table exposes the same chart values.

The staffing controls use the three capacities and four cost ratios tested in the simulation. Four policies are ranked by relative cost for the selected week and for all 567 validation shifts. The dashboard shows the high-demand upper-bound misses and describes the cost units and capacity assumption. The generated view contains only the available validation origins, March 27 through September 25, 2017. The dashboard uses validation outcomes. The final holdout is reported separately below.

The HTML export was generated from the validation interval CSV. Automated checks verified that all 27 week choices expose 21 shifts and that model, week, capacity, and cost changes update the expected table or chart state. The default simulation reproduced the boosting point policy cost of 599.4. At capacity 12, changing the cost ratio from 3:1 to 5:1 changed the leading policy from the weekday-and-shift point forecast to the boosting point forecast. These checks ran on the data and with a simulated DOM. The live Streamlit launcher and visual browser layout still need a run on the presentation machine.

See the [run and offline export commands](../../README.md#reproduce-the-submission). Keep the generated HTML local because it includes shift-level validation outcomes. Implementation and verification were prepared with Codex for Catarina. Team review is pending.

## Final holdout and robustness

Validation selected seven-leaf gradient boosting over 39 weeks, with an MAE of 6.136 versus 6.275 for the weekday-and-shift validation benchmark. The final holdout report below covers the selected boosting model. Its settings were fixed ahead of evaluation. At each issue date, the model was refit on completed shifts available at that time. Interval calibration followed the same timing rule.

| Selected model | MAE | RMSE | Seasonal MASE | Weekly MAE SD | 80% interval coverage | Mean interval width |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Seven-leaf gradient boosting | **6.517** | 8.406 | 0.763 | 1.202 | 78.3% | 20.00 |

**Conclusion.** We selected seven-leaf gradient boosting on validation, where it achieved an MAE of **6.136 arrivals per shift** versus **6.275** for the weekday-and-shift baseline. In the original holdout comparison across **525 shifts**, boosting scored **6.517** versus **6.414** for the pre-specified baseline. Boosting’s validation advantage did not carry over, so the holdout provides no evidence that boosting improves on the baseline.

The holdout covered 25 complete forecast weeks from October 2, 2017 through March 25, 2018, for 525 shifts. The final six observed days fell outside the complete seven-day forecast window. MAE, RMSE, and interval width are in arrivals per shift. Seasonal MASE scales MAE by the mean absolute same-shift, prior-week difference computed before the holdout.

| Shift start | Holdout shifts | Boosting MAE |
| --- | ---: | ---: |
| 00:00 | 175 | 4.315 |
| 08:00 | 175 | 7.768 |
| 16:00 | 175 | 7.468 |

The shift breakdown describes the selected model's error. On 57 high-demand shifts, boosting MAE was 11.53 and actual arrivals exceeded the upper bound in 56.1% of shifts. High demand means at least 77 actual arrivals, a cutoff set before validation. Holiday, game-day, and temperature diagnostics are descriptive. Observed temperature is used only to group errors after scoring. Staffing scenario comparisons stay in the validation evidence.

[Evaluation history](../../AI_USE.md#prompt-and-verification-log) records the earlier benchmark comparison and the scope of this reporting change.

### Missing arrivals fallback

On the September 25 validation origin, removing one hourly input from the prior week triggered one fallback. Removing all 168 hourly observations from that week triggered 21 fallbacks. Both replays produced all 21 point forecasts and intervals. The fallback uses the weekday-and-shift point forecast and its calibrated interval whenever the boosting forecast is unavailable. Validation-week MAE was 6.82 with complete history, 6.89 with one missing hour, and 6.84 with a missing week. This is one injected outage example.

Across 27 validation weeks, we simulated the final Sunday shift's arrival counts being unavailable at Monday forecast issue time. All 21 point forecasts and prediction intervals were still issued each week, with the boosting model using the weekday-and-shift fallback once per week. Boosting MAE increased from 6.043 to 6.087 arrivals per shift, and its interval coverage fell from 80.8% to 79.9%. The weekday-and-shift average stayed at 6.252 MAE to three decimal places, with coverage of 80.6% in both scenarios.

To reproduce the 27-week late-data check, follow the [repository setup and pinned RData conversion](../../README.md#reproduce-the-submission), then run this command from the repository root:

```bash
OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 python src/late_data_stress.py data/raw/uihc_ed_arrivals.csv --output data/processed/late-data-stress
```

The script leaves the first 12 validation weeks for interval calibration and scores March 27 through October 1, 2017. It replays each delay independently, withholding the previous Sunday's 16:00 shift from the point forecasts and interval calibration at Monday's issue time. The observed arrivals are used for scoring after each forecast. Compare MAE and coverage in `late_data_summary.csv`, and check forecast, interval, and fallback counts for each week in `late_data_by_week.csv`. Coverage is recorded as a fraction.

The pinned RData-derived CSV reproduced the reported point MAE and interval coverage, as well as the validation fallback checks. It corrects the earlier spreadsheet's temperature diagnostics. The final holdout contains only one shift above the pre-validation hot-decile cutoff when the original temperatures are used. See the [run command](../../README.md#reproduce-the-submission). Implementation and verification were prepared with Codex for Catarina. Team review is pending.

See the [Forecast Limitations and Validation Plan](../forecast-limitations.md) for proposed follow-up experiments and requirements for operational use.
