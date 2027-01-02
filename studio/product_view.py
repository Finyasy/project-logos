"""Show the saved Decision 019 product-structure comparison."""

from statistics import median

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

LABEL = {"B": "Sparse basis", "H": "Product · frequency hidden", "O": "Product · frequency supplied"}
COLOR = {"B": "#64788e", "H": "#008574", "O": "#bd7138"}


def show(report, controls):
    selected = controls.selectbox("Observation condition", ["All", "Clean", "Noisy"])
    rows = [r for r in report["runs"] if selected == "All" or r["condition"] == selected.lower()]
    arms = list(report["arms"])
    offgrid = report["kind"] == "offgrid_product"
    labels = dict(LABEL)
    colors = dict(COLOR)
    if offgrid:
        labels.update(B="Sparse basis + refinement", H="Product · integer grid",
                      R="Product · grid + refinement")
        colors["R"] = "#5965aa"
    st.subheader("Off-grid product refinement" if offgrid else "Product structure controls")
    st.caption(f"{len(rows)} searches · all arms fit amplitude from training data · "
               "only the supplied control receives the true frequency")
    comparison, trace = st.tabs(["Comparison", "Task trace"])
    with comparison:
        named = []
        for arm in arms:
            group = [r for r in rows if r["arm"] == arm]
            attempts = [len(r["trials"]) for r in group]
            errors = [r["extrapolation"] for r in group if "extrapolation" in r]
            named.append({"Arm": labels[arm], "Tasks": len(group),
                          "Held-out solves": sum(r["solved"] for r in group),
                          "Development accepts": sum(r["accepted"] for r in group),
                          "Total proposals": sum(attempts), "Median proposals": median(attempts),
                          "Median extrapolation RMSE": median(errors) if errors else None,
                          "Search ms": round(sum(r["elapsed_ms"] for r in group), 2)})
            if offgrid:
                named[-1].update({"Linear solves": sum(r["diagnostics"]["linear_solves"] for r in group),
                                  "Nonlinear calls": sum(r["diagnostics"]["nonlinear_calls"] for r in group),
                                  "Optimizer steps": (sum(r["diagnostics"]["optimizer_steps"] for r in group)
                                                      if all(r["diagnostics"]["optimizer_steps"] is not None
                                                             for r in group) else None)})
        fig = go.Figure(go.Bar(x=[r["Held-out solves"] for r in named],
                               y=[r["Arm"] for r in named], orientation="h",
                               marker_color=[colors[a] for a in arms],
                               text=[f'{r["Held-out solves"]}/{r["Tasks"]}' for r in named],
                               textposition="outside", cliponaxis=False))
        fig.update_layout(height=240, margin=dict(l=15, r=32, t=8, b=8),
                          xaxis=dict(range=[0, named[0]["Tasks"]*1.24], visible=False),
                          yaxis=dict(autorange="reversed"))
        st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False})
        st.dataframe(pd.DataFrame(named), hide_index=True, use_container_width=True)
        if offgrid:
            refined = [r for r in rows if r["arm"] == "R"]
            bracket_misses = sum(r.get("inside_bracket") is False for r in refined)
            attained = [r["refined_frequency_error"] for r in refined
                        if "refined_frequency_error" in r]
            st.caption(f"{bracket_misses}/{len(refined)} selected brackets excluded the true frequency. "
                       f"Median absolute frequency error after refinement: {median(attained):.5g}."
                       if attained else f"{bracket_misses}/{len(refined)} selected brackets excluded the target.")
            st.caption(f'Worker imports {report["worker_import_ms"]:.1f} ms · '
                       f'assessment {report["assessment_ms"]:.1f} ms for the full run')
        else:
            hidden = [r for r in rows if r["arm"] == "H"]
            recovered = sum(r["frequency_correct"] for r in hidden)
            st.caption(f"Hidden grid selected the true frequency on {recovered}/{len(hidden)} tasks. "
                       "The grid tries integers 1 through 5.")
    with trace:
        a, b, c = st.columns(3)
        condition = a.selectbox("Trace condition", sorted({r["condition"] for r in rows}))
        draw = b.selectbox("Draw", sorted({r["seed"] for r in rows if r["condition"] == condition}))
        arm = c.selectbox("Arm", arms, index=2 if offgrid else 1, format_func=labels.get)
        row = next(r for r in rows if r["arm"] == arm and r["condition"] == condition
                   and r["seed"] == draw)
        st.caption(f'{len(row["trials"])} proposals · {row["stop"]} · '
                   f'{row["diagnostics"]["linear_solves"]} linear solves')
        if "bracket_distance" in row:
            lo, hi = row["bracket"]
            st.caption(f'Selected bracket [{lo:g}, {hi:g}] · '
                       f'distance from center to truth {row["bracket_distance"]:.5g} · '
                       f'true frequency {"inside" if row["inside_bracket"] else "outside"}')
        if "refined_frequency" in row and row["refined_frequency"] is not None:
            st.write(f'Refined frequency {row["refined_frequency"]:.8f} · '
                     f'absolute error {row["refined_frequency_error"]:.5g}')
        if "formula" in row:
            st.code(row["formula"], language=None)
        st.write({key: row[key] for key in ("solved", "interpolation", "extrapolation",
                                            "frequency_correct") if key in row})
        st.dataframe(pd.DataFrame([{k: v for k, v in t.items() if k not in ("expression", "terms")}
                                   for t in row["trials"]]), hide_index=True, use_container_width=True)
