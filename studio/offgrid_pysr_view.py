"""Explore paired Decision 023 quality, bracket coverage and compute."""

from statistics import median

import pandas as pd
import plotly.express as px
import streamlit as st

LABELS = {"logos_product": "Logos · fixed skeleton", "pysr": "PySR · general grammar"}


def middle(rows, key):
    values = [r[key] for r in rows if r.get(key) is not None]
    return median(values) if values else None


def show(report, controls):
    shared = report["kind"] == "shared_product_pysr"
    labels = {"logos_product": "Logos · profiled least squares",
              "pysr": "PySR · fixed-template BFGS"} if shared else LABELS
    st.header("Decision 024 · Shared product skeleton" if shared else "Decision 023 · Off-grid product vs PySR")
    condition = controls.selectbox("Observation noise", ["All", "Clean", "Noisy"]).lower()
    rows = [r for r in report["rows"] if condition == "all" or r["condition"] == condition]
    st.caption(f"{len(rows)//2} paired locked tasks · {report['seconds']} s per task per arm · one CPU compute thread")
    quality, diagnostics, compute = st.tabs(["Locked quality", "Frequency diagnostics", "CPU and search work"])
    summary, bins, costs = [], [], []
    for arm, name in labels.items():
        group = [r for r in rows if r["arm"] == arm]
        verified = [r for r in group if r["replay_verified"]]
        summary.append({"Arm": name, "Locked solves": f"{sum(r['solved'] for r in group)}/{len(group)}",
                        "Train/dev passes": sum(r["accepted"] for r in group),
                        "Valid OOD predictions": sum("extrapolation_rmse" in r for r in verified),
                        "Median ID RMSE": middle(verified, "interpolation_rmse"),
                        "Median OOD RMSE": middle(verified, "extrapolation_rmse")})
        for index, (lo, hi) in enumerate(zip(report["edges"], report["edges"][1:])):
            subset = [r for r in group if r["frequency_bin"] == index]
            bins.append({"Arm": name, "Frequency bin": f"{lo:g}–{hi:g}",
                         "Solves": sum(r["solved"] for r in subset), "Tasks": len(subset)})
        costs.append({"Arm": name, "Median wall ms": middle(group, "elapsed_ms"),
                      "Median process CPU ms": middle(group, "cpu_ms"),
                      "Total wall seconds": sum(r["elapsed_ms"] for r in group)/1000,
                      "Hard timeouts": sum(r["stop"] == "hard_timeout" for r in group),
                      "Worker errors": sum(r["stop"] == "worker_error" for r in group)})
    with quality:
        paired = report["pairs"][condition]
        low, high = paired["interval_pp"]
        st.metric("Logos solve-rate difference", f"{paired['difference_pp']:+.1f} pp")
        st.caption(f"95% paired bootstrap interval {low:+.1f} to {high:+.1f} pp · "
                   f"Logos only {paired['logos_only']} · PySR only {paired['pysr_only']} · Ties {paired['ties']}")
        st.dataframe(pd.DataFrame(summary), hide_index=True)
        fig = px.bar(pd.DataFrame(bins), x="Frequency bin", y="Solves", color="Arm",
                     barmode="group", hover_data=["Tasks"])
        fig.update_layout(height=300, margin=dict(t=8, b=8), legend_title_text="")
        st.plotly_chart(fig, config={"displaylogo": False})
        prior = ("Both arms receive the same product skeleton, integer grid and refinement bracket."
                 if shared else "Logos receives the product skeleton. PySR receives a general operator grammar.")
        st.caption(f"{prior} RMSE includes valid predictions from abstained models.")
    with diagnostics:
        logos = [r for r in rows if r["arm"] == "logos_product" and "inside_bracket" in r]
        st.metric("Shared brackets that excluded true frequency" if shared else "Logos brackets that excluded true frequency",
                  f"{sum(not r['inside_bracket'] for r in logos)}/{len(logos)}")
        if shared:
            st.dataframe(pd.DataFrame([
                {"Arm": name, "Median absolute frequency error":
                 middle([r for r in rows if r["arm"] == arm], "refined_frequency_error")}
                for arm, name in labels.items()
            ]), hide_index=True)
        frequency_rows = [r for r in rows if "inside_bracket" in r] if shared else logos
        st.dataframe(pd.DataFrame([{"Arm": labels[r["arm"]], **{key: r.get(key) for key in
                                   ("task", "condition", "bracket", "inside_bracket", "refined_frequency_error", "solved")}}
                                  for r in frequency_rows]), hide_index=True)
        with st.expander("Per-task comparison"):
            st.dataframe(pd.DataFrame([{k: v for k, v in r.items() if k != "model"} for r in rows]),
                         hide_index=True)
    with compute:
        st.dataframe(pd.DataFrame(costs), hide_index=True)
        logos = [r for r in rows if r["arm"] == "logos_product"]
        pysr = [r for r in rows if r["arm"] == "pysr"]
        candidates = sum(r.get("candidates", 0) for r in pysr)
        rejected = sum(r.get("unsupported_exports", 0) for r in pysr)
        st.markdown(f"**Logos** · {sum(r.get('proposals', 0) for r in logos):,} outer proposals, "
                    f"{sum(r.get('linear_solves', 0) for r in logos):,} amplitude solves and "
                    f"{sum(r.get('nonlinear_calls', 0) for r in logos):,} nonlinear calls.")
        if shared:
            native = sum(r.get("native_evaluations", 0) for r in pysr)
            st.markdown(f"**PySR** · {sum(r.get('proposals', 0) for r in pysr):,} outer proposals, "
                        f"{sum(r.get('linear_solves', 0) for r in pysr):,} grid amplitude solves and "
                        f"{native:,.0f} reported native optimizer evaluations.")
        else:
            st.markdown(f"**PySR** · {candidates:,} hall-of-fame entries, {candidates-rejected:,} eligible for AST export.")
        st.caption("The shared deadline covers fitting and export. Native search counters measure different operations.")
        st.dataframe(pd.DataFrame([{"Deadline (s)": c["seconds"],
                                    **{labels[k]: v for k, v in c["completed"].items()}}
                                   for c in report["calibration"]]), hide_index=True)
        st.caption("Development completions out of 20 per arm.")
