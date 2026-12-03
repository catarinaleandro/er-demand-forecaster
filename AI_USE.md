# AI assistance log

Follow the course AI policy; confirm any disclosure format with the instructor. Team members remain responsible for submitted work, source citations, code correctness, and interpretation.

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

| 2026-12-03 | OpenAI Codex | User asked whether to improve the model after discussing omitted holiday features. Codex built and ran a pre-holdout comparison of a shared holiday flag and separate holiday families. | Checked the calendar flags against the workbook-derived indicators and verified that the 143 scored weeks end before the existing final holdout. Recomputed the changes in MAE from the generated forecasts. | Team review pending |

| 2026-12-03 | OpenAI Codex | User asked about temperature after the holiday experiment. Codex tested the same shift's temperature from one week ago and the preceding four-week average on the shared holiday model. | Verified that the control forecasts reproduced exactly, that future temperature changes left all 21 issue-time features unchanged, and that the final holdout was outside the scoring period. | Team review pending |

| 2026-12-03 | OpenAI Codex | User asked to continue with the proposed 75th-percentile staffing experiment. Codex added rolling residual calibration at the 75th percentile and compared six configurations on the original validation shifts. | Independently recalculated roster counts, shortages, and cost for all six configurations in the primary scenario from previously issued forecasts. | Team review pending |

For each later use record the prompt/task summary, affected notebook/code sections, what was accepted or revised, checks performed, and reviewer. Retain non-sensitive prompt/output excerpts when required by the course. Do not invent experiments, citations, results, or human approvals. Do not upload restricted data, credentials, or confidential records to AI services.
