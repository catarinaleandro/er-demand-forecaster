# ER Demand Forecaster

Three-member ML capstone exploring emergency department arrival forecasting and physician staffing scenarios.

**Status:** Iowa arrival audit, seasonal baselines, Poisson regression, random forest, and gradient boosting run on historical validation data. Seven-leaf boosting led on validation. The 80% prediction intervals have been evaluated on validation. The historical staffing simulation has been evaluated on validation. The historical dashboard is available as a local Streamlit app or a standalone HTML file.

**Conclusion.** We selected seven-leaf gradient boosting on validation, where it achieved an MAE of **6.136 arrivals per shift** versus **6.275** for the weekday-and-shift baseline. In the original holdout comparison across **525 shifts**, boosting scored **6.517** versus **6.414** for the pre-specified baseline. Boosting’s validation advantage did not carry over, so the holdout provides no evidence that boosting improves on the baseline. See the [final evaluation](evidence/week_14/README.md#final-holdout-and-robustness) for the test protocol and the [limitations and next tests](evidence/forecast-limitations.md) for follow-up.

## Recommendation

We recommend using the dashboard as a **planning aid** to explore how expected demand and uncertainty affect physician coverage options. Before using it to inform real staffing decisions, UI Health Care should compare seven-day forecasts with the weekday-and-shift baseline on recent hourly ED arrivals, paying particular attention to missed demand peaks. The hospital should also check the simulated coverage against actual physician staffing hours, patient acuity, and the number of admitted patients waiting for beds. See the [Forecast Limitations and Validation Plan](evidence/forecast-limitations.md) for the testing and approval process. Use the weekday-and-shift average as the default forecast; boosting was selected on validation but did not beat it on the final holdout.

## Team
| Member | Proposed lead responsibility  |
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

Open the generated HTML in a browser or use the [live dashboard](https://er-demand-forecaster.vercel.app/). The live dashboard replays the 27 validation weeks and compares the point and upper-bound plans under simulated staffing assumptions. The final holdout appears as a summary result only. The fourth command reproduces the separate [75th-percentile experiment](evidence/staffing-percentile.md). An optional Streamlit launcher is available after installing `requirements.txt`, via `python -m streamlit run src/dashboard.py`.

The dates have an exclusive end. Each weekly origin issues 21 eight-hour forecasts. The [final holdout evidence](evidence/week_14/README.md#final-holdout-and-robustness) gives the expected headline metrics. [Week 13](evidence/week_13/README.md#historical-staffing-simulation) documents the staffing assumptions. Generated files are stored locally under `data/processed/`.

### Additional checks

- `src/baselines.py` and `src/regression.py` accept the ensemble command's input, date, and output arguments. See [Week 10](evidence/week_10/README.md) and [Week 11](evidence/week_11/README.md).
- [Holiday](evidence/holiday-experiment.md) and [temperature](evidence/weather-experiment.md) evidence includes their reproduction commands. Both experiments use weeks before the final holdout.

## Coursework alignment

| Coursework | ER forecast evaluation |
| --- | --- |
| [Problem Set 01](https://github.com/catarinaleandro/ai-machine-learning-coursework/blob/4f7d7ad49afe9b409321a7098c7de05147ff6463/problem-sets/problem-set-01/README.md) compares regression to a simple baseline using validation MAE and RMSE, with subgroup error analysis. | Compare the historical weekday-and-shift average, last week's same shift, and learned models on the same observed validation shifts. Use MAE as the primary metric, RMSE for larger errors, and break down errors by shift and forecast day. Both pooled errors are in arrivals per eight-hour shift. |
| [Problem Set 03](https://github.com/catarinaleandro/ai-machine-learning-coursework/blob/4f7d7ad49afe9b409321a7098c7de05147ff6463/problem-sets/problem-set-03/README.md) uses validation variability, controlled feature comparisons, and a final test after model selection. | Report the mean and sample standard deviation of MAE across weekly forecast origins. Track model settings, feature sets, dates, runtime, and validation results for model experiments. Use matched origins for feature ablations. Reserve the final holdout for the locked evaluation. |
| [BookingGuard](https://github.com/catarinaleandro/ai-machine-learning-coursework/blob/4f7d7ad49afe9b409321a7098c7de05147ff6463/exercise-03-booking-guard/README.md) specifies a prediction moment, time-aware validation, and a policy sensitivity analysis. | Refit the model and preprocessing using only data available at each forecast issue time. For the staffing simulation, compare the same policies under different shortage and excess costs and assumed physician capacity. |
| [HomeValue](https://github.com/catarinaleandro/ai-machine-learning-coursework/blob/4f7d7ad49afe9b409321a7098c7de05147ff6463/exercise-01-homevalue/README.md) uses RMSLE for proportional property-price errors. BookingGuard evaluates cancellation probabilities with log loss and AUC. | Evaluate arrival counts with the capstone's MAE, RMSE, and seasonal MASE. Evaluate proposed prediction intervals with coverage and width. Probability metrics apply only if a separate binary high-demand alert is evaluated. |

## Team workflow
Create a branch for each task, make focused commits, and open a pull request describing the change and validation. Ask another member to review before merging into main. Keep weekly evidence current and update [AI_USE.md](AI_USE.md) whenever AI assists. Clear notebook outputs containing restricted content before committing; inspect staged changes, including screenshots and attachments.

## Data and licensing
The raw dataset and local output files are excluded from Git. The project owner confirmed permission for the 27 validation weeks shown on the public dashboard. Read DATA.md before using or sharing any source. No code license is selected yet; confirm ownership and course requirements before choosing one. Any future code license does not license third-party data.
