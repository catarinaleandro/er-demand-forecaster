# Generative AI disclosure

I acknowledge the use of **OpenAI Codex** (model version not recorded) to develop and review parts of the forecasting pipeline, robustness tests, dashboard, and documentation. Camille also reported consulting **Anthropic Claude** (model version not recorded) for a plain-language explanation of the shift-level and late-data findings.

**Prompts or prompt log:** See the [prompt and verification log](#prompt-and-verification-log). It records prompt summaries in the **Purpose and affected files** column. Representative requests were to compare the capstone methods with the AI and ML coursework, test missing or late arrivals, and audit how the dashboard distinguishes validation from the final holdout. Camille summarized her Claude request as asking what the shift breakdown and late-data fallback added.

**Output used to:** Draft and revise Python code for data checks, forecasts, and staffing scenarios, build and revise the interactive dashboard, and edit the explanations of the evaluation and its limitations. The reported numbers come from the scripts run on the pinned Iowa data. Claude’s explanation helped interpret existing results.

**I verified the resulting code, claims, calculations, citations, and interpretation by:** Using the documented checks below. Camille independently ran the pipeline from a fresh clone, reproduced the holdout MAEs and staffing results, and checked the offline dashboard and missing-data fallback. Codex-assisted checks confirmed the pinned source download, cross-checked the coursework references and forecast issue-time cutoffs, and rebuilt the validation dashboard to compare its figures with the live site.

**I rejected or corrected the following material:** We replaced the spreadsheet’s corrupted temperature values by converting the pinned source directly, then verified the corrected data. We corrected an outdated README link, an experiment command with the wrong input extension, and dashboard wording that could confuse validation-based model selection with the final holdout evaluation.

## Prompt and verification log

The team is responsible for checking and explaining the submitted choices and results. The log distinguishes Codex-assisted checks from documented teammate verification.

| Date | Tool / model | Purpose and affected files | Human validation | Reviewer |
| --- | --- | --- | --- | --- |
| 2026-11-11 | OpenAI Codex (model identifier not recorded) | Drafted repository documentation, folder scaffold, data safeguards, and dependency guidance | File structure and documentation reviewed during setup; team academic review pending. No model training or dataset analysis performed. | Team review pending |
| 2026-12-02 | OpenAI Codex | User asked to start the Iowa audit and seasonal baselines. Codex drafted the implementation, proposed the chronological split, ran the backtest, and documented the comparison. | Automated checks verified Excel/CSV forecast equivalence, gap and duplicate handling, and that changing future arrivals does not change issued forecasts. Team verification of the code and split is pending. | Team review pending |

| 2026-12-02 | OpenAI Codex | User asked to proceed to the first regression. Codex selected a fixed Poisson penalty, implemented the expanding-window backtest in `src/regression.py`, and documented the comparison with the baselines. | Automated checks compared workbook and CSV forecasts, confirmed matching baseline scores, verified lag alignment and tested forecast invariance when future arrivals change. | Team review pending |

| 2026-12-02 | OpenAI Codex | User asked to align the capstone with the coursework repository where applicable. Codex compared the briefs and problem sets, documented the mapping, and added weekly MAE variability to the score output. | Reran the comparison, reproduced the earlier aggregate scores, and independently recalculated the weekly standard deviations from generated forecasts. | Team review pending |

| 2026-12-02 | OpenAI Codex | User asked to continue the coursework-aligned comparison. Codex implemented and ran random forest, two boosting configurations, and a matched demand-lag ablation. | Automated checks reproduced the previous forecasts, verified the same 39 origins and 819 shifts, checked the 21-shift issue-time leakage case, and confirmed exclusion of the holdout from model scoring. | Team review pending |

| 2026-12-02 | OpenAI Codex | User asked to continue with prediction intervals and a high-demand check. Codex implemented signed residual and direct quantile intervals, chose a 12-origin warm-up and a pre-validation high-demand cutoff, and ran the comparison. | Checks verified point forecast equivalence, the calibration cutoff, invariance to future arrivals, ordered nonnegative bounds, and reproduced scored coverage. | Team review pending |

| 2026-12-02 | OpenAI Codex | User asked to continue with the staffing scenario. Codex implemented point and upper-bound roster rules, defined illustrative capacity and cost settings, and summarized the validation results. | Checked known arithmetic cases, common scoring rows, cost units, and that changing realized arrivals did not alter requested rosters. | Team review pending |

| 2026-12-02 | OpenAI Codex | User asked to continue with the dashboard. Codex built the historical week and model selector, parameterized scenario views, and offline HTML export. | Compared default and sensitivity outputs with the staffing results, generated HTML from the validation files, and checked filter handlers with a simulated DOM. Streamlit installation and a visual browser run were unavailable in the execution environment. | Team review pending |

| 2026-12-02 | OpenAI Codex | User asked to continue with robustness and the reserved holdout. Codex implemented a baseline fallback, replayed missing hourly inputs, and ran the previously specified model, interval and staffing comparison on the holdout. | Verified matched rows, issue-time cutoff, baseline substitution, independent MAE and coverage recalculations, and dates and counts. No hyperparameters or policies were selected using holdout outcomes. | Team review pending |

| 2026-12-02 | OpenAI Codex | User requested a Vercel app with the real data. Codex added a local file picker and deployed the data-free shell after checking the package's published license information and dataset documentation. | Verified the generated shell contains no forecast payload and that the browser-side loader processes the real 27-week export in a simulated DOM. | Team review pending |

| 2026-12-02 | OpenAI Codex | User confirmed permission to host the Iowa validation dashboard. Codex deployed the preloaded historical export to Vercel. | Verified the export contains 27 validation weeks, no holdout dates, and the same default simulated cost of 599.4. Vercel reported the production deployment ready. | Team review pending |

| 2026-12-02 | OpenAI Codex | User asked to improve the live dashboard design. Codex reorganized the forecast and staffing controls, added a weekly forecast summary, and implemented a staffing period switch. | Rebuilt with the identical historical data payload and checked the week, model, capacity, cost and scope controls against the existing scenario results. | Team review pending |

| 2026-12-03 | OpenAI Codex | User asked to make the dashboard easy to understand. Codex clarified the historical replay, added a worked example from the selected week, and set the replay to open on the proposal's weekday-and-shift fallback and the selected historical week. | Verified the historical data payload matched the previous release and tested the example, model choice, validation scope, and scenario controls against the existing calculations. | Team review pending |

| 2026-12-03 | OpenAI Codex | User asked whether to improve the model after discussing omitted holiday features. Codex built and ran a pre-holdout comparison of a shared holiday flag and separate holiday families. | Checked the calendar flags against the workbook-derived indicators and verified that the 143 scored weeks end before the existing final holdout. Recomputed the changes in MAE from the generated forecasts. | Team review pending |
| 2026-12-03 | OpenAI Codex | User asked about temperature after the holiday experiment. Codex tested the same shift's temperature from one week ago and the preceding four-week average on the shared holiday model. | Verified that the control forecasts reproduced exactly, that future temperature changes left all 21 issue-time features unchanged, and that the final holdout was outside the scoring period. | Team review pending |
| 2026-12-03 | OpenAI Codex | User asked to continue with the proposed 75th-percentile staffing experiment. Codex added rolling residual calibration at the 75th percentile and compared six configurations on the original validation shifts. | Independently recalculated roster counts, shortages, and cost for all six configurations in the primary scenario from previously issued forecasts. | Team review pending |
| 2026-12-03 | OpenAI Codex | Consolidated the dashboard and follow-up experiments for submission review. The RData comparison exposed 168 corrupted temperatures in the earlier workbook. Corrected the weather evidence and reran the final evaluation from the pinned source. | Verified the source blob against upstream, compared arrival fields, and reproduced the core results in an isolated directory with exact source files. Teammate review and a fresh dependency install remain pending. | Team review pending |

| 2026-12-03 | OpenAI Codex | User asked how the export error happened and to fix it. Codex traced the affected Excel cells to missing decimal separators and added a shared temperature validation check before weather and holdout analysis. | Compared rows against the original RData conversion. Confirmed the original workbook is rejected with 168 implausible values and the direct RData export passes. | Team review pending |

### December 3, 2026 — Fresh-clone verification and PR #1

**AI assistance.** Camille asked OpenAI Codex to review the PR and guide her through a fresh-clone run. Codex found that the holiday experiment command referenced an `.xlsx` file while the setup generated a `.csv`. It also found an outdated README link. Codex corrected both references, reran the holiday experiment successfully, and submitted the GitHub review on Camille’s behalf at her request.

**December 10 reporting and scope review.** Codex separated validation selection from the final holdout result in the dashboard, checked chronological input boundaries, and verified the replay against the pinned validation source. The reporting update did not select or refit the model on holdout results.

## Evaluation history

The earlier analysis in [commit 0124956](https://github.com/catarinaleandro/er-demand-forecaster/tree/012495600f4be6cdda1fc4929bea48f2649f0e3f) scored the validation-selected boosting model and a pre-specified benchmark on the same holdout. Both results were already observed. The revised reporting path scores the selected boosting model alone and confines comparisons and fallback experiments to validation. Codex updated the code, documentation, and dashboard. The update preserves the previously recorded boosting result of 6.517 MAE and does not establish a new independent test.

**Human verification of the earlier implementation.** Camille ran the project herself from a fresh clone at `bb33471`. She reproduced the holdout MAEs of **6.414** for the weekday-and-shift average and **6.517** for seven-leaf boosting across **525 shifts**. She also reproduced the staffing results, verified the September 25 example in the offline dashboard, and confirmed that the missing-week test still issued all **21 forecasts and intervals**. She personally checked both documentation fixes at `56d71ca` and confirmed that interval calibration uses errors only from shifts that had already finished.
