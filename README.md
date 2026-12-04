# ER Demand Forecaster

Three-member ML capstone exploring emergency department arrival forecasting and physician staffing scenarios.

**Status:** Iowa arrival audit, seasonal baselines, Poisson regression, random forest, and gradient boosting run on historical validation data. Seven-leaf boosting led on validation. The weekday-and-shift average had the lower MAE on the final chronological holdout. The 80% prediction intervals have been evaluated on validation. The historical staffing simulation has been evaluated on validation. The historical dashboard is available as a local Streamlit app or a standalone HTML file.

## Team
| Member | Proposed lead responsibility (confirm together) |
| --- | --- |
| Maya Gerlach | Data audit and provenance |
| Catarina Torres | Modeling and feature experiments |
| Camille Varendonck | Evaluation, uncertainty, and dashboard |

All three members review the analysis, contribute to decisions, and understand the submitted work.

## Project approach
1. Confirm an authorized data source, license, coverage, and aggregation interval in [DATA.md](DATA.md).
2. Define arrival-count target and forecast horizon; audit missing intervals and timestamp quality.
3. Establish naive and seasonal-naive baselines, then compare suitable ML models using chronological validation.
4. Evaluate MAE/RMSE, error patterns, and uncertainty on a held-out future period. Record assumptions and limitations.
5. Explore staffing scenarios only with explicit service-time, physician-capacity, and demand assumptions. Arrivals alone cannot establish safe staffing or patient waiting times. Treat outputs as educational scenarios requiring validation, not clinical guidance.

## Forecast limitations and next tests

### What the evaluation showed

