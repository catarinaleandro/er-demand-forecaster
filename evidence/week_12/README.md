# Week 12 evidence

## Ensemble comparison and demand-lag ablation

Compared seven configurations on the same 39 weekly forecast origins and 819 eight-hour shifts from January 2 through October 1, 2017. All models had 819 predictions. At each origin, preprocessing and fitting used earlier observed shifts only. The random forest and boosting models used the same predictors as the Poisson comparison. Calendar predictors were weekday-and-shift, month, and a linear time trend. Demand predictors were the corresponding shift one week earlier and the mean for the corresponding shift across the previous four weeks.

| Model | Configuration | MAE | RMSE | Weekly MAE mean ± SD | Fit and predict time |
| --- | --- | ---: | ---: | ---: | ---: |
| Gradient boosting | 7 leaves, full features | 6.136 | 7.747 | 6.136 ± 1.056 | 3.99 s |
| Gradient boosting | 15 leaves, full features | 6.147 | 7.783 | 6.147 ± 1.055 | 5.46 s |
| Random forest | 100 trees, depth 8, minimum 20 samples per leaf | 6.149 | 7.785 | 6.149 ± 1.038 | 17.09 s |
| Historical weekday-and-shift mean | Expanding history | 6.275 | 7.949 | 6.275 ± 1.126 | See below |
| Poisson regression | L2 penalty 0.1, full features | 6.280 | 8.042 | 6.280 ± 1.072 | 0.61 s |
| Gradient boosting | 7 leaves, calendar and trend only | 6.346 | 8.004 | 6.346 ± 1.085 | 4.08 s |
| Same shift one week earlier | Seven-day lag | 8.424 | 10.643 | 8.424 ± 1.128 | See below |

Boosting used absolute-error loss, 100 iterations, a 0.05 learning rate, 30 minimum samples per leaf, and disabled early stopping. The ensembles used seed 42. The ablation used the same eligible training and scoring rows as the comparable full-feature configuration. Timings are a single local run across all origins, with the two baselines timed jointly at 0.046 s. The workbook run used Python 3.14.6, pandas 3.0.5, NumPy 2.5.2, scikit-learn 1.9.0, and openpyxl 3.1.5. See the [run command](../../README.md#reproduce-the-submission).

The seven-leaf model improved validation MAE by 0.139 arrivals per shift (2.2%) over the weekday-and-shift baseline and had lower MAE in 22 of 39 weeks. The improvement fell below the 5% stretch goal. Removing both demand lags increased validation MAE by 0.211. The seven-leaf model improved average MAE across all three shifts, with the biggest change on the 16:00 shift (7.184 to 6.894). It had higher MAE on forecast days 3 and 6.

Carry the seven-leaf model forward as the leading candidate for uncertainty and high-demand evaluation, with the weekday-and-shift mean as the validation comparison baseline. The final holdout starts on October 2, 2017 and was excluded from scoring. The earlier model forecasts matched the prior run. A single-origin check changed every arrival count from issue time onward and verified that all seven forecasts were identical across the 21 shifts.

Implementation and validation runs were prepared with Codex for Catarina. Team review is pending.
