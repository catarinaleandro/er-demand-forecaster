# Exploratory 75th-percentile staffing experiment

We applied three staffing targets to each of the existing weekday-and-shift and seven-leaf boosting forecasts: the point forecast, the 75th percentile, and the existing upper estimate (90th percentile). The 75th and 90th percentiles add a quantile of earlier signed forecast errors to the point forecast. Errors enter the calibration history only after the corresponding eight-hour shift ends. We used the same 12-week warm-up and evaluated the same 567 shifts from March 27 through October 1, 2017. The final holdout was excluded.

Roster size rounds the planning target up to a whole number of physicians at each assumed capacity. The existing comparison score weights arrivals above capacity by the shortage penalty and adds unused arrival capacity, then divides by assumed arrivals per physician. Physician-shifts denote one physician working one shift. Extra whole physician-shifts are rostered physician-shifts beyond the rounded count that would cover observed arrivals under the same capacity assumption.

| Model and staffing target | Physician-shifts | Shifts over capacity | Arrivals above capacity | Extra whole physician-shifts | Simulated cost |
| --- | ---: | ---: | ---: | ---: | ---: |
| Weekday-and-shift point | 3,267 | 194 | 1,284 | 110 | 639.6 |
| Weekday-and-shift 75th percentile | 3,759 | 44 | 198 | 416 | 697.2 |
| Weekday-and-shift 90th percentile | 3,900 | 27 | 109 | 537 | 802.6 |
| Boosting point | 3,412 | 141 | 821 | 180 | 599.4 |
| Boosting 75th percentile | 3,762 | 47 | 219 | 422 | 708.6 |
| Boosting 90th percentile | 3,997 | 18 | 70 | 624 | 884.0 |

These figures use capacity of 10 arrivals per physician per shift and a shortage-to-unused-capacity cost ratio of 3:1. For the weekday-and-shift model, the 75th percentile cut arrivals above capacity by 84.6% versus the point forecast and added 492 physician-shifts. Relative to the 90th percentile, it used 141 fewer physician-shifts and left 89 more arrivals above capacity. The boosting point plan had the lowest comparison score at 3:1. At 5:1 and the same capacity, the weekday-and-shift 75th-percentile plan had the lowest score, 736.8.

The staffing numbers describe hypothetical capacity scenarios, with no observed physician throughput data. Independent arithmetic reproduced the six primary-scenario rows. This follow-up uses earlier forecasts and keeps the existing final evaluation and dashboard separate.

```bash
python src/staffing_percentile.py data/processed/ensemble-validation/forecasts.csv --output data/processed/staffing-percentile
```

The input is the forecast CSV from the ensemble validation run. The experiment writes the same capacity and relative cost grid as the original simulation for all six model-policy combinations. Implementation and verification were prepared with Codex for Catarina. Team review is pending.
