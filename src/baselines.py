"""Audit hourly Iowa ED arrivals and backtest two shift-level baselines."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd


SHIFT = pd.Timedelta(hours=8)
WEEK = pd.Timedelta(days=7)
HOLDOUT_START = pd.Timestamp("2017-10-02")
MODELS = ["seasonal_naive", "weekday_shift_mean"]


def load_hourly(path):
    if path.suffix.lower() == ".xlsx":
        return pd.read_excel(path)
    if path.suffix.lower() == ".csv":
        return pd.read_csv(path, sep=None, engine="python")
    raise ValueError("Supply the Iowa XLSX workbook or its CSV export.")


def read_iowa_temperature(raw):
    """Reject impossible ambient values before using temperature in any analysis."""
    temperature = pd.to_numeric(raw["temp"], errors="raise")
    invalid = temperature.notna() & temperature.abs().gt(200)
    if invalid.any():
        raise ValueError(
            f"Found {int(invalid.sum())} implausible Iowa temperatures. "
            "Use the CSV converted directly from the pinned RData source."
        )
    return temperature


def audit_and_aggregate(raw):
    required = {"Year", "Month", "Day", "Hour", "Arrivals"}
    if missing := required.difference(raw.columns):
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")
    if raw.empty:
        raise ValueError("The input contains no observations.")

    parts = raw[["Year", "Month", "Day", "Hour"]].apply(pd.to_numeric, errors="coerce")
    arrivals = pd.to_numeric(raw["Arrivals"], errors="coerce")
    if not (np.isfinite(parts) & parts.mod(1).eq(0)).all().all():
        raise ValueError("Timestamp fields must be finite integers.")
    if not parts["Hour"].between(0, 23).all():
        raise ValueError("Hours must be in the range 0 through 23.")
    if not (np.isfinite(arrivals) & arrivals.ge(0) & arrivals.mod(1).eq(0)).all():
        raise ValueError("Arrival counts must be finite nonnegative integers.")

    timestamp = pd.to_datetime(parts)
    hourly = pd.DataFrame({"timestamp": timestamp, "arrivals": arrivals})
    hourly["shift"] = timestamp.dt.floor("8h")
    expected = pd.date_range(timestamp.min(), timestamp.max(), freq="h")
    grouped = hourly.groupby("shift").agg(
        rows=("timestamp", "size"),
        unique_hours=("timestamp", "nunique"),
        arrivals=("arrivals", "sum"),
    )
    grouped = grouped.reindex(pd.date_range(grouped.index.min(), grouped.index.max(), freq="8h"))
    complete = grouped["rows"].eq(8) & grouped["unique_hours"].eq(8)
    # Preserve the continuous shift index so a missing shift never changes the lag.
    shifts = grouped["arrivals"].where(complete).rename("actual")
    audit = {
        "hourly_rows": len(raw),
        "columns": list(raw.columns),
        "first_hour": str(timestamp.min()),
        "last_hour": str(timestamp.max()),
        "duplicate_hour_rows": int(timestamp.duplicated().sum()),
        "missing_hours": len(expected.difference(pd.DatetimeIndex(timestamp))),
        "excluded_shifts": int((~complete).sum()),
        "complete_shifts": int(complete.sum()),
        "minimum_hourly_arrivals": int(arrivals.min()),
        "maximum_hourly_arrivals": int(arrivals.max()),
    }
    return audit, shifts


def backtest(shifts, start, end, *, include_baselines=True):
    """Issue one 21-shift forecast every seven days. The end date is exclusive."""
    if include_baselines and end > HOLDOUT_START:
        raise ValueError("Baseline and model comparisons end before the final holdout on October 2, 2017.")
    if end - start < WEEK:
        raise ValueError("The evaluation window must contain at least seven days.")
    if start < shifts.index.min() + WEEK or end > shifts.index.max() + SHIFT:
        raise ValueError("The evaluation dates must allow a week of history and observed targets.")

    forecasts = []
    for origin in pd.date_range(start, end - WEEK, freq="7D"):
        target = pd.date_range(origin, periods=21, freq="8h")
        week = pd.DataFrame({
            "forecast_origin": origin,
            "target_shift": target,
            "lead_day": np.repeat(np.arange(1, 8), 3),
            "actual": shifts.reindex(target).to_numpy(),
        })
        if include_baselines:
            history = shifts.loc[shifts.index < origin].dropna()
            means = history.groupby([history.index.dayofweek, history.index.hour]).mean()
            target_groups = pd.MultiIndex.from_arrays([target.dayofweek, target.hour])
            week["seasonal_naive"] = history.reindex(target - WEEK).to_numpy()
            week["weekday_shift_mean"] = means.reindex(target_groups).to_numpy()
        forecasts.append(week)
    return pd.concat(forecasts, ignore_index=True)


def score(forecasts, models=MODELS):
    paired = forecasts.dropna(subset=["actual", *models])
    if paired.empty:
        raise ValueError("No shifts have an observed outcome and predictions from all models.")
    absolute_errors = paired[models].sub(paired["actual"], axis=0).abs()
    weekly_mae = absolute_errors.groupby(paired["forecast_origin"]).mean()
    rows = []
    for model in models:
        error = paired[model] - paired["actual"]
        rows.append({
            "model": model,
            "mae": error.abs().mean(),
            "rmse": np.sqrt(error.pow(2).mean()),
            "scored_shifts": len(paired),
            "attempted_shifts": len(forecasts),
            "available_predictions": int(forecasts[model].notna().sum()),
            "scored_origins": len(weekly_mae),
            "mean_origin_mae": weekly_mae[model].mean(),
            "sd_origin_mae": weekly_mae[model].std(),
        })
    return pd.DataFrame(rows).sort_values("mae", ignore_index=True)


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
        audit, shifts = audit_and_aggregate(load_hourly(args.input))
        forecasts = backtest(shifts, start, end)
        metrics = score(forecasts)
    except (ValueError, ImportError, OSError) as error:
        parser.error(str(error))

    audit["input_sha256"] = hashlib.sha256(args.input.read_bytes()).hexdigest()
    audit["forecast_origins"] = int(forecasts["forecast_origin"].nunique())
    audit["evaluation_start"] = str(start.date())
    audit["evaluation_end_exclusive"] = str(end.date())
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    forecasts.to_csv(args.output / "forecasts.csv", index=False)
    metrics.to_csv(args.output / "metrics.csv", index=False)
    print(metrics.to_string(index=False))


if __name__ == "__main__":
    main()
