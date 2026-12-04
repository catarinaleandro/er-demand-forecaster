"""Compare lagged Iowa temperatures on the same pre-holdout forecast weeks."""

import argparse
from functools import partial
from pathlib import Path

import pandas as pd

from baselines import SHIFT, WEEK, audit_and_aggregate, backtest, load_hourly, read_iowa_temperature, score
from ensembles import ENSEMBLES, tree_pipeline
from final_evaluation import HOLDOUT_START
from holiday_experiment import HOLIDAY_MODELS, START, holiday_features
from regression import build_features, predict_at_origins
from uncertainty import BASELINE, BOOSTING


CONTROL = "boosting_any_holiday"
WEATHER = "boosting_any_holiday_with_past_temperature"


def temperature_inputs(raw, shifts):
    hourly = pd.to_datetime(raw[["Year", "Month", "Day", "Hour"]])
    known = hourly.lt(HOLDOUT_START)
    temperatures = pd.DataFrame({
        "hour": hourly.loc[known],
        "temperature": read_iowa_temperature(raw.loc[known]),
    })
    grouped = temperatures.groupby(temperatures["hour"].dt.floor("8h")).agg(
        hours=("hour", "nunique"), rows=("hour", "size"),
        observed=("temperature", "count"), mean=("temperature", "mean"),
    )
    complete = grouped[["hours", "rows", "observed"]].eq(8).all(axis=1)
    actual = grouped["mean"].where(complete).reindex(shifts.index)
    prior = pd.concat([actual.shift(freq=k * WEEK).reindex(shifts.index) for k in range(1, 5)], axis=1)
    features = pd.DataFrame({
        "temperature_last_week": prior.iloc[:, 0],
        "temperature_four_week_average": prior.mean(axis=1, skipna=False),
    })
    return actual, features


def run_experiment(raw):
    _, shifts = audit_and_aggregate(raw)
    shifts = shifts.loc[shifts.index < HOLDOUT_START]
    actual_temp, weather = temperature_inputs(raw, shifts)
    features = build_features(shifts).join(holiday_features(shifts.index)).join(weather)
    forecasts = backtest(shifts, START, HOLDOUT_START)
    columns, estimator = ENSEMBLES[BOOSTING]
    control = [*columns, *HOLIDAY_MODELS[CONTROL]]
    for model, inputs in [(CONTROL, control), (WEATHER, [*control, *weather.columns])]:
        forecasts[model] = predict_at_origins(forecasts, shifts, features, inputs, partial(tree_pipeline, estimator))

    # Realized target weather classifies evaluation slices only.
    historic = actual_temp.loc[actual_temp.index + SHIFT <= START].dropna()
    cold, hot = historic.quantile([0.10, 0.90])
    target_temp = actual_temp.reindex(forecasts["target_shift"]).to_numpy()
    segments = {
        "all_shifts": forecasts["actual"].notna(),
        "coldest_historical_decile": target_temp <= cold,
        "hottest_historical_decile": target_temp >= hot,
    }
    results = [score(forecasts.loc[rows], [BASELINE, CONTROL, WEATHER]).assign(segment=label)
               for label, rows in segments.items() if rows.any()]
    return forecasts, pd.concat(results, ignore_index=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Audited Iowa workbook with the original temperature field")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        forecasts, metrics = run_experiment(load_hourly(args.input))
    except (KeyError, ValueError, ImportError, OSError) as error:
        parser.error(str(error))
    args.output.mkdir(parents=True, exist_ok=True)
    forecasts.to_csv(args.output / "weather_forecasts.csv", index=False)
    metrics.to_csv(args.output / "weather_metrics.csv", index=False)
    print(metrics[["segment", "model", "mae", "rmse", "scored_shifts", "scored_origins"]].to_string(index=False))


if __name__ == "__main__":
    main()
