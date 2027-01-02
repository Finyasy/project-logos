# Decision 024 · Same product skeleton for Logos and PySR

The [protocol](decisions/024-shared-product-skeleton.md) supplied
both fitters with a x² sin(ωx), hid both fitted parameters, and used
the same five grid starts, bounded amplitude projection and selected
frequency bracket. Logos used profiled SciPy least squares. The PySR
arm used the pinned SymbolicRegression.jl native constant optimizer
with joint BFGS on the two parameters and no structural mutations.

Both arms completed all 20 separate development tasks at the first
scheduled deadline of one second. At that frozen single-thread
deadline both completed all 80 locked tasks with no worker errors or
timeouts. All 160 artifacts replayed with valid predictions.

| Arm | Locked solves | Clean | Noisy | Train/dev passes | Median ID RMSE | Median OOD RMSE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Logos profiled least squares | 50/80 | 31/40 | 19/40 | 63/80 | 0.00583 | 0.05603 |
| PySR fixed-template BFGS | 48/80 | 29/40 | 19/40 | 62/80 | 0.00607 | 0.06024 |

Logos led by **2.5 percentage points** with a 95% clustered
bootstrap interval of **0.0 to 6.25**. The arms shared 48 solves and
30 misses. Logos solved the two remaining clean tasks. In one,
PySR missed the development gate. In the other, PySR passed both fit
gates and missed the OOD gate with RMSE 4.95e-8 against the 1e-8
threshold. The arms agreed on every noisy task. Each RMSE median
covers 80 models, including replayable abstentions.

The shared integer grid picked identical brackets across all tasks.
The bracket excluded truth on 18/80 tasks and neither arm solved any
of those. Among the 62 tasks with truth inside the bracket, Logos
solved 50 and PySR solved 48. Median absolute refined frequency
errors over all 80 were 0.001170 for Logos and 0.001574 for PySR.

| Arm | Median target wall ms | Median process CPU ms | Total target wall s | Startup + warmup s |
| --- | ---: | ---: | ---: | ---: |
| Logos profiled least squares | 2.60 | 2.38 | 0.212 | 1.027 |
| PySR fixed-template BFGS | 1.97 | 1.79 | 0.168 | 9.433 |

Both arms ran 480 outer proposals. Logos recorded 1,732 amplitude
solves and 1,252 nonlinear residual calls. PySR recorded 400 grid
amplitude solves and 1,385 native optimizer evaluations as reported
by SymbolicRegression.jl. These counters cover different operations.
The timing table separates the target runs from startup and warmup.

On this new draw, supplying the same structure and initialization
produced similar results. The interval includes zero. The comparison
does not establish an optimizer advantage or statistical equivalence.

Use the pinned [Decision 021 environment](external_baseline_results.md#local-runner)
and run `PYTHONPATH=.:src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m experiments.run_offgrid_pysr --shared-skeleton`
with that environment’s Python. Studio reads
`artifacts/shared_product_pysr/trace.json`. The private run retains
the sealed benchmark, Julia manifest hashes and fit attempts.
