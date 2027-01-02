"""Read-only exploration of local public transfer reports."""

import json
from statistics import median
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from logos.dsl import parse

ROOT = Path(__file__).resolve().parents[1] / "artifacts"
LABEL = dict(A="Scratch", B="Replay", C="Fit", D="Compose", O="Original E", F="Frozen E", R="All-fit robust E", E="Selective")
COLOR = dict(A="#62758b", B="#9272bf", C="#227eb4", D="#d87637", O="#b44473", F="#5965aa", R="#a23573", E="#008574")
FAMILY = dict(recall="Recall", offset="New offset", composition="Composition",
              periodic="Periodic", outside="Outside grammar", scaling="Scaling", product="Product", cubic_factor="Cubic factor",
              phase_shift="Phase shift", rational_quartic="Rational quartic")
st.set_page_config(page_title="Logos Research Studio", page_icon="◈", layout="wide")
st.html("""<style>
.stMainBlockContainer{padding-top:3.8rem;padding-bottom:2rem;max-width:1120px}
.brand{font:700 11px monospace;letter-spacing:.17em;color:#008574}
h1{letter-spacing:-.045em;font-size:clamp(24px,4vw,36px)!important;padding-top:0!important}
[data-testid="stMetricValue"]{font-variant-numeric:tabular-nums;font-size:1.55rem}
[data-testid="stMetricLabel"] p{font-size:13px}
.stTabs [data-baseweb="tab-list"]{gap:1.15rem}
</style>""")
st.html('<div class="brand">◈ &nbsp; PROJECT LOGOS &nbsp; / &nbsp; RESEARCH</div>')
st.title("Logos Research Studio")


@st.cache_resource
def load(path, stamp):
    report = json.loads(path.read_text())
    if report.get("public") is not True or report.get("schema") not in (1, 2, 3):
        raise ValueError("Only supported public reports can be viewed.")
    return report


def chart(fig, height=300):
    fig.update_layout(height=height, margin=dict(l=5, r=24, t=12, b=8),
                      font=dict(size=12), showlegend=False, hoverlabel=dict(namelength=-1))
    st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False,
                    "displayModeBar": False, "scrollZoom": False})


def stats(items):
    for col, (label, value) in zip(st.columns(len(items)), items):
        col.metric(label, value)


files = {"Adaptive product brackets · Decision 026": ROOT/"adaptive_product_brackets"/"trace.json",
         "Top-two product brackets · Decision 025": ROOT/"product_bracket_ablation"/"trace.json",
         "Shared product skeleton · Decision 024": ROOT/"shared_product_pysr"/"trace.json",
         "Off-grid product vs PySR · Decision 023": ROOT/"offgrid_pysr"/"trace.json",
         "Replay footprint · Decision 022": ROOT/"replay_footprint"/"trace.json",
         "External baselines · Locked OOD and size": ROOT/"external_baselines"/"trace.json",
         "Off-grid product · Locked comparison": ROOT/"offgrid_product"/"trace.json",
         "Product structure · Locked comparison": ROOT/"product_structure"/"trace.json",
         "Original routes · Forced-fit audit": ROOT/"original_route_audit"/"trace.json",
         "Soft L1 screen · Locked comparison": ROOT/"soft_screen_stress"/"trace.json",
         "Online memory · Paired curriculum": ROOT/"curriculum"/"trace.json",
         "Adaptive memory cap · Locked comparison": ROOT/"adaptive_stress"/"trace.json",
         "Ambiguous memory · Locked stress test": ROOT/"ambiguous_stress"/"trace.json",
         "Ranked memory · Locked comparison": ROOT/"ranked_stress"/"trace.json",
         "Template-only robustness · Locked comparison": ROOT/"template_stress"/"trace.json",
         "Robust fitting · Locked stress comparison": ROOT/"robust_stress"/"trace.json",
         "Frozen policies · Noise stress test": ROOT/"noise_stress"/"trace.json",
         "Estimated-noise E · Locked comparison": ROOT/"estimated_noise_transfer"/"trace.json",
         "Frozen policies · Noise sweep": ROOT/"noise_sweep"/"trace.json",
         "A–E and original E · Noise-aware benchmark": ROOT/"noise_aware_transfer"/"trace.json",
         "A–E · Locked noise benchmark": ROOT/"locked_transfer"/"trace.json",
         "A–E · Selective retrieval": ROOT/"transfer_e"/"trace.json",
         "A–D · Original pilot": ROOT/"transfer"/"trace.json"}