We compared seasonal baselines, Poisson regression, random forest, and gradient boosting during validation. Boosting performed best during validation, but the **weekday-and-shift average** had the lowest mean absolute error in the final holdout comparison: **6.41 arrivals per eight-hour shift**, compared with **6.52** for boosting. The average captures recurring demand patterns, and boosting’s validation advantage did not carry over to the holdout. Based on that result, we would keep the weekday-and-shift average as the default. [Final holdout results](https://github.com/catarinaleandro/er-demand-forecaster/blob/submission-release/evidence/week_14/README.md#final-holdout-and-robustness)

Both finalists struggled on unusually busy shifts. On the 57 holdout shifts with at least 77 arrivals, the average absolute error was about 12 arrivals for both models. Their nominal 80% prediction intervals covered **76% of all shifts for the baseline** and **78% for boosting**. On high-demand shifts, actual arrivals exceeded the upper bound **47% of the time for the baseline** and **56% for boosting**. The project uses data from one emergency department from 2013 to 2018. We would request a recent extract of the same hourly arrival counts to see whether these weaknesses persist under current conditions. [Project data audit](https://github.com/catarinaleandro/er-demand-forecaster/blob/submission-release/DATA.md)

### What we would test next

- **Recent arrivals by mode.** We would request hourly counts split by ambulance and walk-in arrivals, if available. We would test whether recent changes in either group help predict busy shifts beyond what the total counts already tell us.
- **Planned changes in local care access.** We would request dated records of changes such as scheduled ambulance rerouting or nearby urgent-care closures. We would test whether changes known when a forecast was issued help explain shifts that turn out busier than usual.
- **Archived weather forecasts.** The original dataset contains temperatures actually recorded each hour, and the project already tested using past temperatures. In the next experiment, a forecast issued on Monday for Friday’s arrivals would use **Monday’s weather prediction for Friday**. This would test whether advance notice of severe weather helps predict departures from the usual demand pattern. [Dataset documentation](https://cran.r-project.org/web/packages/fastTS/refman/fastTS.html#uihc_ed_arrivals) · [Project experiments](https://github.com/catarinaleandro/er-demand-forecaster/pull/1)

These features could help with demand peaks that have a signal available in advance. We would test each feature individually on the same rolling seven-day forecast windows, comparing it with the seasonal baseline and with the same model without that feature. We would also test recalibrating the prediction intervals on recent data. We would compare overall error, error on high-demand shifts, and how often actual arrivals exceed the upper bound. We would report interval width alongside coverage and confirm any gains on a later period reserved for final testing.

### What the dashboard demonstrates

The dashboard shows how arrival forecasts can support **ED staffing and capacity planning**. In a historical replay, users can see how expected demand and uncertainty vary across shifts, compare forecasts with actual arrivals, and explore how different physician coverage levels affect estimated capacity shortfalls.

The staffing scenarios are illustrative. Before using the dashboard for operational planning, ED medical and staffing leadership would need to validate it on recent local data and review the coverage assumptions against actual workload, including staffing hours, patient acuity, and patients waiting for inpatient beds. UI Health Care would confirm the required reviewers and approve any operational use through its internal review process. [UI Health Care guidance](https://ai.uiowa.edu/ai-clinical-settings)

## Repository map
- src/ — data audit, forecasting, evaluation, staffing simulation, and dashboard.
- notebooks/ — exploratory and experiment notebooks (placeholder guidance).
- evidence/ — Week 10–14 records and follow-up experiments.
- data/ — instructions only; local raw and processed data stay out of Git.
- DATA.md — provenance, access, redistribution, and evaluation controls.
- AI_USE.md — AI assistance disclosure and review log.
- requirements-repro.txt — pinned core environment for the reproducible pipeline.

## Reproduce the submission

The tested core environment is Python 3.14.6 on macOS arm64 and R 4.4.2 for data conversion. From a fresh clone:

```bash
git clone https://github.com/catarinaleandro/ER-Demand-Forecaster.git
cd ER-Demand-Forecaster
git checkout <submitted-commit>
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-repro.txt
mkdir -p data/raw
```

Replace `<submitted-commit>` with the commit or tag from the submission. On Windows, activate with `.venv\Scripts\Activate.ps1` in PowerShell.

Download [the pinned fastTS RData file](https://github.com/petersonR/fastTS/blob/9cd20ae6dc2f220b59f5e7b203f1eb53a2c35e0a/data/uihc_ed_arrivals.RData) using **Download raw file** and save it as `data/raw/uihc_ed_arrivals.RData`. Convert it locally with base R:

```bash
Rscript --vanilla -e 'a <- commandArgs(TRUE); e <- new.env(); load(a[1], envir=e); stopifnot(is.data.frame(e$uihc_ed_arrivals)); write.csv(e$uihc_ed_arrivals, a[2], row.names=FALSE)' data/raw/uihc_ed_arrivals.RData data/raw/uihc_ed_arrivals.csv
```

See [DATA.md](DATA.md) for source fingerprints, sharing scope, and the correction to temperatures in the earlier exports.

### Main results and offline dashboard

```bash
python src/ensembles.py data/raw/uihc_ed_arrivals.csv --start 2017-01-02 --end 2017-10-02 --output data/processed/ensemble-validation
python src/uncertainty.py data/raw/uihc_ed_arrivals.csv --start 2017-01-02 --end 2017-10-02 --output data/processed/interval-validation
python src/final_evaluation.py data/raw/uihc_ed_arrivals.csv --output data/processed/final-evaluation
python src/staffing_percentile.py data/processed/ensemble-validation/forecasts.csv --output data/processed/staffing-percentile
python src/dashboard.py --output data/processed/dashboard/er_demand_forecaster.html
```

Open the generated HTML in a browser or use the [live dashboard](https://er-demand-forecaster.vercel.app/). The live dashboard compares the point and upper-bound plans. The fourth command reproduces the separate [75th-percentile experiment](evidence/staffing-percentile.md). An optional Streamlit launcher is available after installing `requirements.txt`, via `python -m streamlit run src/dashboard.py`.

The dates have an exclusive end. Each weekly origin issues 21 eight-hour forecasts. The [final holdout evidence](evidence/week_14/README.md#final-holdout-and-robustness) gives the expected headline metrics. [Week 13](evidence/week_13/README.md#historical-staffing-simulation) documents the staffing assumptions. Generated files are stored locally under `data/processed/`.

### Additional checks

- `src/baselines.py` and `src/regression.py` accept the ensemble command's input, date, and output arguments. See [Week 10](evidence/week_10/README.md) and [Week 11](evidence/week_11/README.md).
- [Holiday](evidence/holiday-experiment.md) and [temperature](evidence/weather-experiment.md) evidence includes their reproduction commands. Both experiments use weeks before the final holdout.

## Coursework alignment

| Coursework | ER forecast evaluation |
| --- | --- |
| [Problem Set 01](https://github.com/catarinaleandro/ai-machine-learning-coursework/blob/4f7d7ad49afe9b409321a7098c7de05147ff6463/problem-sets/problem-set-01/README.md) compares regression to a simple baseline using validation MAE and RMSE, with subgroup error analysis. | Compare the historical weekday-and-shift average, last week's same shift, and learned models on the same observed shifts. Use MAE as the primary metric, RMSE for larger errors, and break down errors by shift and forecast day. Both pooled errors are in arrivals per eight-hour shift. |
| [Problem Set 03](https://github.com/catarinaleandro/ai-machine-learning-coursework/blob/4f7d7ad49afe9b409321a7098c7de05147ff6463/problem-sets/problem-set-03/README.md) uses validation variability, controlled feature comparisons, and a final test after model selection. | Report the mean and sample standard deviation of MAE across weekly forecast origins. Track model settings, feature sets, dates, runtime, and validation results for model experiments. Use matched origins for feature ablations. Reserve the final holdout for the locked evaluation. |
| [BookingGuard](https://github.com/catarinaleandro/ai-machine-learning-coursework/blob/4f7d7ad49afe9b409321a7098c7de05147ff6463/exercise-03-booking-guard/README.md) specifies a prediction moment, time-aware validation, and a policy sensitivity analysis. | Refit the model and preprocessing using only data available at each forecast issue time. For the staffing simulation, compare the same policies under different shortage and excess costs and assumed physician capacity. |
| [HomeValue](https://github.com/catarinaleandro/ai-machine-learning-coursework/blob/4f7d7ad49afe9b409321a7098c7de05147ff6463/exercise-01-homevalue/README.md) uses RMSLE for proportional property-price errors. BookingGuard evaluates cancellation probabilities with log loss and AUC. | Evaluate arrival counts with the capstone's MAE, RMSE, and seasonal MASE. Evaluate proposed prediction intervals with coverage and width. Probability metrics apply only if a separate binary high-demand alert is evaluated. |

## Team workflow
Create a branch for each task, make focused commits, and open a pull request describing the change and validation. Ask another member to review before merging into main. Keep weekly evidence current and update [AI_USE.md](AI_USE.md) whenever AI assists. Clear notebook outputs containing restricted content before committing; inspect staged changes, including screenshots and attachments.

## Data and licensing
The raw dataset and local output files are excluded from Git. The project owner confirmed permission for the 27 validation weeks shown on the public dashboard. Read DATA.md before using or sharing any source. No code license is selected yet; confirm ownership and course requirements before choosing one. Any future code license does not license third-party data.
