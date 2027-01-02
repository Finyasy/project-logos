# Decision 026 · Adaptive product bracket results

The [protocol](decisions/026-adaptive-product-brackets.md) calibrated
a common single-thread wall deadline of one second on 20 tasks.
The independent 60-task tuning sweep selected a normalized gap of
**0.03 plus expansion on first-refinement gate failure** for Logos,
and **0.06 using the gap alone** for PySR. Those settings solved
44/60 and 43/60 tuning tasks with 13 and 14 second attempts,
respectively. Both passed the separate deadline check before the
locked draw.

## Fresh locked results

| Arm | Locked solves | Clean | Noisy | Second attempts | Median ID RMSE | Median OOD RMSE | Median wall ms | Median CPU ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Logos, single | 52/80 | 32/40 | 20/40 | 0 | 0.00554 | 0.05695 | 3.01 | 2.76 |
| Logos, adaptive | 59/80 | 36/40 | 23/40 | 21 | 0.00360 | 0.03237 | 3.24 | 2.93 |
| Logos, top two | 59/80 | 36/40 | 23/40 | 80 | 0.00360 | 0.03237 | 4.18 | 3.95 |
| PySR, single | 49/80 | 29/40 | 20/40 | 0 | 0.00579 | 0.06025 | 2.38 | 2.14 |
| PySR, adaptive | 54/80 | 32/40 | 22/40 | 24 | 0.00419 | 0.03713 | 2.48 | 2.23 |
| PySR, top two | 54/80 | 32/40 | 22/40 | 80 | 0.00419 | 0.03713 | 2.88 | 2.64 |

All 480 attempts completed and produced verified replay. Error
medians include abstentions. Adaptive Logos gained seven solves
over single (+8.75 pp, 95% interval 1.25 to 17.50). Adaptive PySR
gained five (+6.25 pp, interval 0 to 13.75). Neither lost any
single-bracket solve, and each matched the per-task solve outcomes of
its always-top-two control on this draw.

The first bracket contained the true frequency on 64/80 tasks.
The second bracket covered seven more, and both adaptive rules tried
all seven. Logos recovered all seven and PySR recovered five.
Among the 21 adaptive Logos expansions, ten came from gate failure
alone, five from gap alone, and six satisfied both triggers. All
24 adaptive PySR expansions came from the gap.

Adaptive Logos avoided 59/80 second attempts and reduced median
wall time by about 23% relative to top two. Adaptive PySR avoided
56/80 and reduced median wall time by about 14%. Logos recorded
1,743 nonlinear residual calls in adaptive mode, compared with
2,639 for top two. PySR reported 1,920 native evaluations in
adaptive mode, compared with 2,926 for top two. These work counters
describe different operations. Zero observed disagreement with top
two on this lock does not establish equivalence across future draws.

## Reproduce

With the [Decision 021 environment](external_baseline_results.md#local-runner)
and pinned Julia executable, depot and project, run
`PYTHONPATH=.:src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m experiments.run_offgrid_pysr --adaptive-brackets`.
Studio reads `artifacts/adaptive_product_brackets/trace.json`.
The private run keeps source and partition commitments, the tuning
sweep, and per-fit attempt logs.
