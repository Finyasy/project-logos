# How to visualize Logos over time

**Keep the experiment runner independent of the dashboard.** Use the same
versioned reports in the local lab, a future shared application and any public
site. A page refresh should never launch discovery or score a hidden task.

## Now · Logos Research Studio

Install the research and studio extras. From the repository root run

```bash
python -m pip install -e '.[research,studio]'
PYTHONPATH=src python experiments/run_transfer.py
PYTHONPATH=src python -m streamlit run studio/app.py --server.address 127.0.0.1 --server.port 8517
```

Open [the local studio](http://127.0.0.1:8517/). If the five-arm trace
already exists, skip the experiment command to preserve the measured run.
Compare filters by family and shows mean cost. Trace inspects individual
seeds, routing probes and expressions. Memory shows acquisition and routing
costs. Data exports a filtered CSV. The app reads only the two local public
transfer reports. It performs no experiments on refresh.

## Offline HTML

Run `python experiments/plot_transfer.py` after the transfer pilot. Open
`artifacts/transfer_e/dashboard.html` and toggle arms in the legend. It reads
the compact summary at build time and embeds Plotly for offline use.
Keep coverage and failure counts visible alongside timing. Report setup
costs separately so a fast query cannot hide expensive library construction.

## When comparing many runs · Streamlit and Plotly

Extend the current workbench as the number of reports grows. Index immutable run directories by run ID, schema version, code
digest, configuration and seed. Start with JSON and a local SQLite index.
Use columnar files for trial histories once scans become slow. Cache by
content digest. Load the selected trace on demand.

1. Compare cohorts with identical task and budget definitions.
2. Plot fraction solved against elapsed time and proposal count separately.
3. Select a task to inspect failed fits, training residuals and skill lineage.
4. Show source acquisition and mining costs versus the number of tasks served.

## When collaborating · FastAPI and Next.js

Introduce a read-only FastAPI service when several clients need shared run
history, permissions or remote workers. Define versioned endpoints for runs,
summaries and paginated trials. Keep numerical aggregation in Python and
generate client types from OpenAPI. Use a separate worker for jobs with
explicit budgets. Keep the locked evaluator and its inputs outside this API.

Add Next.js if the team needs persistent links, custom comparisons and a
public research portal. A ChatGPT site or template can present curated
public findings. Export only reviewed aggregate snapshots. Keep private
seeds, task inputs and raw development traces out of the public site.

## References

- [Plotly offline HTML export](https://plotly.com/python/interactive-html-export/)
- [Streamlit fragments](https://docs.streamlit.io/develop/concepts/architecture/fragments)
- [FastAPI features and OpenAPI](https://fastapi.tiangolo.com/features/)
- [Next.js server and client components](https://nextjs.org/docs/app/getting-started/server-and-client-components)

## Locked noise benchmark

Run `PYTHONPATH=src python experiments/run_locked_transfer.py` from the
repository root to create a fresh locked comparison. The current redacted
trace is in `artifacts/locked_transfer/`. Select **A–E · Locked noise
benchmark** in Studio. Use **Observations** to switch between the clean
and noisy versions, and **Trace** to inspect a particular draw.
[Benchmark results](locked_transfer_results.md)

## Noise-aware comparison

Run `PYTHONPATH=src python experiments/run_locked_transfer.py --noise-aware`
to tune on the separate development suite and score a fresh locked suite.
Select **A–E and original E · Noise-aware benchmark** in Studio. Compare
filters observations. Trace shows original and noise-aware routing.
Memory shows the threshold grid and selected setting.
[Results](noise_aware_results.md)

## Frozen noise sweep

Select **Frozen policies · Noise sweep** for the 1,800-search comparison.
Leave **Observations** on **All levels** for the coverage curve or filter
one level to compare time, proposals and fitting work. Use **Trace** to
inspect an arm, draw and noise level. The error gates are visible below
the comparison. A fresh local run is available with
`PYTHONPATH=src python experiments/run_locked_transfer.py --noise-sweep`.
[Results](noise_sweep_results.md)

## Estimated-noise comparison

Select **Estimated-noise E · Locked comparison** to compare D, frozen E
and estimated-noise E. **Trace** shows the estimate, applied threshold
and probe details for one draw. **Memory** shows the tuning grid and
median estimated versus injected noise by condition. Generate a new
local run with
`PYTHONPATH=src python experiments/run_locked_transfer.py --estimated-noise`.
[Results](estimated_noise_results.md)

## Noise stress test

Select **Frozen policies · Noise stress test** for the outlier,
heavy-tail and x-dependent comparison. Use **Observations** to isolate
one regime and scale, and **Dev accepted** to compare development gate
coverage separately from **Solved**. The **Memory** tab compares
nominal and median estimated σ. Generate a fresh run with
`PYTHONPATH=src python experiments/run_locked_transfer.py --noise-stress`.
[Results](noise_stress_results.md)

## Robust fitting comparison

Select **Robust fitting · Locked stress comparison** to compare D,
current estimated-noise E and robust E. **Dev accepted** shows the
training and development gate, and **Solved** shows held-out success.
**Trace** shows the task's selected soft L1 scale and the cumulative
robust calls after each proposal. **Memory** shows the development
tuning grid. Generate a fresh run with
`PYTHONPATH=src python experiments/run_locked_transfer.py --robust-stress`.

## Template-only robust fitting

Select **Template-only robustness · Locked comparison** to compare the
four policies. **Memory** shows the separate development grid and the
prior scale factor for all-fit robust E. **Trace** shows the scope of
each soft L1 fit and its cumulative optimizer calls. Use **Task family**
to inspect offsets and cubic factors separately. A fresh run is
available via
`PYTHONPATH=src python experiments/run_locked_transfer.py --template-stress`.

## Ranked memory comparison

Select **Ranked memory · Locked comparison** for the three-policy
results. **Memory** shows the separate cap sweep and counts of tasks
with multiple eligible or attempted routes. **Trace** shows the
ranked memory queue and which proposals actually ran.
Run `PYTHONPATH=src python experiments/run_locked_transfer.py --ranked-stress`
to generate a fresh comparison. [Results](ranked_memory_results.md)

## Ambiguous memory stress test

Select **Ambiguous memory · Locked stress test**. Filter to **Ambiguous
composition** to see the narrow-probe task family. **Trace** shows
which memory routes were eligible, queued and attempted. **Memory**
shows the cap sweep, later-route solves and the fitted affine neighbors.
Run `PYTHONPATH=src python experiments/run_locked_transfer.py --ambiguous-stress`
to produce a fresh locally locked comparison.

## Adaptive memory cap

Select **Adaptive memory cap · Locked comparison** to compare adaptive
E with fixed cap-two E, current E and D. **Memory** shows separate
development tuning and how often the adaptive queue was shorter or
longer than fixed cap two. **Trace** shows the allowed gap, the ranked
queue and the memory proposals actually attempted. Run
`PYTHONPATH=src python experiments/run_locked_transfer.py --adaptive-stress`
to generate a fresh comparison.

## Online memory curriculum

Select **Online memory · Paired curriculum** to see cumulative held-out
solves and cumulative cost along the same task positions. Choose one
stream or sum all three. **Retention** compares stored expression
snapshots and replay metrics. **Task log** lists outcomes and promotions,
evictions and mining events. Generate a fresh pilot with
`PYTHONPATH=src python experiments/run_curriculum.py`.
[Results](online_memory_results.md)

The [adaptive-cap results](adaptive_memory_results.md#observed-efficiency)
link to an offline Pareto chart with a shared setup toggle. Rebuild it
from the saved trace with `PYTHONPATH=src python experiments/plot_adaptive_pareto.py`.

## Soft L1 eligibility screen

Select **Soft L1 screen · Locked comparison** to compare the two
eligibility rules. **Memory** shows the tuning grid and isolated
forced-route control. **Trace** shows the Soft L1 eligibility scale
and the ordinary centered RMSE used for ranking in the probe table.
Run `PYTHONPATH=src python experiments/run_locked_transfer.py --soft-screen-stress`
for a fresh comparison. [Results](soft_l1_screen_results.md)

## Original forced-route audit

Select **Original routes · Forced-fit audit** for the ten Decision 015
routes replayed in isolation. The table shows why each route was screened
out and its forced-fit RMSE on each split. The provenance expander links
the redacted report to the original sealed run through digests.
[Audit results](original_forced_route_results.md)

## Product structure controls

Select **Product structure · Locked comparison**. Filter to clean or
noisy observations and inspect per-frequency attempts under **Task trace**.
Run `PYTHONPATH=src python -m experiments.run_product_structure` for
a fresh sealed suite. [Results](product_structure_results.md)

## Off-grid product refinement

Select **Off-grid product · Locked comparison** for the four arms.
The comparison shows outer proposals, linear and nonlinear work, and
bracket misses. Use **Task trace** to inspect the chosen bracket,
refined frequency and assessment outcome. [Results](offgrid_product_results.md)

## External baselines

Select **External baselines · Locked OOD and size** after generating
the Decision 021 trace. Filter by observation noise and inspect
per-task extrapolation error, the three deployment-size boundaries and
development deadline calibration. [Results and runner](external_baseline_results.md)

## Offline replay footprint

Select **Replay footprint · Decision 022** to compare model, replay
code and staged runtime bytes. **Replay verification** shows which
locked outcomes were preserved. [Results](replay_footprint_results.md)

## Off-grid product vs PySR

Select **Off-grid product vs PySR · Decision 023** to compare paired
locked solves by frequency bin, RMSE, bracket coverage and compute.
The observation-noise filter applies to all three views.
[Results](offgrid_pysr_results.md)

## Shared product skeleton

Select **Shared product skeleton · Decision 024** for the
matched-prior solve comparison, common bracket diagnostics and
optimizer work. [Results](shared_product_pysr_results.md)

## Top-two product brackets

Select **Top-two product brackets · Decision 025** for paired gains
and losses, bracket coverage and native optimizer work by noise
condition. [Results](product_bracket_ablation_results.md)

## Adaptive product brackets

Select **Adaptive product brackets · Decision 026** for the six locked
arms, bracket coverage, expansion reasons, timing and the separate
development sweep. [Results](adaptive_product_brackets_results.md)
