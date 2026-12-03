"""Compare holiday features on rolling forecasts before the final holdout."""

import argparse
from functools import partial
from pathlib import Path

import pandas as pd

from baselines import audit_and_aggregate, backtest, load_hourly, score
from ensembles import ENSEMBLES, tree_pipeline
from final_evaluation import HOLDOUT_START
from regression import build_features, predict_at_origins
from uncertainty import BASELINE, BOOSTING


START = pd.Timestamp("2015-01-05")
HOLIDAY_MODELS = {
    "boosting_any_holiday": ["any_holiday"],
    "boosting_holiday_families": ["christmas", "thanksgiving", "new_year", "independence_day"],
}


def holiday_features(dates):
    """Construct scheduled US holiday flags directly from the forecast date."""
    month, day, weekday = dates.month, dates.day, dates.dayofweek
    flags = pd.DataFrame({
        "christmas": (month == 12) & ((day == 25) | (day == 26)),
        "thanksgiving": (month == 11) & (((weekday == 3) & (day >= 22) & (day <= 28))
                                       | ((weekday == 4) & (day >= 23) & (day <= 29))),
        "new_year": ((month == 12) & (day == 31)) | ((month == 1) & (day == 1)),
        "independence_day": (month == 7) & (day == 4),
    }, index=dates)
    flags["any_holiday"] = flags.any(axis=1)
    return flags.astype(int)


def run_experiment(shifts):
    # Restrict all fitting and scoring inputs to the period before the final holdout.
    shifts = shifts.loc[shifts.index < HOLDOUT_START]
    forecasts = backtest(shifts, START, HOLDOUT_START)
    flags = holiday_features(shifts.index)
    features = build_features(shifts).join(flags)
    columns, estimator = ENSEMBLES[BOOSTING]
    factory = partial(tree_pipeline, estimator)
    specifications = {BOOSTING: [], **HOLIDAY_MODELS}
    for model, extra in specifications.items():
        forecasts[model] = predict_at_origins(forecasts, shifts, features, [*columns, *extra], factory)

    forecasts = forecasts.join(flags, on="target_shift")
    models = [BASELINE, *specifications]
    diagnostics = []
    segments = {"all_shifts": pd.Series(True, index=forecasts.index)}
    segments.update({name: forecasts[name].eq(1) for name in flags.columns})
    for segment, selected in segments.items():
        diagnostics.append(score(forecasts.loc[selected], models).assign(segment=segment))
    return forecasts, pd.concat(diagnostics, ignore_index=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        _, shifts = audit_and_aggregate(load_hourly(args.input))
        forecasts, metrics = run_experiment(shifts)
    except (ValueError, ImportError, OSError) as error:
        parser.error(str(error))
    args.output.mkdir(parents=True, exist_ok=True)
    forecasts.to_csv(args.output / "holiday_forecasts.csv", index=False)
    metrics.to_csv(args.output / "holiday_metrics.csv", index=False)
    print(metrics[["segment", "model", "mae", "rmse", "scored_shifts", "scored_origins"]].to_string(index=False))


if __name__ == "__main__":
    main()
