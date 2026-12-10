"""Replay the 27 scored validation weeks with the last Sunday shift delayed."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from baselines import SHIFT, WEEK, audit_and_aggregate, load_hourly
from final_evaluation import HOLDOUT_START, VALIDATION_START, calibrated_policy
from uncertainty import BOOSTING, MIN_CALIBRATION_ORIGINS, MODELS, point_forecasts


def scored_rows(week, methods, scenario):
    for model in MODELS:
        bounds = methods[f"{model}_residual"].loc[week.index]
        available = bounds[["lower", "upper"]].notna().all(axis=1)
        yield pd.DataFrame({
            "scenario": scenario,
            "model": model,
            "forecast_origin": week["forecast_origin"],
            "fallback": week["baseline_fallback"] if model == BOOSTING else False,
            "point_available": week[model].notna(),
            "interval_available": available,
            "absolute_error": (week["actual"] - week[model]).abs(),
            "covered": week["actual"].between(bounds["lower"], bounds["upper"]).where(available),
        })


def validation_replay(shifts):
    complete = point_forecasts(shifts, VALIDATION_START, HOLDOUT_START)
    clean, clean_methods = calibrated_policy(complete)
    first_scored_origin = VALIDATION_START + MIN_CALIBRATION_ORIGINS * WEEK

    rows = []
    for origin, week in clean.loc[clean["forecast_origin"].ge(first_scored_origin)].groupby("forecast_origin"):
        rows.extend(scored_rows(week, clean_methods, "complete_history"))

        delayed_shift = origin - SHIFT
        late_shifts = shifts.copy()
        late_shifts.loc[delayed_shift] = np.nan
        late_week = point_forecasts(late_shifts, origin, origin + WEEK)

        # Replay each delay independently. Earlier forecasts stay fixed, and the
        # unreported Sunday outcome is also unavailable for interval calibration.
        history = complete.loc[complete["forecast_origin"].lt(origin)].copy()
        history.loc[history["target_shift"].eq(delayed_shift), "actual"] = np.nan
        replay = pd.concat([history, late_week], ignore_index=True)
        forecasts, methods = calibrated_policy(replay)
        rows.extend(scored_rows(forecasts.loc[forecasts["forecast_origin"].eq(origin)],
                                methods, "late_sunday_shift"))
    return pd.concat(rows, ignore_index=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Iowa hourly CSV converted from the pinned RData")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    _, shifts = audit_and_aggregate(load_hourly(args.input))
    rows = validation_replay(shifts)
    metrics = {
        "scored_shifts": ("forecast_origin", "size"),
        "point_forecasts": ("point_available", "sum"),
        "prediction_intervals": ("interval_available", "sum"),
        "fallback_shifts": ("fallback", "sum"),
        "mae": ("absolute_error", "mean"),
        "coverage": ("covered", "mean"),
    }
    summary = rows.groupby(["scenario", "model"], sort=False).agg(
        weeks=("forecast_origin", "nunique"), **metrics
    )
    weekly = rows.groupby(["scenario", "model", "forecast_origin"], sort=False).agg(**metrics)

    args.output.mkdir(parents=True, exist_ok=True)
    summary.to_csv(args.output / "late_data_summary.csv")
    weekly.to_csv(args.output / "late_data_by_week.csv")
    print(summary.to_string())


if __name__ == "__main__":
    main()
