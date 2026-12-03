"""Compare point, 75th-percentile, and upper-bound staffing plans on validation."""

import argparse
from pathlib import Path

import pandas as pd

from final_evaluation import HOLDOUT_START, VALIDATION_START
from staffing import DEFAULT_CAPACITIES, DEFAULT_COST_RATIOS, POLICIES, simulate
from uncertainty import MODELS, residual_intervals


MID_POLICY = "percentile_75"


def compare_policies(forecasts):
    forecasts = forecasts.loc[
        forecasts["forecast_origin"].ge(VALIDATION_START) & forecasts["target_shift"].lt(HOLDOUT_START)
    ]
    matched_fields = forecasts[["actual", *MODELS]].notna().all(axis=1)
    interval_rows = []
    for model in MODELS:
        upper = residual_intervals(forecasts, model)["upper"]
        middle = residual_intervals(forecasts, model, upper_quantile=0.75)["upper"]
        matched_fields &= upper.notna() & middle.notna()
        interval_rows.append(forecasts.assign(interval=f"{model}_residual", upper=upper, percentile_75=middle))

    intervals = pd.concat([rows.loc[matched_fields] for rows in interval_rows], ignore_index=True)
    return simulate(intervals, DEFAULT_CAPACITIES, DEFAULT_COST_RATIOS, policies=[*POLICIES, MID_POLICY])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("forecasts", type=Path, help="Pre-holdout forecasts.csv from ensembles.py")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        forecasts = pd.read_csv(args.forecasts, parse_dates=["forecast_origin", "target_shift"])
        outcomes, metrics = compare_policies(forecasts)
    except (KeyError, ValueError, OSError) as error:
        parser.error(str(error))

    args.output.mkdir(parents=True, exist_ok=True)
    metrics.to_csv(args.output / "percentile_staffing_metrics.csv", index=False)
    outcomes.to_csv(args.output / "percentile_staffing_outcomes.csv", index=False)
    print(metrics.query("patients_per_physician == 10 and shortage_to_excess_cost_ratio == 3").to_string(index=False))


if __name__ == "__main__":
    main()
