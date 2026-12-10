"""Compare 80 percent ED prediction intervals on rolling forecast origins."""

import argparse
from functools import partial
from pathlib import Path

import numpy as np
import pandas as pd

from baselines import SHIFT, audit_and_aggregate, backtest, load_hourly
from ensembles import ENSEMBLES, tree_pipeline
from regression import build_features, predict_at_origins


BASELINE = "weekday_shift_mean"
BOOSTING = "boosting_7_leaves"
MODELS = [BASELINE, BOOSTING]
LOWER, UPPER = 0.10, 0.90
MIN_CALIBRATION_ORIGINS = 12


def residual_intervals(forecasts, model, *, upper_quantile=UPPER):
    if not LOWER < upper_quantile < 1:
        raise ValueError("The upper quantile must be between the lower quantile and one.")
    residual = forecasts["actual"] - forecasts[model]
    bounds = pd.DataFrame(index=forecasts.index, columns=["lower", "upper"], dtype=float)
    # A forecast outcome is observable after the entire eight-hour shift ends.
    completed_at = forecasts["target_shift"] + SHIFT
    for origin, week in forecasts.groupby("forecast_origin"):
        observed = residual.loc[completed_at.le(origin) & forecasts["forecast_origin"].lt(origin)].dropna()
        if forecasts.loc[observed.index, "forecast_origin"].nunique() < MIN_CALIBRATION_ORIGINS:
            continue
        lower, upper = observed.quantile([LOWER, upper_quantile])
        bounds.loc[week.index, "lower"] = (week[model] + lower).clip(lower=0)
        bounds.loc[week.index, "upper"] = (week[model] + upper).clip(lower=0)
    return bounds


def point_forecasts(shifts, start, end, *, include_baselines=True):
    forecasts = backtest(shifts, start, end, include_baselines=include_baselines)
    features = build_features(shifts)
    columns, estimator = ENSEMBLES[BOOSTING]
    forecasts[BOOSTING] = predict_at_origins(forecasts, shifts, features, columns, partial(tree_pipeline, estimator))
    return forecasts


def build_intervals(shifts, start, end):
    forecasts = point_forecasts(shifts, start, end)
    features = build_features(shifts)
    columns, estimator = ENSEMBLES[BOOSTING]

    methods = {}
    for model in MODELS:
        methods[f"{model}_residual"] = residual_intervals(forecasts, model).assign(point_model=model)

    quantile_predictions = []
    for quantile in (LOWER, UPPER):
        quantile_estimator = partial(estimator, loss="quantile", quantile=quantile)
        model = partial(tree_pipeline, quantile_estimator)
        quantile_predictions.append(predict_at_origins(forecasts, shifts, features, columns, model))
    raw_lower, raw_upper = quantile_predictions
    methods[f"{BOOSTING}_direct_quantile"] = pd.DataFrame({
        "lower": np.minimum(raw_lower, raw_upper).clip(lower=0),
        "upper": np.maximum(raw_lower, raw_upper).clip(lower=0),
        "point_model": BOOSTING,
    })
    crossed = int(raw_lower.gt(raw_upper).sum())
    return forecasts, methods, crossed


def evaluate(forecasts, methods, high_demand_threshold, *, models=MODELS):
    common = forecasts[["actual", *models]].notna().all(axis=1)
    for bounds in methods.values():
        common &= bounds[["lower", "upper"]].notna().all(axis=1)
    paired = forecasts.loc[common]
    if paired.empty:
        raise ValueError("No common scored shifts after the interval calibration warm-up.")

    actual = paired["actual"]
    high_demand = actual.ge(high_demand_threshold)
    interval_rows, points = [], []
    for method, bounds in methods.items():
        values = bounds.loc[paired.index]
        lower_error, upper_error = actual - values["lower"], actual - values["upper"]
        lower_pinball = np.maximum(LOWER * lower_error, (LOWER - 1) * lower_error)
        upper_pinball = np.maximum(UPPER * upper_error, (UPPER - 1) * upper_error)
        interval_rows.append({
            "interval": method,
            "scored_shifts": len(paired),
            "coverage": (lower_error.ge(0) & upper_error.le(0)).mean(),
            "mean_width": (values["upper"] - values["lower"]).mean(),
            "miss_below": lower_error.lt(0).mean(),
            "miss_above": upper_error.gt(0).mean(),
            "mean_pinball": ((lower_pinball + upper_pinball) / 2).mean(),
            "high_demand_above_upper": upper_error.loc[high_demand].gt(0).mean(),
        })
    for model in models:
        error = (actual - paired[model]).loc[high_demand]
        points.append({
            "model": model,
            "high_demand_threshold": high_demand_threshold,
            "high_demand_shifts": len(error),
            "high_demand_mae": error.abs().mean(),
            "mean_underprediction": error.clip(lower=0).mean(),
            "underprediction_rate": error.gt(0).mean(),
        })
    return paired, pd.DataFrame(interval_rows), pd.DataFrame(points)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--start", required=True, type=pd.Timestamp, help="First forecast date (YYYY-MM-DD)")
    parser.add_argument("--end", required=True, type=pd.Timestamp, help="Exclusive evaluation end date (YYYY-MM-DD)")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        if any(pd.isna(date) or date.tz is not None or date != date.normalize() for date in (args.start, args.end)):
            raise ValueError("Use calendar dates without a time or timezone.")
        _, shifts = audit_and_aggregate(load_hourly(args.input))
        history = shifts.loc[shifts.index + SHIFT <= args.start].dropna()
        threshold = int(np.ceil(history.quantile(UPPER)))
        forecasts, methods, crossed = build_intervals(shifts, args.start, args.end)
        paired, intervals, high_demand = evaluate(forecasts, methods, threshold)
    except (ValueError, ImportError, OSError) as error:
        parser.error(str(error))

    args.output.mkdir(parents=True, exist_ok=True)
    intervals.to_csv(args.output / "interval_metrics.csv", index=False)
    high_demand.to_csv(args.output / "high_demand_metrics.csv", index=False)
    details = [paired.join(bounds).assign(interval=name) for name, bounds in methods.items()]
    pd.concat(details, ignore_index=True).to_csv(args.output / "intervals.csv", index=False)
    print(intervals.to_string(index=False))
    print(high_demand.to_string(index=False))
    print(f"Direct quantile crossings reordered across all forecast weeks: {crossed}")


if __name__ == "__main__":
    main()
