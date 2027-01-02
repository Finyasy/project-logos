"""Decision 021's paired evaluation and verified deployment sizes."""

from statistics import median

import pandas as pd
import plotly.express as px
import streamlit as st

LABELS = {"adaptive": "Adaptive E", "pysr": "PySR", "torch": "PyTorch MLP"}


def middle(rows, key):
    values = [r[key] for r in rows if key in r]
    return median(values) if values else None


def show(report, controls):
    st.header("Decision 021 · External baseline pilot")
    condition = controls.selectbox("Observation noise", ["All", "Clean", "Noisy"])
    rows = [r for r in report["rows"] if condition == "All" or r["condition"] == condition.lower()]
    st.caption(f"Paired locked tasks · {report['seconds']} s fit-and-export deadline per arm · one CPU compute thread")
    quality, size, calibration = st.tabs(["Locked quality", "Deployment size", "CPU calibration"])
    quality_rows, size_rows = [], []
    for arm, name in LABELS.items():
        group = [r for r in rows if r["arm"] == arm]
        verified = [r for r in group if r["replay_verified"]]
        solves = sum(r["solved"] for r in group)
        quality_rows.append({"Arm": name, "Locked solves": f"{solves}/{len(group)}",
                             "Train/dev passes": sum(r["accepted"] for r in group),
                             "Valid OOD predictions": sum("extrapolation_rmse" in r for r in verified),
                             "Median ID RMSE": middle(verified, "interpolation_rmse"),
                             "Median OOD RMSE": middle(verified, "extrapolation_rmse"),
                             "Median wall ms": middle(group, "elapsed_ms")})
        size_rows.append({"Arm": name, "Verified artifacts": sum(r["replay_verified"] for r in group),
                          "Artifact bytes": middle(group, "artifact_bytes"),
                          "Artifact + replay code bytes": middle(group, "marginal_bytes"),
                          "Staged deployment bytes": middle(group, "deployment_bytes"),
                          "32-point OOD replay ms": middle(verified, "extrapolation_replay_ms")})
    with quality:
        st.dataframe(pd.DataFrame(quality_rows), hide_index=True)
        st.caption("A locked solve requires train/dev acceptance, verified replay, and both held-out gates. RMSE includes numerical predictions from abstained models with verified replay.")
        points = [{"Arm": LABELS[r["arm"]], "Family": r["family"], "Task": r["task"],
                   "OOD RMSE": max(r["extrapolation_rmse"], 1e-16),
                   "Gate": r["gate"], "Solved": r["solved"]}
                  for r in rows if r["replay_verified"] and "extrapolation_rmse" in r]
        if points:
            fig = px.strip(pd.DataFrame(points), x="Family", y="OOD RMSE", color="Arm",
                           hover_data=["Task", "Gate", "Solved"], log_y=True)
            fig.update_layout(height=350, margin=dict(l=12, r=12, t=12, b=12))
            st.plotly_chart(fig, config={"displaylogo": False})
        with st.expander("Per-task results"):
            st.dataframe(pd.DataFrame([{k: v for k, v in r.items() if k != "model"} for r in rows]),
                         hide_index=True)
    with size:
        st.dataframe(pd.DataFrame(size_rows), hide_index=True)
        st.caption("Medians over available measurements. The staged size includes the model, replay code, and verified Python runtime files. macOS system libraries are excluded.")
        for kind, scope in report["deployment"].items():
            if "staged_failure" in scope:
                st.info(f"{kind} runtime footprint unavailable. {scope['staged_failure']}")
    with calibration:
        st.dataframe(pd.DataFrame([{"Deadline (s)": c["seconds"],
                                    **{LABELS[k]: v for k, v in c["completed"].items()}}
                                   for c in report["calibration"]]), hide_index=True)
        st.caption("Development completions out of six per arm. Model quality was excluded from deadline selection.")
        st.dataframe(pd.DataFrame([{"Arm": LABELS[arm], **{k: v for k, v in run.items() if k != "versions"}}
                                   for arm, starts in report["startups"].items() for run in starts]),
                     hide_index=True)
        st.caption(f"Adaptive E memory acquisition {report['memory_setup_ms']:,.0f} ms.")
        costs = []
        for arm, name in LABELS.items():
            runs = [r for r in report["rows"] if r["arm"] == arm]
            target = sum(r["elapsed_ms"] for r in runs)
            setup = sum(s["startup_ms"]+s["warmup_ms"] for s in report["startups"][arm])
            if arm == "adaptive":
                setup += report["memory_setup_ms"]
            costs.append({"Arm": name, "Locked target seconds": target/1000,
                          "Mean target ms": target/len(runs),
                          "Mean ms with setup": (target+setup)/len(runs)})
        st.dataframe(pd.DataFrame(costs), hide_index=True)
        st.caption("Setup includes startup, warmup and Adaptive E’s source acquisition. Package installation and locked scoring are timed outside this comparison.")
        st.json(report["versions"], expanded=False)
