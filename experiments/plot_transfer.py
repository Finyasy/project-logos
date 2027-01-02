"""Render the transfer summary offline with the optional Plotly dependency."""

import json
from pathlib import Path

import plotly.graph_objects as go
from plotly.subplots import make_subplots


def dashboard(report):
    if report["schema"] not in (1, 2):
        raise ValueError("unsupported transfer report")
    arms = report["summary"]
    names = ["Recall", "Offset", "Composition", "Periodic", "Outside"]
    labels = ["A · Scratch", "B · Replay", "C · Fit", "D · Compose", "E · Select"]
    colors = ["#355370", "#9370B5", "#008575", "#CA572B", "#2563EB"]
    fig = make_subplots(rows=2, cols=1, vertical_spacing=0.22,
                        subplot_titles=("Solved on both assessment splits (%)",
                                        "Median search time including unsuccessful searches (ms)"))
    for arm, label, color in zip(report.get("arms", "ABCD"), labels, colors):
        families = [arms[arm]["families"][name.lower()] for name in names]
        for index, values in enumerate(([100*f["solved"]/f["tasks"] for f in families],
                                        [f["median_ms"] for f in families]), 1):
            fig.add_bar(row=index, col=1, name=label, legendgroup=arm, showlegend=index == 1,
                        x=names, y=values, marker_color=color,
                        text=[f'{f["solved"]}/{f["tasks"]}' for f in families]
                        if index == 1 else [f"{v:.1f}" for v in values],
                        textposition="outside", cliponaxis=False,
                        hovertemplate="%{x} · %{text}<extra>"+label+"</extra>")
    fig.update_layout(template="plotly_white", height=770, font=dict(color="#19344C"),
                      title="Project Logos · Public transfer pilot",
                      margin=dict(t=145, l=55, r=35, b=90),
                      legend=dict(orientation="h", y=1.16, x=0.5, xanchor="center"))
    fig.update_yaxes(range=[0, 125], row=1, col=1)
    fig.update_yaxes(rangemode="tozero", gridcolor="#E1E8ED")
    fig.add_annotation(x=0, y=-0.13, xref="paper", yref="paper", showarrow=False,
                       text=f'{report["budget"]["max_evaluations"]} proposals per task · '
                            f'Acquisition ({report["acquisition_ms"]/1000:.2f} s) and mining '
                            'excluded from search time. Click a legend item to toggle an arm.')
    return fig


if __name__ == "__main__":
    folder = Path("artifacts/transfer_e")
    figure = dashboard(json.loads((folder / "summary.json").read_text()))
    figure.write_html(folder / "dashboard.html", include_plotlyjs=True,
                      config={"displaylogo": False, "responsive": True})
