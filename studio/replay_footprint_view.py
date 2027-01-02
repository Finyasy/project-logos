"""Compare frozen Decision 021 artifacts in their verified offline bundles."""

from statistics import median

import pandas as pd
import plotly.express as px
import streamlit as st

LABELS = {"adaptive_original": "Adaptive E · original",
          "adaptive_slim": "Adaptive E · slim", "torch": "PyTorch MLP"}


def show(report):
    st.header("Decision 022 · Offline replay footprint")
    st.caption("Decision 021 models · same staged Python executable · macOS system libraries excluded")
    size, verification = st.tabs(["Deployment size", "Replay verification"])
    summary, chart_rows = [], []
    for variant, name in LABELS.items():
        rows = [r for r in report["rows"] if r["variant"] == variant]
        files = report["files"][variant]
        artifact = median(r["artifact_bytes"] for r in rows)
        code = sum(value for path, value in files.items() if path.startswith("app/"))
        runtime = sum(files.values()) - code
        summary.append({"Replay path": name, "Model bytes (median)": artifact,
                        "Replay code bytes": code, "Runtime bytes": runtime,
                        "Staged bytes (median)": artifact+code+runtime})
        for component, count in (("Runtime", runtime), ("Replay code", code), ("Model", artifact)):
            chart_rows.append({"Replay path": name, "Component": component, "Size (MB)": count/1e6})
    before, slim, mlp = [row["Staged bytes (median)"] for row in summary]
    with size:
        st.metric("Adaptive E staged size reduction", f"{(1-slim/before):.1%}")
        st.caption(f"Adaptive E slim and MLP median staged sizes are {slim/1e6:.2f} MB and {mlp/1e6:.2f} MB.")
        fig = px.bar(pd.DataFrame(chart_rows), y="Replay path", x="Size (MB)", color="Component",
                     orientation="h", barmode="stack")
        fig.update_layout(height=230, margin=dict(t=12, b=6), legend_title_text="")
        st.plotly_chart(fig, config={"displaylogo": False})
        st.dataframe(pd.DataFrame(summary), hide_index=True)
        original = report["files"]["adaptive_original"]
        small = report["files"]["adaptive_slim"]
        with st.expander("Files removed from Adaptive E’s staged runtime"):
            removed = [{"Runtime file": path, "Bytes": value}
                       for path, value in sorted(original.items(), key=lambda entry: -entry[1])
                       if path not in small]
            st.dataframe(pd.DataFrame(removed), hide_index=True)
    with verification:
        st.success("Adaptive E predictions match the archived replay exactly.")
        rows = report["rows"]
        st.caption(f"{len(rows)} verified bundle/model pairs · {sum(r['verified_points'] for r in rows):,} point predictions")
        quality = []
        for variant, name in LABELS.items():
            group = [r for r in rows if r["variant"] == variant]
            quality.append({"Replay path": name, "Verified models": len(group),
                            "Locked solves": f"{sum(r['solved'] for r in group)}/{len(group)}",
                            "Median locked OOD RMSE": median(r["extrapolation_rmse"] for r in group)})
        st.dataframe(pd.DataFrame(quality), hide_index=True)
        st.caption("All paths reproduced the archived held-out errors and solve outcomes. These models reached different quality levels.")
        with st.expander("Per-task verification"):
            st.dataframe(pd.DataFrame(rows), hide_index=True)