files = {k: v for k, v in files.items() if v.exists()}
if not files:
    st.info("Run PYTHONPATH=src python experiments/run_transfer.py to generate a public trace.")
    st.stop()
left, right = st.columns(2)
path = files[left.selectbox("Experiment", list(files))]
report = load(path, path.stat().st_mtime_ns)
if report.get("failure"):
    st.error(report["failure"])
    st.stop()
if report.get("kind") in ("product_bracket_ablation", "adaptive_product_brackets"):
    from studio.bracket_ablation_view import show
    show(report, right)
    st.stop()
if report.get("kind") in ("offgrid_pysr", "shared_product_pysr"):
    from studio.offgrid_pysr_view import show
    show(report, right)
    st.stop()
if report.get("kind") == "replay_footprint":
    from studio.replay_footprint_view import show
    show(report)
    st.stop()
if report.get("kind") == "external_baselines":
    from studio.external_baseline_view import show
    show(report, right)
    st.stop()
if report.get("kind") in ("product_structure", "offgrid_product"):
    from studio.product_view import show
    show(report, right)
    st.stop()
if report.get("kind") == "original_route_audit":
    from studio.route_audit import show
    show(report)
    st.stop()
if report.get("kind") == "curriculum":
    from studio.curriculum_view import show
    show(report, right)
    st.stop()
arms = list(report["summary"])
available = {r["family"] for r in report["runs"]}
families = {key: label for key, label in FAMILY.items() if key in available}
is_ambiguous = report.get("ambiguous_stress", False)
if is_ambiguous:
    families["composition"] = "Ambiguous composition"
labels_by_arm = dict(LABEL)
is_robust = report.get("robust_stress", False)
is_template_stress = report.get("template_stress", False)
is_ranked_stress = report.get("ranked_stress", False)
is_adaptive = report.get("adaptive_stress", False)
is_soft_screen = report.get("soft_screen_stress", False)
if is_soft_screen:
    labels_by_arm.update(R="Current RMSE screen", E="Soft L1 screen")
elif is_adaptive:
    labels_by_arm.update(F="Current E", R="Fixed cap-two E", E="Adaptive cap E")
elif is_ranked_stress:
    labels_by_arm.update(F="Current E", E="Ranked memory E")
elif is_template_stress:
    labels_by_arm.update(F="Current E", E="Template-only robust E")
elif is_robust:
    labels_by_arm.update(F="Current E", E="Robust E")
elif "F" in arms:
    labels_by_arm["E"] = "Estimated noise"
elif "O" in arms:
    labels_by_arm["E"] = "Noise-aware"
arm_labels = {a: labels_by_arm[a] if a in ("O", "F", "R") else f"{a} · {labels_by_arm[a]}" for a in arms}
family = right.selectbox("Task family", ["all", *families],
                         format_func=lambda key: families.get(key, "All families"))
conditions = list(report.get("gates", {}))
is_sweep = "frozen_threshold" in report
is_stress = report.get("stress", False)


def observation_label(key):
    if key == "all":
        if is_stress:
            return "All regimes"
        return "All levels" if is_sweep else "Both conditions"
    if is_stress and key != "clean":
        regime, sigma = key.rsplit("_", 1)
        names = {"outliers": "Outliers", "heavy_tails": "Heavy tails", "x_dependent": "x-dependent"}
        return f"{names[regime]} · σ {sigma}"
    if is_sweep and key != "clean":
        return f"σ {key}"
    return key.title()


condition = st.radio("Observations", ["all", *conditions], horizontal=True,
                     format_func=observation_label) if conditions else "all"
rows = [r for r in report["runs"]
        if (family == "all" or r["family"] == family)
        and (condition == "all" or r.get("condition") == condition)]
