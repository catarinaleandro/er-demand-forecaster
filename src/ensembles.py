"""Compare tree ensembles and test demand-lag features on rolling ED forecasts."""

import argparse
from functools import partial
from pathlib import Path
from time import perf_counter

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder

from baselines import MODELS, audit_and_aggregate, backtest, load_hourly, score
from regression import CATEGORICAL, FEATURES, MODEL, build_features, poisson_pipeline, predict_at_origins


CALENDAR_FEATURES = [*CATEGORICAL, "weeks_since_start"]
SEED = 42
ENSEMBLES = {
    "random_forest": (FEATURES, partial(
        RandomForestRegressor, n_estimators=100, max_depth=8, min_samples_leaf=20,
        random_state=SEED, n_jobs=1,
    )),
    "boosting_7_leaves": (FEATURES, partial(
        HistGradientBoostingRegressor, loss="absolute_error", max_leaf_nodes=7,
        learning_rate=0.05, max_iter=100, min_samples_leaf=30, early_stopping=False,
        random_state=SEED,
    )),
    "boosting_15_leaves": (FEATURES, partial(
        HistGradientBoostingRegressor, loss="absolute_error", max_leaf_nodes=15,
        learning_rate=0.05, max_iter=100, min_samples_leaf=30, early_stopping=False,
        random_state=SEED,
    )),
}


def tree_pipeline(estimator_factory):
    preprocessing = ColumnTransformer([
        ("calendar", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATEGORICAL),
    ], remainder="passthrough")
    return make_pipeline(preprocessing, estimator_factory())


def compare_models(shifts, start, end):
    tick = perf_counter()
    forecasts = backtest(shifts, start, end)
    baseline_seconds = perf_counter() - tick
    features = build_features(shifts)
    runtimes = {}

    def run(model, columns, factory):
        tick = perf_counter()
        forecasts[model] = predict_at_origins(forecasts, shifts, features, columns, factory)
        runtimes[model] = perf_counter() - tick

    run(MODEL, FEATURES, poisson_pipeline)
    for model, (columns, estimator) in ENSEMBLES.items():
        run(model, columns, partial(tree_pipeline, estimator))

    # Hold the configuration and eligible rows fixed to isolate the lag features.
    _, estimator = ENSEMBLES["boosting_7_leaves"]
    ablation = "boosting_7_leaves_without_lags"
    run(ablation, CALENDAR_FEATURES, partial(tree_pipeline, estimator))

    metrics = score(forecasts, [*MODELS, MODEL, *ENSEMBLES, ablation])
    metrics["fit_and_predict_seconds"] = metrics["model"].map(runtimes)
    return forecasts, metrics, baseline_seconds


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
        forecasts, metrics, baseline_seconds = compare_models(shifts, args.start, args.end)
    except (ValueError, ImportError, OSError) as error:
        parser.error(str(error))

    args.output.mkdir(parents=True, exist_ok=True)
    forecasts.to_csv(args.output / "forecasts.csv", index=False)
    metrics.to_csv(args.output / "metrics.csv", index=False)
    print(metrics.to_string(index=False))
    print(f"Combined baseline backtest: {baseline_seconds:.3f} seconds")


if __name__ == "__main__":
    main()
