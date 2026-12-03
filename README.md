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

## Repository map
- src/ — Iowa arrival audit and baseline backtest.
- notebooks/ — exploratory and experiment notebooks (placeholder guidance).
- evidence/week_10/ through evidence/week_14/ — weekly evidence templates.
- data/ — instructions only; local raw and processed data stay out of Git.
- DATA.md — provenance, access, redistribution, and evaluation controls.
- AI_USE.md — AI assistance disclosure and review log.
- requirements.txt — provisional starter dependencies.

## Local setup
Initial Python target: 3.11; confirm with the course and agree one version as a team.

```bash
git clone https://github.com/catarinaleandro/ER-Demand-Forecaster.git
cd ER-Demand-Forecaster
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m jupyter lab
```

On Windows activate with `.venv\Scripts\Activate.ps1` in PowerShell. Repository access requires an accepted collaborator invitation for teammates. Obtain data separately through its approved source; nothing is downloaded by these commands. Run the Iowa audit and baseline validation with a local copy of the workbook or CSV export:

```bash
python src/baselines.py data/raw/uihc_ed_arrivals.xlsx --start 2017-01-02 --end 2017-10-02 --output data/processed/baseline-validation
```

The dates define an evaluation period with an exclusive end. Each origin issues 21 forecasts using earlier shifts only. See [Week 10 evidence](evidence/week_10/README.md) for results and the reserved holdout.

Run the Poisson regression against the same seasonal baselines:

```bash
python src/regression.py data/raw/uihc_ed_arrivals.xlsx --start 2017-01-02 --end 2017-10-02 --output data/processed/regression-validation
```

See [Week 11 evidence](evidence/week_11/README.md) for the regression validation results and feature timing.

Run the ensemble comparison and same-configuration demand-lag ablation:

```bash
OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 python src/ensembles.py data/raw/uihc_ed_arrivals.xlsx --start 2017-01-02 --end 2017-10-02 --output data/processed/ensemble-validation
```

See [Week 12 evidence](evidence/week_12/README.md) for exact model settings, validation scores, runtime, and the candidate decision.

Compare the 80% prediction intervals and assess high-demand misses:

```bash
OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 python src/uncertainty.py data/raw/uihc_ed_arrivals.xlsx --start 2017-01-02 --end 2017-10-02 --output data/processed/interval-validation
```

The first 12 forecast origins accumulate calibration errors. See [Week 13 evidence](evidence/week_13/README.md) for coverage, interval width, and performance on high-demand shifts.

Run the historical staffing sensitivity analysis from the interval output:

```bash
python src/staffing.py data/processed/interval-validation/intervals.csv \
  --output data/processed/staffing-validation --capacities 8 10 12 --cost-ratios 1 2 3 5
```

The capacity and cost inputs are hypothetical. See [Week 13 evidence](evidence/week_13/README.md#historical-staffing-simulation) for the policy comparison and limitations.

Open the historical dashboard after generating `data/processed/interval-validation/intervals.csv`:

```bash
python -m streamlit run src/dashboard.py
```

For an offline demo, generate one self-contained HTML file and open it in a browser:

```bash
python src/dashboard.py --output data/processed/dashboard/er_demand_forecaster.html
```

Both commands accept a custom `intervals.csv` path. For Streamlit, pass it after `--`. Keep generated dashboard files local because they embed validation outcomes and forecasts.

Reproduce the missing-input checks and final chronological holdout with the audited workbook:

```bash
OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 python src/final_evaluation.py data/raw/uihc_ed_arrivals.xlsx --output data/processed/final-evaluation
```

See [final holdout evidence](evidence/week_14/README.md#final-holdout-and-robustness) for the locked comparison, stress tests, and decision implications.

The [Vercel dashboard](https://er-demand-forecaster.vercel.app/) opens with the 27 historical validation weeks after the project owner confirmed permission to host the results. Forecast controls are grouped with the chart, and staffing assumptions are grouped with the scenario table. The staffing scope switches between the selected week and all validation weeks. The deployment contains the dashboard export with eight-hour aggregates and forecast results. The source workbook and final holdout results are kept local. For a local-file-only deployment, generate the empty hosted shell with:

```bash
python src/dashboard.py --hosted-shell --output /tmp/er-demand-forecaster/index.html
```

Dependencies are intentionally unpinned starter suggestions, not a tested environment. Once the first end-to-end run succeeds in a clean environment, record the Python version and freeze exact tested dependencies into a reviewed requirements-lock.txt. Add packages only when used and rerun from a clean environment before submission.

## Coursework alignment

| Coursework | ER forecast evaluation |
| --- | --- |
| [Problem Set 01](https://github.com/catarinaleandro/ai-machine-learning-coursework/blob/4f7d7ad49afe9b409321a7098c7de05147ff6463/problem-sets/problem-set-01/README.md) compares regression to a simple baseline using validation MAE and RMSE, with subgroup error analysis. | Compare the historical weekday-and-shift average, last week's same shift, and learned models on the same observed shifts. Use MAE as the primary metric, RMSE for larger errors, and break down errors by shift and forecast day. Both pooled errors are in arrivals per eight-hour shift. |
| [Problem Set 03](https://github.com/catarinaleandro/ai-machine-learning-coursework/blob/4f7d7ad49afe9b409321a7098c7de05147ff6463/problem-sets/problem-set-03/README.md) uses validation variability, controlled feature comparisons, and a final test after model selection. | Report the mean and sample standard deviation of MAE across weekly forecast origins. Track model settings, feature sets, dates, runtime, and validation results for model experiments. Use matched origins for feature ablations. Reserve the final holdout for the locked evaluation. |
| [BookingGuard](https://github.com/catarinaleandro/ai-machine-learning-coursework/blob/4f7d7ad49afe9b409321a7098c7de05147ff6463/exercise-03-booking-guard/README.md) specifies a prediction moment, time-aware validation, and a policy sensitivity analysis. | Refit the model and preprocessing using only data available at each forecast issue time. For the staffing simulation, compare the same policies under different shortage and excess costs and assumed physician capacity. |
| [HomeValue](https://github.com/catarinaleandro/ai-machine-learning-coursework/blob/4f7d7ad49afe9b409321a7098c7de05147ff6463/exercise-01-homevalue/README.md) uses RMSLE for proportional property-price errors. BookingGuard evaluates cancellation probabilities with log loss and AUC. | Evaluate arrival counts with the capstone's MAE, RMSE, and seasonal MASE. Evaluate proposed prediction intervals with coverage and width. Probability metrics apply only if a separate binary high-demand alert is evaluated. |

## Team workflow
Create a branch for each task, make focused commits, and open a pull request describing the change and validation. Ask another member to review before merging into main. Keep weekly evidence current and update [AI_USE.md](AI_USE.md) whenever AI assists. Clear notebook outputs containing restricted content before committing; inspect staged changes, including screenshots and attachments.

## First team decisions
Confirm course/group details and deadlines; approve or revise role assignments; verify dataset permission; agree forecast horizon and chronological split dates; assign the first data-audit and baseline tasks. Weekly folders are placeholders, not completed milestones.

## Data and licensing
No datasets are included or approved for redistribution. Private visibility does not override data-use agreements. Read DATA.md before using or sharing any source. No code license is selected yet; confirm ownership and course requirements before choosing one. Any future code license does not license third-party data.