groups = {a: [r for r in rows if r["arm"] == a] for a in arms}
st.caption(f'{len(rows)} searches  ·  {len(report["seeds"])} {"draws per family" if conditions else "seeds"}  ·  '
           f'{report["budget"]["max_evaluations"]} proposals  ·  '
           f'{report["budget"]["max_wall_seconds"]} s limit per search')
overview, inspect, memory, export = st.tabs(["Compare", "Trace", "Memory", "Data"])

with overview:
    metric = st.radio("Measure", ["Solved", "Time", "Proposals", "Fit calls", "Dev accepted"],
                      horizontal=True, label_visibility="collapsed")
    setup = st.toggle("Include library setup", disabled=metric != "Time",
                      help="Spread acquisition and mining over the full target stream.")
    def value(arm, subset):
        if metric in ("Solved", "Dev accepted"):
            flag = "solved" if metric == "Solved" else "accepted"
            return 100*sum(r[flag] for r in subset)/len(subset)
        if metric == "Time":
            info = report["summary"][arm]
            extra = info["amortized_ms"]-info["search_ms"]/info["tasks"] if setup else 0
            return sum(r["elapsed_ms"] for r in subset)/len(subset)+extra
        if metric == "Proposals":
            return sum(len(r["trials"]) for r in subset)/len(subset)
        return sum(r["diagnostics"]["nonlinear_calls"] for r in subset)/len(subset)

    titles = {"Solved":"Share solved on both assessment splits", "Time":"Mean time per task · ms",
              "Proposals":"Mean full proposals per task", "Fit calls":"Mean nonlinear residual calls per task",
              "Dev accepted":"Share that passed the training and development gates"}
    st.markdown("**"+titles[metric]+"**")
    values = [value(a, groups[a]) for a in arms]
    labels = [arm_labels[a] for a in arms]
    fig = go.Figure(go.Bar(y=labels, x=values, orientation="h", marker_color=[COLOR[a] for a in arms],
                           text=[f"{v:.0f}%" if metric in ("Solved", "Dev accepted") else f"{v:.2f}" for v in values],
                           textposition="outside", hovertemplate="%{y} · %{text}<extra></extra>"))
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(range=[0,max(max(values)*1.28,1)], visible=False)
    chart(fig,245)
    st.caption("Failures count in every average. Time includes routing. Proposals exclude partial probes.")
    if family == "all":
        st.markdown("**By task family**")
        z = [[value(a,[r for r in groups[a] if r["family"]==f]) for a in arms] for f in families]
        heat = go.Figure(go.Heatmap(z=z, x=[{"O": "E (original)", "F": "Current E" if is_robust else "E (frozen)"}.get(a, a) for a in arms], y=list(families.values()), showscale=False,
                         texttemplate="%{z:.0f}%" if metric in ("Solved", "Dev accepted") else "%{z:.2f}",
                         colorscale=[[0,"#edf3f6"],[1,"#08776c"]], zmin=0, xgap=3, ygap=3,
                         hovertemplate="%{y} · %{x} · %{z:.2f}<extra></extra>"))
        heat.update_yaxes(autorange="reversed")
        heat.update_xaxes(side="top")
        chart(heat,240)
    if is_sweep:
        if condition == "all":
            st.markdown("**Coverage by noise regime**" if is_stress else "**Coverage by noise level**")
            sweep = go.Figure()
            for arm in arms:
                counts = []
                for level in conditions:
                    subset = [r for r in groups[arm] if r["condition"] == level]
                    counts.append(100*sum(r["solved"] for r in subset)/len(subset))
                labels = [observation_label(level) for level in conditions]
                if is_stress:
                    sweep.add_bar(x=labels, y=counts, name=arm_labels[arm], marker_color=COLOR[arm])
                else:
                    sweep.add_scatter(x=labels, y=counts, name=arm_labels[arm],
                                      mode="lines+markers",
                                      line=dict(color=COLOR[arm], width=3 if arm == "E" else 1.5))
            sweep.update_yaxes(range=[0, 105], ticksuffix="%")
            if is_stress:
                sweep.update_layout(barmode="group")
                sweep.update_xaxes(tickangle=-30)
            chart(sweep, 290 if is_stress else 220)
        gates_text = " · ".join(f'{observation_label(k)}: {v:g}' for k, v in report["gates"].items())
        st.caption("RMSE gate per split · "+gates_text)
    if is_soft_screen:
        st.caption("Eligibility changes. Both policies rank routes by ordinary centered RMSE and use the same fitter.")
    elif is_adaptive:
        st.caption("Fixed cap-two E and adaptive E share fitting and search rules. Only queue length changes.")
    elif is_ambiguous:
        st.caption("The composition family uses eight narrow probes to screen a shared library of nearby affine skills.")
    elif is_ranked_stress:
        st.caption("Ranked E tries screened memory routes before least-squares basis search.")
    elif is_template_stress:
        st.caption("Template-only robust E uses least squares for basis weights. All three E policies share the router.")
    elif is_robust:
        st.caption("Current E and robust E share the same router. The fitter changes while the RMSE gates stay fixed.")
    elif "F" in arms:
        st.caption("Frozen E uses 0.070. Estimated-noise E adjusts its screen using training observations.")
    elif "O" in arms:
        st.caption("Original E uses a strict screen. Noise-aware E also checks centered residual spread.")
    else:
        st.caption("A starts fresh. B replays skills. C fits templates. D adds composition. E screens memory on training points.")
    if conditions:
        st.caption("Local locked synthetic benchmark. Conditions share each latent target.")
    else:
        st.caption("Exploratory synthetic tasks. Seeds resample some of the same functions.")

