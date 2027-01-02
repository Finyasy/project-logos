"""View the retrospective Decision 018 forced-route audit."""

import pandas as pd
import streamlit as st


def show(report):
    rows, counts = report["rows"], report["counts"]
    st.subheader("Original screen-rejected routes")
    st.caption("Retrospective audit · Decision 015 inputs, fitter and gates")
    for column, (label, value) in zip(st.columns(3), (
        ("Routes forced", len(rows)),
        ("Passed training and development", counts["passed"]+counts["assessment_gate_failed"]),
        ("Passed both held-out splits", counts["passed"]),
    )):
        column.metric(label, value)

    table = []
    for row in rows:
        table.append({
            "Family": row["family"], "Condition": row["condition"].replace("_", " "), "Draw": row["draw"],
            "Probe spread": row["spread"], "Screen limit": row["screen_threshold"],
            "Train RMSE": row.get("train_rmse"), "Dev RMSE": row.get("dev_rmse"),
            "Interpolation RMSE": row.get("interpolation_rmse"),
            "Extrapolation RMSE": row.get("extrapolation_rmse"),
            "Gate": row["gate"], "Result": row["status"].replace("_", " "),
        })
    names = ["Probe spread", "Screen limit", "Train RMSE", "Dev RMSE",
             "Interpolation RMSE", "Extrapolation RMSE", "Gate"]
    st.dataframe(pd.DataFrame(table), hide_index=True, use_container_width=True,
                 column_config={name: st.column_config.NumberColumn(format="%.5g") for name in names})
    st.caption("The fits bypassed routing and ran in isolation. The original search outcomes remain the comparison baseline.")
    index = st.selectbox("Inspect forced route", range(len(rows)),
                         format_func=lambda i: f'{table[i]["Family"]} · {table[i]["Condition"]} · draw {table[i]["Draw"]}')
    row = rows[index]
    st.code(row.get("expression", row["route"]), language=None)
    st.caption(f'Soft L1 scale {row["fit_scale"]:.4g} · {row["compute"]["nonlinear_calls"]} objective calls'
               if row["fit_scale"] is not None else "Ordinary fitting fallback")
    with st.expander("Provenance and gate details"):
        st.json({
            "Original suite commitment": report["original_suite_commitment"],
            "Original candidate digest": report["original_candidate_sha256"],
            "Forced candidate digest": report["forced_candidate_sha256"],
            "Route": row,
        })
