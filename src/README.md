# Source code

Run `baselines.py` to audit the Iowa workbook or its CSV export, aggregate hourly arrivals into eight-hour shifts, and evaluate two seasonal baselines. The [root README](../README.md#reproduce-the-submission) includes the validation command.

Run `regression.py` to fit and score the first regularized Poisson regression against both baselines. The root README includes the matching validation dates and command.

Run `ensembles.py` to compare random forest and histogram gradient boosting with the earlier models and test the contribution of demand lags on matched forecast dates.

Run `uncertainty.py` to evaluate rolling residual and direct quantile intervals and measure upper-bound misses on high-demand shifts.

Run `staffing.py` with the generated interval CSV to compare point and upper-bound policies across hypothetical physician capacity and shortage-cost settings.
