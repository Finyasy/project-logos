# Decision 025 · Single versus top-two product brackets

The [protocol](decisions/025-top-two-product-brackets.md) reused the
fixed product skeleton and solver settings from Decision 024. All
four arms completed refinement and export on all 20 separate
development tasks under the first scheduled deadline of one second.
That single-thread deadline was frozen before drawing 40 fresh
latent products, each observed once clean and once noisy.

## Locked results

| Arm | Solves | Clean | Noisy | Median ID RMSE | Median OOD RMSE | Median wall ms | Median CPU ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Logos, single | 58/80 | 33/40 | 25/40 | 0.00533 | 0.05567 | 2.65 | 2.46 |
| Logos, top two | 60/80 | 34/40 | 26/40 | 0.00518 | 0.04794 | 3.75 | 3.53 |
| PySR, single | 54/80 | 29/40 | 25/40 | 0.00549 | 0.05762 | 2.12 | 1.91 |
| PySR, top two | 55/80 | 29/40 | 26/40 | 0.00533 | 0.05567 | 2.59 | 2.38 |

Top two gained two solves for Logos (**+2.50 pp**, 95% clustered
interval **0 to 7.50**) and one for PySR (**+1.25 pp**, interval
**0 to 3.75**). Neither fitter lost any single-bracket solves.
All 320 models replayed with valid predictions. Error medians include
replayable abstentions. No worker errors or hard timeouts occurred.

The first bracket contained the truth on 66 tasks. The second bracket
added two tasks, both observations of the same latent target, and 12
tasks remained outside both brackets. Logos recovered both of the
newly covered tasks. PySR recovered the noisy observation. Each
top-two fitter selected its second bracket on four tasks. Choosing the
second bracket is therefore distinct from adding a locked solve.

## Cost of the second bracket

| Arm | Outer proposals | Amplitude solves | Native optimizer work | Total target wall s |
| --- | ---: | ---: | ---: | ---: |
| Logos, single | 480 | 1,703 | 1,223 residual calls | 0.216 |
| Logos, top two | 560 | 2,991 | 2,431 residual calls | 0.301 |
| PySR, single | 480 | 400 | 1,554 reported evaluations | 0.181 |
| PySR, top two | 560 | 400 | 3,079 reported evaluations | 0.213 |

Median target wall time rose about 41% for Logos and 22% for PySR.
Startup, warmup, calibration and assessment are outside these
figures. This draw ties the observed gain to one latent target,
and both paired intervals include zero.

Use the pinned [Decision 021 environment](external_baseline_results.md#local-runner)
with the same Julia project and depot paths, then run
`PYTHONPATH=.:src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m experiments.run_offgrid_pysr --bracket-ablation`.
Studio reads `artifacts/product_bracket_ablation/trace.json`.
The private run retains the original attempts, sealed partitions
and protocol, source and Julia environment hashes.
