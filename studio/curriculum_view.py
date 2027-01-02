"""Streamlit view for saved Decision 016 reports."""

from itertools import accumulate

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

LABELS = {"scratch": "Scratch", "replay": "Online replay", "templates": "Online templates"}
COLORS = {"scratch": "#62758b", "replay": "#bd7138", "templates": "#008574"}


def plot(fig, height):
    fig.update_layout(height=height, margin=dict(l=10, r=8, t=45, b=25),
                      legend=dict(orientation="h", y=1.13, x=0),
                      hovermode="x unified")
    st.plotly_chart(fig, use_container_width=True,
                    config={"displaylogo": False, "displayModeBar": False})


def show(report, controls):
    streams = report["streams"]
    selection = controls.selectbox("Task stream", ["All streams", *[str(s["stream"]) for s in streams]],
                                   format_func=lambda key: key if key == "All streams" else f"Stream {key}")
    chosen = [s for s in streams if selection == "All streams" or str(s["stream"]) == selection]
    stream_label = "1 stream" if len(chosen) == 1 else f"{len(chosen)} streams"
    st.caption(f'{stream_label} · {len(report["stages"])*report["stage_size"]} tasks per stream · '
               'all libraries start empty')
    compare, retention, tasks = st.tabs(["Cumulative results", "Retention", "Task log"])
    with compare:
        fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.14,
                            subplot_titles=("Cumulative held-out solves", "Cumulative cost (ms)"))
        positions = list(range(1, len(report["stages"])*report["stage_size"]+1))
        for policy in report["policies"]:
            rows = [row for s in chosen for row in s["rows"] if row["policy"] == policy]
            by_index = {i: [r for r in rows if r["index"] == i] for i in positions}
            solves = list(accumulate(sum(row["solved"] for row in by_index[i]) for i in positions))
            costs = list(accumulate(sum(row["cost_ms"] for row in by_index[i]) for i in positions))
            for panel, series in ((1, solves), (2, costs)):
                fig.add_scatter(x=[0, *positions], y=[0, *series], mode="lines",
                                name=LABELS[policy], legendgroup=policy, showlegend=panel == 1,
                                line=dict(color=COLORS[policy], width=2.5), row=panel, col=1)
        for stage in range(1, len(report["stages"])):
            fig.add_vline(x=stage*report["stage_size"]+0.5, line_dash="dot",
                          line_width=1, line_color="#83939f")
        fig.update_yaxes(rangemode="tozero")
        fig.update_xaxes(title_text="Task position within each stream", row=2, col=1)
        plot(fig, 560)
        st.caption("Stages run in order from left to right. " + " · ".join(report["stages"]))
        st.caption("Each point sums identical task positions across the selected streams. "
                   "Cost includes retrieval, search, promotion, mining and snapshot serialization.")
        summaries = []
        for policy in report["policies"]:
            stats = [s["summary"][policy] for s in chosen]
            summaries.append({"Policy": LABELS[policy], "Solved": sum(s["solved"] for s in stats),
                              "Revisit solves": sum(s["revisit"] for s in stats),
                              "Total ms": round(sum(s["cost_ms"] for s in stats), 2),
                              "Mining ms": round(sum(s["mining_ms"] for s in stats), 2)})
        st.dataframe(pd.DataFrame(summaries), hide_index=True, use_container_width=True)

    with retention:
        stream_id = st.selectbox("Inspect snapshots from stream", [s["stream"] for s in chosen])
        stream = next(s for s in chosen if s["stream"] == stream_id)
        frame = []
        for snapshot in stream["snapshots"]:
            policy = snapshot["policy"]
            i = snapshot["index"]//report["stage_size"]-1
            row = dict(Policy=LABELS[policy], Checkpoint=report["stages"][i],
                       Skills=len(snapshot["skills"]), Templates=len(snapshot["templates"]))
            row.update({"Snapshot bytes": snapshot["snapshot_bytes"],
                        "Archive bytes": snapshot["archive_bytes"]})
            row.update({f"{stage} recall": round(value, 3)
                        for stage, value in zip(report["stages"], snapshot["replay_scores"])})
            frame.append(row)
        st.caption("Snapshot retention scores frozen exact replay. Revisit solves in the comparison allow new fitting.")
        st.dataframe(pd.DataFrame(frame), hide_index=True, use_container_width=True)
        st.dataframe(pd.DataFrame([{"Policy": LABELS[policy], "Replay ACC": round(value["replay_acc"], 3),
                                   "Replay BWT": round(value["replay_bwt"], 3)}
                                  for policy, value in stream["summary"].items()]),
                     hide_index=True, use_container_width=True)
        st.caption("Archive bytes cover distinct expressions promoted to that point. "
                   "Snapshot bytes include active templates. Scratch retains neither payload.")

    with tasks:
        rows = [{"Stream": stream["stream"], "Task": r["index"], "Stage": r["stage"],
                 "Policy": LABELS[r["policy"]], "Solved": r["solved"],
                 "Accepted": r["accepted"], "Proposals": len(r["trials"]),
                 "Cost ms": round(r["cost_ms"], 3),
                 "Memory events": ", ".join(e["kind"] for e in r["events"])}
                for stream in chosen for r in stream["rows"]]
        frame = pd.DataFrame(rows)
        st.dataframe(frame, hide_index=True, use_container_width=True)
        st.download_button("Download task records · CSV", frame.to_csv(index=False),
                           "logos-curriculum.csv", "text/csv")
