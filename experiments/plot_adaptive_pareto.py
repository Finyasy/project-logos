"""Render an offline solves-versus-time chart from the saved Decision 015 trace."""

from pathlib import Path
import json

import plotly.graph_objects as go

LABELS = {"F": "Current E", "R": "Fixed cap-two E", "E": "Adaptive E", "D": "D · Compose"}
COLORS = {"F": "#61778f", "R": "#5965aa", "E": "#008574", "D": "#bd7138"}


def build_figure(report):
    if not report.get("adaptive_stress"):
        raise ValueError("expected an adaptive memory comparison")
    setup = (report["acquisition_ms"]+report["mining_ms"])/1000
    points = []
    for arm in report["arms"]:
        runs = [row for row in report["runs"] if row["arm"] == arm]
        proposals = [trial for row in runs for trial in row["trials"]]
        solves = sum(row["solved"] for row in runs)
        seconds = sum(row["elapsed_ms"] for row in runs)/1000
        memory = sum(p["kind"] != "basis" for p in proposals)
        calls = sum(row["diagnostics"]["nonlinear_calls"] for row in runs)
        points.append((seconds, solves, arm, len(proposals), memory, calls, len(runs)))
    points.sort()
    fig = go.Figure()
    buttons = []
    for mode, overhead in (("Target search", 0), ("Including setup", setup)):
        values = [time+overhead for time, *_ in points]
        custom = [[proposals, memory, calls, count, solves/time if time else 0]
                  for time, (_, solves, _, proposals, memory, calls, count) in zip(values, points)]
        fig.add_scatter(
            x=values, y=[point[1] for point in points], mode="markers+text",
            text=[LABELS[point[2]] for point in points], textposition="top right",
            marker=dict(size=13, color=[COLORS[point[2]] for point in points]),
            customdata=custom, name=mode, visible=not buttons,
            hovertemplate=("<b>%{text}</b><br>%{y} / %{customdata[3]} held-out solves"
                           "<br>%{x:.3f} s · %{customdata[4]:.1f} solves/s"
                           "<br>%{customdata[0]:,} full proposals"
                           "<br>%{customdata[1]:,} memory attempts"
                           "<br>%{customdata[2]:,} nonlinear calls<extra></extra>"),
        )
        buttons.append(dict(label=mode, method="update",
                            args=[{"visible": [len(buttons) == 0, len(buttons) == 1]},
                                  {"xaxis.title.text": f"{mode} time (s)", "xaxis.autorange": True}]))
    fig.update_layout(
        title=dict(text="Adaptive memory · Observed solves versus elapsed time", y=0.98),
        template="plotly_white", showlegend=False, hovermode="closest", height=480,
        margin=dict(t=122, r=103, b=72, l=70),
        xaxis=dict(title="Target search time (s)", rangemode="tozero"),
        yaxis_title="Held-out solves",
        updatemenus=[dict(type="buttons", direction="right", x=0, y=1.10,
                          xanchor="left", buttons=buttons)],
        annotations=[dict(x=0, y=-0.19, xref="paper", yref="paper", showarrow=False,
                          xanchor="left", text=f"Single locked timing run · shared setup {setup:.2f} s")],
    )
    return fig


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1] / "artifacts"
    report = json.loads((root/"adaptive_stress"/"trace.json").read_text())
    out = root/"adaptive_stress"/"pareto_frontier.html"
    build_figure(report).write_html(out, include_plotlyjs=True,
                                    config={"displaylogo": False, "responsive": True})
    print(f"Wrote {out}")