with inspect:
    c1,c2 = st.columns(2)
    arm = c1.selectbox("Policy", arms, index=len(arms)-1, format_func=arm_labels.get)
    seed = c2.selectbox("Draw" if conditions else "Seed", report["seeds"])
    chosen = (st.selectbox("Inspect family", list(families), index=min(2, len(families)-1),
                           format_func=families.get) if family == "all" else family)
    chosen_condition = condition
    if conditions and condition == "all":
        chosen_condition = st.selectbox("Inspect condition", conditions,
                                        index=len(conditions)-1, format_func=observation_label)
    row = next(r for r in groups[arm] if r["seed"] == seed and r["family"] == chosen
               and (not conditions or r["condition"] == chosen_condition))
    diag = row["diagnostics"]
    trials = row["trials"]
    stats([("Result", "Solved" if row["solved"] else "Failed"), ("Proposals", len(trials)),
           ("Search", f'{row["elapsed_ms"]:.2f} ms')])
    st.caption(f'Stop reason · {row["stop"]}   /   Nonlinear calls · {diag["nonlinear_calls"]}')
    if "routing" in diag:
        route = diag["routing"]
        st.markdown(f'**{labels_by_arm[arm] if arm in ("O", "F") else "E"} selected {route["selected"]}** · {route["predictions"]} predictions in {route["elapsed_ms"]:.3f} ms')
        if "noise_estimate" in route:
            estimate = route["noise_estimate"]
            estimate_label = f"{estimate:.3f}" if estimate is not None else "unavailable"
            st.caption(f'Estimated σ {estimate_label} · {route["contrast_count"]} contrasts · '
                       f'threshold {route["noise_threshold"]:.3f} · estimator {route["estimator_ms"]:.3f} ms')
        if "soft_screen_scale" in route:
            st.caption(f'Soft L1 scale {route["soft_screen_scale"]:.4g} · '
                       f'eligibility threshold {route["soft_screen_threshold"]:.4g} · '
                       f'{route["eligible_routes"]} eligible routes')
        if "memory_gap_ratio" in route:
            st.caption(f'Gap ratio {route["memory_gap_ratio"]:.2f} · '
                       f'allowed score gap {route["allowed_gap"]:.4g} · '
                       f'hard cap {route["memory_attempts"]}')
        if "queue" in route:
            memory_tried = sum(trial["kind"] != "basis" for trial in trials)
            st.caption(f'{route["eligible_routes"]} eligible routes · '
                       f'{len(route["queue"])} queued · {memory_tried} attempted')
            if route["queue"]:
                with st.expander("Ranked memory queue"):
                    st.dataframe(pd.DataFrame(route["queue"]), hide_index=True,
                                 use_container_width=True)
        with st.expander("Inspect routing probes"):
            st.caption("The strict screen uses maximum absolute error for replay and residual range for fitted routes.")
            if "noise_threshold" in route:
                st.caption(f'Noise threshold · {route["noise_threshold"]:.3f}. '
                           'Centered RMSE measures residual spread after removing the mean.')
            st.dataframe(pd.DataFrame(route["probes"]), hide_index=True, use_container_width=True)
    if "robust_fitting" in diag:
        fit_config = diag["robust_fitting"]
        scale = fit_config["scale"]
        if scale is None:
            st.caption("Fitting used least squares because the estimated noise was below the activation floor or unavailable.")
        else:
            scope = fit_config.get("scope", "all")
            scope_label = "templates only" if scope == "templates" else "templates and basis"
            st.caption(f'Soft L1 scale {scale:.4g} · {scope_label} · {diag["robust_calls"]} robust objective calls')
    if trials:
        t = st.selectbox("Proposal", range(1,len(trials)+1),index=len(trials)-1)
        trial = trials[t-1]
        if "expression" in trial:
            st.code(parse(trial["expression"]).render(), language=None)
        else:
            st.warning(trial.get("failure", "Invalid expression"))
        curve = go.Figure()
        for key, color in [("train_rmse", "#008574"), ("dev_rmse", "#d87637")]:
            curve.add_scatter(x=[v["attempt"] for v in trials], y=[v.get(key) for v in trials],
                              name=key, mode="lines+markers", line_color=color)
        curve.update_layout(hovermode="x unified", xaxis_title="Proposal", yaxis_title="RMSE")
        curve.add_vline(x=t,line_dash="dot")
        chart(curve,240)
        st.caption("Teal · training error    /    Orange · development error")
        with st.expander("Proposal and cumulative compute"):
            st.json(dict(trial=trial, compute=diag["compute"][t-1]))
    if row["accepted"]:
        st.write({k: row[k] for k in ("interpolation","extrapolation","assessment_failure") if k in row})

