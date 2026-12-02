"""Compare a regularized Poisson regression with both Iowa ED baselines."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import PoissonRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from baselines import MODELS, WEEK, audit_and_aggregate, backtest, load_hourly, score


MODEL = "poisson_regression"
CATEGORICAL = ["weekday_shift", "month"]
NUMERIC = ["same_shift_last_week", "four_week_same_shift_average", "weeks_since_start"]
FEATURES = CATEGORICAL + NUMERIC
ALPHA = 0.1


def build_features(shifts):
    dates = shifts.index
    weekly_lags = pd.concat([shifts.shift(freq=week * WEEK) for week in range(1, 5)], axis=1)
    return pd.DataFrame({
        "weekday_shift": dates.dayofweek * 3 + dates.hour // 8,
        "month": dates.month,
        "same_shift_last_week": weekly_lags.iloc[:, 0].reindex(dates),
        "four_week_same_shift_average": weekly_lags.mean(axis=1, skipna=False).reindex(dates),
        "weeks_since_start": (dates - dates[0]) / WEEK,
    }, index=dates)


def predict_at_origins(forecasts, shifts, features, columns, estimator_factory):
    """Fit on complete historical rows and preserve the shared forecast grid."""
    features = features.dropna()
    training = features.assign(actual=shifts).dropna()
    predictions = pd.Series(np.nan, index=forecasts.index)
    for origin, week in forecasts.groupby("forecast_origin"):
        history = training.loc[training.index < origin]
        future = features.reindex(pd.DatetimeIndex(week["target_shift"]))
        available = future.notna().all(axis=1).to_numpy()
        if history.empty or not available.any():
            continue

        model = estimator_factory()
        model.fit(history[columns], history["actual"])
        predictions.loc[week.index[available]] = model.predict(future.loc[available, columns])

    return predictions


def poisson_pipeline():
    preprocessing = ColumnTransformer([
        ("calendar", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
        ("numeric", StandardScaler(), NUMERIC),
    ])
    return make_pipeline(preprocessing, PoissonRegressor(alpha=ALPHA, max_iter=1000))


def add_regression(forecasts, shifts):
    predictions = predict_at_origins(forecasts, shifts, build_features(shifts), FEATURES, poisson_pipeline)
    return forecasts.assign(**{MODEL: predictions})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--start", required=True, help="First forecast date (YYYY-MM-DD)")
    parser.add_argument("--end", required=True, help="Exclusive evaluation end date (YYYY-MM-DD)")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    try:
        start = pd.Timestamp(args.start)
        end = pd.Timestamp(args.end)
        if any(pd.isna(date) or date.tz is not None or date != date.normalize() for date in (start, end)):
            raise ValueError("Use calendar dates without a time or timezone.")
        _, shifts = audit_and_aggregate(load_hourly(args.input))
        forecasts = add_regression(backtest(shifts, start, end), shifts)
        metrics = score(forecasts, [*MODELS, MODEL])
    except (ValueError, ImportError, OSError) as error:
        parser.error(str(error))

    args.output.mkdir(parents=True, exist_ok=True)
    forecasts.to_csv(args.output / "forecasts.csv", index=False)
    metrics.to_csv(args.output / "metrics.csv", index=False)
    print(metrics.to_string(index=False))


if __name__ == "__main__":
    main()
