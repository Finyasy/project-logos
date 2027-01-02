# All ten original screen-rejected routes passed in isolation

[Audit protocol](decisions/018-original-forced-route-audit.md) · [Original comparison](adaptive_memory_results.md) · [Fresh Soft L1 screen study](soft_l1_screen_results.md)

This retrospective audit verified the original Decision 015 development
and assessment partitions, frozen candidate outputs, and archived fitter
source digests. The ten cases were the D-only solves whose winning route
Adaptive E rejected in its eligibility screen. The audit forced exactly
those routes through the original bounded template-only Soft L1 fitter.
All ten used the saved noise estimate and original Soft L1 scale rule.

| Gate | Passed |
|---|---:|
| Fit completed and produced a valid expression | 10 / 10 |
| Training and development RMSE | 10 / 10 |
| Locked interpolation RMSE | 10 / 10 |
| Locked extrapolation RMSE | 10 / 10 |
| All gates on the same fitted expression | **10 / 10** |

| Family | Condition | Draw | Train RMSE | Dev RMSE | Interpolation RMSE | Extrapolation RMSE | Gate per split |
|---|---|---:|---:|---:|---:|---:|---:|
| Offset | x-dependent · 0.24 | 3 | 0.286328 | 0.238262 | 0.013933 | 0.013933 | 0.48 |
| Composition | Outliers · 0.06 | 6 | 0.058186 | 0.055098 | 0.004010 | 0.004010 | 0.12 |
| Offset | Outliers · 0.24 | 8 | 0.215525 | 0.343831 | 0.005608 | 0.005608 | 0.48 |
| Composition | Outliers · 0.24 | 8 | 0.156282 | 0.276061 | 0.003990 | 0.003990 | 0.48 |
| Composition | Heavy tails · 0.24 | 8 | 0.231839 | 0.138967 | 0.028217 | 0.028217 | 0.48 |
| Offset | Outliers · 0.06 | 11 | 0.052406 | 0.023345 | 0.000214 | 0.000214 | 0.12 |
| Offset | x-dependent · 0.24 | 11 | 0.259833 | 0.238471 | 0.041729 | 0.041729 | 0.48 |
| Composition | Heavy tails · 0.06 | 12 | 0.054015 | 0.055374 | 0.000090 | 0.000090 | 0.12 |
| Composition | Outliers · 0.06 | 13 | 0.049690 | 0.024568 | 0.008234 | 0.008234 | 0.12 |
| Offset | Outliers · 0.24 | 14 | 0.250797 | 0.154515 | 0.000451 | 0.000451 | 0.48 |

The ten isolated fits used 166 nonlinear objective calls. In the
original search, seven of these tasks accepted a different candidate
that failed locked assessment and three exhausted the proposal budget.
The audit establishes that the known routes were recoverable in
isolation. The tasks were selected using original held-out outcomes.
Recovering them in normal search would still require admitting the
routes, queuing them, and reaching them before stopping. The original
search scores remain unchanged.

The audit can be reproduced with
`PYTHONPATH=src python experiments/audit_original_routes.py` while the
original sealed local directory is available. If it was moved, supply
the directory with `--sealed-dir`. Only redacted audit results go to
`artifacts/original_route_audit/trace.json`.
