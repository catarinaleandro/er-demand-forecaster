# Forecast Limitations and Validation Plan

## Forecast Limitations

Validation selected seven-leaf gradient boosting, with final holdout MAE of 6.517 arrivals per shift. Its validation advantage did not carry over to the holdout, so the proposal's fallback rule retained the weekday-and-shift benchmark for the historical replay. Both finalists were less accurate on high-demand shifts, and their upper prediction bounds frequently missed those peaks. The evaluation covers one emergency department from 2013 to 2018. We would request recent hourly arrival counts from UI Health Care to test whether these patterns persist. [Final holdout and robustness results](week_14/README.md#final-holdout-and-robustness) · [Project data audit](../DATA.md)

## Proposed Forecast Inputs

- **Arrivals by mode.** We would request hourly counts split by ambulance and walk-in arrivals, if available. We would test whether recent changes in either group help predict busy shifts beyond what total arrivals already tell us.
- **Planned changes in local care access.** We would request dated records of changes such as scheduled ambulance rerouting or nearby urgent-care closures. We would test whether changes known at forecast issuance help explain unusually busy shifts.
- **Archived weather forecasts.** The source dataset includes temperatures recorded during each hour, and the project tested past observed temperatures. In a forecast for Friday's arrivals issued on Monday, this experiment would use the weather prediction for Friday that was available on Monday. We would test whether advance notice of severe weather helps predict departures from the usual demand pattern. [Dataset documentation](https://cran.r-project.org/web/packages/fastTS/refman/fastTS.html#uihc_ed_arrivals) · [Temperature feature experiment](weather-experiment.md)

## Evaluation Design

We would rebuild the weekday-and-shift baseline on recent local data. We would then add one feature at a time and compare it with both the seasonal baseline and the same model without that feature. Each comparison would use identical rolling seven-day forecast windows and inputs available at issuance.

We would compare mean absolute error overall and on high-demand shifts, along with how often arrivals exceed the upper prediction bound. We would also test recalibrating the intervals on recent data and report coverage alongside interval width. The proposed features could help with peaks that have an advance signal. We would keep the seasonal baseline unless an improvement meets criteria set in advance and holds up on a later period reserved for final testing.

## Intended Use and Hospital Approval

The dashboard demonstrates how arrival forecasts and uncertainty can inform ED staffing and capacity planning. The historical replay lets users compare forecasts with observed arrivals and explore how different physician coverage levels affect simulated capacity shortfalls.

Before operational use, ED medical and staffing leadership would validate the forecast on recent local data and review coverage assumptions against actual workload. We would request aggregate records of physician and nurse hours, arrivals by triage acuity, and admitted patients waiting for inpatient beds. UI Health Care would confirm the required reviewers and approve any operational use through its internal review process. [UI Health Care guidance](https://ai.uiowa.edu/ai-clinical-settings)
