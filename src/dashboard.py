"""Build the historical dashboard for Streamlit or as a local HTML file."""

import argparse
import json
from pathlib import Path

import pandas as pd

from final_evaluation import HOLDOUT_START, VALIDATION_START
from staffing import DEFAULT_CAPACITIES, DEFAULT_COST_RATIOS, simulate, summarize_scenarios
from uncertainty import BOOSTING, MODELS


ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = Path(__file__).with_name("dashboard.html")
DEFAULT_INPUT = ROOT / "data" / "processed" / "interval-validation" / "intervals.csv"


def make_hosted_dashboard():
    template = TEMPLATE.read_text(encoding="utf-8")
    csp = "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'none'; form-action 'none'; base-uri 'none'"
    policy = f'<meta http-equiv="Content-Security-Policy" content="{csp}">'
    return template.replace("<head>", f"<head>\n  {policy}", 1).replace("__DASHBOARD_DATA__", "null", 1)


def make_dashboard(interval_file):
    intervals = pd.read_csv(interval_file)
    for field in ("forecast_origin", "target_shift"):
        dates = pd.to_datetime(intervals[field], errors="coerce")
        if not dates.between(VALIDATION_START, HOLDOUT_START, inclusive="left").all():
            raise ValueError("Replay inputs must be from the 2017 validation period before October 2.")
    outcomes, full_summary = simulate(intervals, DEFAULT_CAPACITIES, DEFAULT_COST_RATIOS)
    plot_columns = ["target_shift", "actual", "lower", "upper"]
    summary_columns = [
        "patients_per_physician", "shortage_to_excess_cost_ratio", "model", "policy", "scored_shifts",
        "physician_shifts", "shortage_shifts", "arrivals_above_capacity",
        "excess_whole_physician_shifts", "relative_cost",
    ]

    weeks = []
    for origin, shifts in outcomes.groupby("forecast_origin", sort=True):
        interval_week = intervals.loc[intervals["forecast_origin"].eq(origin)]
        curves = {}
        for model in MODELS:
            selected = interval_week.loc[interval_week["interval"].eq(f"{model}_residual")].sort_values("target_shift")
            curves[model] = selected[[*plot_columns, model]].rename(columns={model: "forecast"}).to_dict("records")
        weeks.append({
            "origin": origin,
            "curves": curves,
            "staffing": summarize_scenarios(shifts, DEFAULT_COST_RATIOS)[summary_columns].to_dict("records"),
        })

    data = {
        "weeks": weeks,
        "overall": full_summary[summary_columns].to_dict("records"),
        "capacities": DEFAULT_CAPACITIES,
        "ratios": DEFAULT_COST_RATIOS,
    }
    diagnostic_file = interval_file.with_name("high_demand_metrics.csv")
    if diagnostic_file.is_file():
        diagnostics = pd.read_csv(diagnostic_file).set_index("model")
        threshold = int(diagnostics.loc[BOOSTING, "high_demand_threshold"])
        peak = intervals.loc[intervals["interval"].eq(f"{BOOSTING}_residual") & intervals["actual"].ge(threshold)]
        if not peak.empty:
            data["peak"] = {"threshold": threshold, "count": len(peak), "misses": int(peak["actual"].gt(peak["upper"]).sum())}
    # Data is embedded as JSON, so escape the character that can close a script element.
    payload = json.dumps(data, ensure_ascii=True, allow_nan=False).replace("<", "\\u003c")
    return TEMPLATE.read_text(encoding="utf-8").replace("__DASHBOARD_DATA__", payload, 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("intervals", type=Path, nargs="?", default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, help="Write a standalone dashboard HTML file")
    parser.add_argument("--hosted-shell", action="store_true", help="Export an HTML app that reads local results in the browser")
    args = parser.parse_args()

    if args.hosted_shell and not args.output:
        parser.error("--hosted-shell requires --output")
    if args.output:
        try:
            html = make_hosted_dashboard() if args.hosted_shell else make_dashboard(args.intervals)
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(html, encoding="utf-8")
        except (KeyError, TypeError, ValueError, OSError) as error:
            parser.error(str(error))
        return

    import streamlit as st

    st.set_page_config(page_title="ER Demand Forecaster", layout="wide")
    try:
        st.iframe(make_dashboard(args.intervals))
    except (KeyError, TypeError, ValueError, OSError) as error:
        st.error(f"Could not load the historical forecast results. Run uncertainty.py and check the intervals.csv path. {error}")


if __name__ == "__main__":
    main()
