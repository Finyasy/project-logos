# Decision 023 · Off-grid product against PySR

The [protocol](decisions/023-offgrid-product-pysr.md) compares
Decision 020’s profiled least-squares fitter with the general
PySR grammar on new Decision 020-style product draws. Logos receives
the fixed a x² sin(ωx) skeleton. Both arms receive identical samples.
The comparison measures the value of that structural prior on the
declared family.

## Locked results

Both arms completed all 20 separate development tasks at the first
scheduled deadline of 1 second. At that frozen deadline, both
completed all 80 locked tasks with no timeouts or worker errors.
The 80 tasks represent 40 latent products observed in clean and noisy
conditions. All 160 artifacts produced verified held-out predictions.

| Arm | Locked solves | Clean | Noisy | Train/dev passes | Median ID RMSE | Median OOD RMSE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Logos, fixed skeleton | 62/80 | 36/40 | 26/40 | 73/80 | 0.00338 | 0.02625 |
| PySR, general grammar | 0/80 | 0/40 | 0/40 | 4/80 | 0.41377 | 10.36828 |

The paired difference was **77.5 percentage points** with a 95%
clustered percentile bootstrap interval of **67.5 to 87.5**. There
were 62 Logos-only solves and 18 joint misses. Each RMSE median is
over 80 predictions and includes artifacts from abstained fits. Clean
and noisy conditions use their preregistered separate gates.

The selected Logos bracket excluded the true frequency on 8/80
tasks. All eight missed the locked solve. Another ten tasks missed
despite the true frequency falling inside the bracket. Logos passed
development on 37 noisy tasks, of which 26 passed both held-out
gates. PySR passed development on four noisy tasks and missed at
least one held-out gate on each.

| Arm | Median target wall ms | Median process CPU ms | Total target wall s | Startup + warmup s |
| --- | ---: | ---: | ---: | ---: |
| Logos, fixed skeleton | 3.23 | 2.98 | 0.264 | 1.046 |
| PySR, general grammar | 329.11 | 187.05 | 26.297 | 16.215 |

Logos made 480 outer proposals, 1,690 amplitude solves and 1,210
nonlinear residual calls. PySR returned 696 hall-of-fame entries,
620 of which cleared AST export checks. Its native limit was ten
iterations. Its internal candidate evaluation count is unavailable in
this adapter. Both were subject to the same single-thread wall ceiling.
The measured times describe each configured method's actual work within
that ceiling. They exclude installation, startup, warmup, calibration
and locked scoring.

This is evidence for constrained recovery with the product skeleton
supplied. Any claim about general symbolic search would require a
comparison that equalizes access to the structural prior.

## Reproduce

Use the offline PySR and Julia environment from the
[Decision 021 setup](external_baseline_results.md#local-runner).
Set the same Julia executable, depot and project paths, then run
`PYTHONPATH=.:src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m experiments.run_offgrid_pysr`
with that environment’s Python executable. The runner conducts a
fresh local lock after development calibration. The public trace is
`artifacts/offgrid_pysr/trace.json`. Private files include the
sealed partitions, configuration, runtime hashes and attempt logs.
In Studio select **Off-grid product vs PySR · Decision 023**.
