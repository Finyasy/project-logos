"""Locked bracket comparisons, coverage, and compute."""

from statistics import median

import pandas as pd
import plotly.express as px
import streamlit as st

LABELS = {"logos_single": "Logos · single", "logos_top_two": "Logos · top two",
          "pysr_single": "PySR · single", "pysr_top_two": "PySR · top two"}


def middle(rows, key):
    values = [r[key] for r in rows if r.get(key) is not None]
    return median(values) if values else None


def show(report, controls):
    adaptive = report["kind"] == "adaptive_product_brackets"
    labels = dict(LABELS)
    if adaptive:
        labels.update(logos_adaptive="Logos · adaptive", pysr_adaptive="PySR · adaptive")
    st.header("Decision 026 · Adaptive product brackets" if adaptive else "Decision 025 · Top-two product brackets")
    condition = controls.selectbox("Observation noise", ["All", "Clean", "Noisy"]).lower()
    rows = [r for r in report["rows"] if condition == "all" or r["condition"] == condition]
    st.caption(f"{len(rows)//len(labels)} paired tasks · {report['seconds']} s per task per arm · one CPU compute thread")
    tabs = st.tabs(["Locked quality", "Bracket coverage", "CPU and search work"] +
                   (["Development tuning"] if adaptive else []))
    quality, brackets, compute = tabs[:3]
    results, coverage, costs = [], [], []
    for arm, label in labels.items():
        group = [r for r in rows if r["arm"] == arm]
        verified = [r for r in group if r["replay_verified"]]
        results.append({"Arm": label, "Solves": sum(r["solved"] for r in group),
                        "Tasks": len(group), "Train/dev passes": sum(r["accepted"] for r in group),
                        "Valid OOD predictions": sum("extrapolation_rmse" in r for r in verified),
                        "Median ID RMSE": middle(verified, "interpolation_rmse"),
                        "Median OOD RMSE": middle(verified, "extrapolation_rmse")})
        for row in group:
            rank = next((t["bracket_rank"] for t in row.get("refinements", ()) if t["contains_truth"]), None)
            category = {1: "First bracket", 2: "Second bracket only"}.get(rank, "Outside attempted brackets")
            coverage.append({"Arm": label, "Coverage": category, "Task": row["task"],
                             "Selected bracket": row.get("selected_bracket_rank"), "Solved": row["solved"],
                             "Expansion reason": row.get("expansion_reason")})
        costs.append({"Arm": label, "Median wall ms": middle(group, "elapsed_ms"),
                      "Median CPU ms": middle(group, "cpu_ms"),
                      "Hard timeouts": sum(r["stop"] == "hard_timeout" for r in group),
                      "Worker errors": sum(r["stop"] == "worker_error" for r in group),
                      "Second attempts": sum(len(r.get("refinements", ())) == 2 for r in group),
                      "Outer proposals": sum(r.get("proposals", 0) for r in group),
                      "Amplitude solves": sum(r.get("linear_solves", 0) for r in group),
                      "Native evaluations": sum(r.get("native_evaluations", r.get("nonlinear_calls", 0))
                                                for r in group)})
    with quality:
        for col, fitter, label in zip(st.columns(2), ("logos", "pysr"), ("Logos", "PySR")):
            comparisons = report["pairs"][fitter]
            paired = comparisons["single"][condition] if adaptive else comparisons[condition]
            lo, hi = paired["interval_pp"]
            policy = "adaptive" if adaptive else "top two"
            col.metric(f"{label} · {policy} vs single", f"{paired['difference_pp']:+.2f} pp")
            col.caption(f"95% interval {lo:+.1f} to {hi:+.1f} pp · "
                        f"{paired['logos_only']} gained · {paired['pysr_only']} lost")
            if adaptive:
                against_two = comparisons["top_two"][condition]
                lo, hi = against_two["interval_pp"]
                col.caption(f"Adaptive vs top two {against_two['difference_pp']:+.2f} pp "
                            f"(95% interval {lo:+.2f} to {hi:+.2f}) · "
                            f"{against_two['logos_only']} gained · {against_two['pysr_only']} lost")
        chart = px.bar(pd.DataFrame(results), x="Arm", y="Solves", color="Arm",
                       text="Solves", hover_data=["Tasks", "Median OOD RMSE"])
        chart.update_layout(height=300, showlegend=False, margin=dict(t=12, b=8))
        st.plotly_chart(chart, config={"displaylogo": False})
        st.dataframe(pd.DataFrame(results), hide_index=True)
        st.caption("Both fitters share the product skeleton and training-ranked grid. RMSE includes valid predictions from abstentions.")
    with brackets:
        table = pd.DataFrame(coverage)
        counts = table.groupby(["Arm", "Coverage"], sort=False).agg(
            Tasks=("Task", "size"), Solves=("Solved", "sum")).reset_index()
        st.dataframe(counts, hide_index=True)
        if adaptive:
            reasons = table.dropna(subset=["Expansion reason"])
            st.dataframe(reasons.groupby(["Arm", "Expansion reason"], sort=False).size()
                         .rename("Tasks").reset_index(), hide_index=True)
        with st.expander("Per-task coverage and selection"):
            st.dataframe(table, hide_index=True)
    with compute:
        st.dataframe(pd.DataFrame(costs), hide_index=True)
        st.caption("Logos counts nonlinear residual calls. PySR reports native optimizer evaluations.")
        st.dataframe(pd.DataFrame([{"Deadline (s)": c["seconds"],
                                    **{labels[k]: v for k, v in c["completed"].items()}}
                                   for c in report["calibration"]]), hide_index=True)
        st.caption("Development completions out of 20 tasks per arm.")
    if adaptive:
        with tabs[-1]:
            tuning = report["tuning"]
            trials = []
            for arm, sweep in tuning["scores"].items():
                rule = tuning["rules"][arm]
                for row in sweep:
                    trials.append({"Arm": labels[arm], "Gap threshold": row["adaptive_gap"],
                                   "Expand on gate failure": row["expand_on_rejection"],
                                   "Development solves": row["solves"],
                                   "Second attempts": row["second_attempts"],
                                   "Completed": row["completed"],
                                   "Selected": all(row[key] == value for key, value in rule.items())})
            st.caption(f"{tuning['tasks']} separate development tasks. The selected rule maximized solves, then minimized second attempts.")
            st.dataframe(pd.DataFrame(trials), hide_index=True)