with memory:
    if is_stress:
        st.markdown(f'**Frozen estimator multiplier {report["frozen_multiplier"]:.2f}**')
    if is_sweep:
        st.markdown(f'**Frozen noise threshold {report["frozen_threshold"]:.3f}**')
        st.caption("The threshold comes from the earlier development suite.")
    if "tuning" in report:
        tuning = report["tuning"]
        if "screen_multiplier" in tuning:
            st.markdown(f'**Selected Soft L1 threshold multiplier {tuning["screen_multiplier"]:.2f}**')
            control = tuning["forced_control"]
            st.caption(f'Development-only forced-route control · {control["forced_routes"]} tested · '
                       f'{control["passed_development"]} passed development · '
                       f'{control["useful_routes"]} solved on {control["useful_tasks"]} tasks')
            if tuning["volume_fallback"]:
                st.caption("No tuning setting matched baseline volume within 10%. "
                           "The selection used the nearest volume.")
        elif "gap_ratio" in tuning:
            st.markdown(f'**Selected adaptive gap ratio {tuning["gap_ratio"]:.2f}**')
            st.caption("A successor must be within this fraction of the screening threshold from the best route.")
        elif "memory_limit" in tuning:
            st.markdown(f'**Selected memory proposal cap {tuning["memory_limit"]}**')
            st.caption("Ranking may yield fewer eligible routes than the cap.")
        elif "robust_factor" in tuning:
            st.markdown(f'**Selected robust scale factor {tuning["robust_factor"]:.2f}**')
            if is_template_stress:
                st.caption(f'All-fit robust E retains its prior factor of {report["all_fit_factor"]:.2f}.')
        elif "multiplier" in tuning:
            st.markdown(f'**Selected noise multiplier {tuning["multiplier"]:.2f}**')
        else:
            st.markdown(f'**Selected noise threshold {tuning["selected"]:.3f}**')
        st.caption("Thresholds were compared on a separate development suite before the locked run.")
        st.dataframe(pd.DataFrame(tuning["scores"]), hide_index=True, use_container_width=True)
    st.subheader("Frozen library")
    stats([("Source skills",len(report["sources"])),("Acquisition",f'{report["acquisition_ms"]/1000:.2f} s'),
           ("Mining",f'{report["mining_ms"]:.2f} ms')])
    st.latex(r"x^2+1,\quad x^2+4,\quad x^2+9\quad\longrightarrow\quad x^2+c")
    st.latex(r"g(x)=2x+1\quad\longrightarrow\quad g(x)^2+c")
    if "E" in arms:
        routes = [r["diagnostics"]["routing"] for r in groups["E"]]
        st.markdown("**E decisions in this selection**")
        if is_ranked_stress:
            multiple = sum(r["eligible_routes"] > 1 for r in routes)
            multiple_tried = sum(sum(t["kind"] != "basis" for t in row["trials"]) > 1
                                 for row in groups["E"])
            later_solved = sum(row["solved"] and row["trials"][-1]["kind"] != "basis"
                               and row["trials"][-1]["attempt"] > 1 for row in groups["E"])
            st.caption(f'{multiple} tasks offered multiple eligible routes · '
                       f'{multiple_tried} tried at least two memory proposals · '
                       f'{later_solved} solved on a later memory proposal')
        if is_adaptive:
            short = sum(len(r["queue"]) < min(2, r["eligible_routes"]) for r in routes)
            long = sum(len(r["queue"]) > min(2, r["eligible_routes"]) for r in routes)
            st.caption(f'{short} adaptive queues shorter than fixed cap two · {long} longer')
        counts = pd.Series([r["selected"] for r in routes]).value_counts()
        chart(go.Figure(go.Bar(x=counts.index, y=counts.values, marker_color=COLOR["E"],
                               text=counts.values, textposition="auto")),210)
        st.caption(f'{sum(len(r["probes"]) for r in routes)} probes · '
                   f'{sum(r["predictions"] for r in routes)} point predictions · '
                   f'{sum(r["elapsed_ms"] for r in routes):.2f} ms routing')
    if "F" in arms:
        st.markdown("**Estimated and injected noise**")
        estimates = []
        for level in conditions:
            matching = [r["diagnostics"]["routing"] for r in groups["E"]
                        if r["condition"] == level]
            if matching:
                valid = [r["noise_estimate"] for r in matching if r["noise_estimate"] is not None]
                estimates.append({"Condition": observation_label(level),
                                  "Nominal σ": report["noise"][level],
                                  "Median estimated σ": median(valid) if valid else None,
                                  "Median threshold": median(r["noise_threshold"] for r in matching),
                                  "Estimates available": f"{len(valid)} / {len(matching)}"})
        st.dataframe(pd.DataFrame(estimates), hide_index=True, use_container_width=True)
    if is_ambiguous:
        neighbors = [parse(row["expression"]).render() for row in report["sources"]
                     if row.get("source") == "fixed_slope_affine"]
        st.markdown("**Nearby affine skills**")
        st.code("\n".join(neighbors), language=None)
    with st.expander("Template and source hashes"):
        st.json(report["templates"])

with export:
    st.markdown("**Search records**")
    frame = pd.DataFrame([{**{k:v for k,v in r.items() if k not in ("diagnostics","trials","offset","frequency")},
                           "arm": arm_labels[r["arm"]], "attempts":len(r["trials"]), "calls":r["diagnostics"]["nonlinear_calls"],
                           "route":r["diagnostics"].get("routing",{}).get("selected")} for r in rows])
    st.dataframe(frame, hide_index=True, use_container_width=True)
    st.download_button("Download selection · CSV", frame.to_csv(index=False), "logos.csv", "text/csv")
    with st.expander("Run configuration and provenance"):
        st.json({k:v for k,v in report.items() if k not in ("runs","sources","summary","templates")})
