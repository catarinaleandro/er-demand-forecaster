"""Run the frozen Iowa ED holdout comparison and input robustness checks."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from baselines import SHIFT, WEEK, audit_and_aggregate, load_hourly, read_iowa_temperature, score
from staffing import DEFAULT_CAPACITIES, DEFAULT_COST_RATIOS, simulate
from uncertainty import BASELINE, BOOSTING, MODELS, UPPER, evaluate, point_forecasts, residual_intervals


VALIDATION_START = pd.Timestamp("2017-01-02")
HOLDOUT_START = pd.Timestamp("2017-10-02")
HOLDOUT_END = pd.Timestamp("2018-04-01")
HOLIDAYS = ["xmas", "xmas2", "nye", "nyd", "thx", "thx1", "ind"]


def calibrated_policy(forecasts):
    baseline_band = residual_intervals(forecasts, BASELINE)
    boosting_band = residual_intervals(forecasts, BOOSTING)
    fallback = forecasts[BOOSTING].isna() & forecasts[BASELINE].notna()
    used = forecasts.copy()
    used.loc[fallback, BOOSTING] = used.loc[fallback, BASELINE]
    boosting_band.loc[fallback] = baseline_band.loc[fallback]
    methods = {
        f"{BASELINE}_residual": baseline_band.assign(point_model=BASELINE),
        f"{BOOSTING}_residual": boosting_band.assign(point_model=BOOSTING),
    }
    return used.assign(baseline_fallback=fallback), methods


def stress_missing_inputs(raw):
    timestamp = pd.to_datetime(raw[["Year", "Month", "Day", "Hour"]])
    known_raw = raw.loc[timestamp.lt(HOLDOUT_START)]
    known_hours = timestamp.loc[known_raw.index]
    origin = HOLDOUT_START - WEEK
    scenarios = {
        "complete_history": known_raw,
        "missing_hour_one_week_earlier": known_raw.loc[known_hours.ne(origin - WEEK)],
        "missing_whole_previous_week": known_raw.loc[
            ~known_hours.between(origin - WEEK, origin, inclusive="left")
        ],
    }
    rows = []
    for scenario, sample in scenarios.items():
        audit, shifts = audit_and_aggregate(sample)
        forecasts, methods = calibrated_policy(point_forecasts(shifts, VALIDATION_START, HOLDOUT_START))
        week = forecasts.loc[forecasts["forecast_origin"].eq(origin)]
        bounds = methods[f"{BOOSTING}_residual"].loc[week.index]
        rows.append({
            "scenario": scenario,
            "removed_hours": len(known_raw) - len(sample),
            "excluded_shifts": audit["excluded_shifts"],
            "fallback_shifts": int(week["baseline_fallback"].sum()),
            "available_point_forecasts": int(week[BOOSTING].notna().sum()),
            "available_intervals": int(bounds[["lower", "upper"]].notna().all(axis=1).sum()),
            "mae": (week["actual"] - week[BOOSTING]).abs().mean(),
        })
    return pd.DataFrame(rows)


def stress_segments(raw, paired, high_demand_threshold, temperature):
    timestamp = pd.to_datetime(raw[["Year", "Month", "Day", "Hour"]]).dt.floor("8h")
    flags = pd.DataFrame({
        "holiday": raw[HOLIDAYS].eq(1).any(axis=1),
        "game_day": raw["game_day"].eq(1),
        "temp": temperature,
    }).groupby(timestamp).agg({"holiday": "any", "game_day": "any", "temp": "mean"})
    historic = flags.loc[flags.index + SHIFT <= VALIDATION_START, "temp"]
    cold, hot = historic.quantile([0.10, 0.90])
    joined = paired.join(flags, on="target_shift")
    masks = {
        "holiday": joined["holiday"].eq(True),
        "game_day": joined["game_day"].eq(True),
        "coldest_historical_decile": joined["temp"].le(cold),
        "hottest_historical_decile": joined["temp"].ge(hot),
        "high_arrival_count": joined["actual"].ge(high_demand_threshold),
    }
    rows = []
    for segment, mask in masks.items():
        group = joined.loc[mask]
        for model in MODELS:
            error = group["actual"] - group[model]
            rows.append({"segment": segment, "model": model, "shifts": len(group),
                         "mae": error.abs().mean(), "underprediction_rate": error.gt(0).mean()})
    return pd.DataFrame(rows)


def final_results(raw):
    temperature = read_iowa_temperature(raw)
    _, shifts = audit_and_aggregate(raw)
    forecasts, methods = calibrated_policy(point_forecasts(shifts, VALIDATION_START, HOLDOUT_END))
    # Validation and earlier completed holdout shifts supply calibration errors only as they become available.
    holdout = forecasts.loc[forecasts["forecast_origin"].ge(HOLDOUT_START)]
    prior_history = shifts.loc[shifts.index + SHIFT <= VALIDATION_START].dropna()
    high_demand_threshold = int(np.ceil(prior_history.quantile(UPPER)))
    paired, coverage, high_demand = evaluate(holdout, methods, high_demand_threshold)
    metrics = score(paired, MODELS)
    training = shifts.loc[shifts.index + SHIFT <= HOLDOUT_START]
    seasonal_scale = (training - training.shift(freq=WEEK)).abs().mean()
    metrics["mase"] = metrics["mae"] / seasonal_scale
    absolute_errors = paired[MODELS].sub(paired["actual"], axis=0).abs()
    weekly_mae = absolute_errors.groupby(paired["forecast_origin"]).mean()
    weekly_mae["boosting_minus_baseline_mae"] = weekly_mae[BOOSTING] - weekly_mae[BASELINE]
    details = pd.concat([paired.join(bounds).assign(interval=name) for name, bounds in methods.items()], ignore_index=True)
    _, staffing = simulate(details, DEFAULT_CAPACITIES, DEFAULT_COST_RATIOS)
    segments = stress_segments(raw, paired, high_demand_threshold, temperature)
    return {"point_metrics": metrics, "weekly_mae": weekly_mae.reset_index(), "interval_metrics": coverage,
            "high_demand_metrics": high_demand, "staffing_metrics": staffing, "stress_segments": segments,
            "intervals": details}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Audited Iowa workbook with the original temperature and calendar fields")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--robustness-only", action="store_true", help="Run missing-input checks on validation only")
    args = parser.parse_args()
    try:
        raw = load_hourly(args.input)
        results = {"missing_input_stress": stress_missing_inputs(raw)}
        if not args.robustness_only:
            results.update(final_results(raw))
    except (KeyError, ValueError, OSError) as error:
        parser.error(str(error))
    args.output.mkdir(parents=True, exist_ok=True)
    for name, frame in results.items():
        frame.to_csv(args.output / f"{name}.csv", index=False)
    print(results["missing_input_stress"].to_string(index=False))
    if not args.robustness_only:
        print(results["point_metrics"].to_string(index=False))
        print(results["interval_metrics"].to_string(index=False))


if __name__ == "__main__":
    main()
