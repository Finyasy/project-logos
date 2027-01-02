# Estimating noise recovered 54 solves over frozen E

[Protocol](decisions/009-estimated-noise-routing.md) · [Prior sweep](noise_sweep_results.md) · [Studio](visualization.md)

The separate 150-task development suite selected multiplier 2.00. The
grid of 1.00, 1.25, 1.50 and 2.00 solved 94, 97, 98 and 100 tasks,
respectively. The multiplier was frozen before the fresh lock.

## Locked comparison

The three policies ran 1,200 searches over the same 400 task instances.
Each noise level contains 80 tasks. The gates vary by level as specified
in Decision 008. Time includes routing and excludes the common 5.51 s
of source acquisition.

| Policy | Clean | σ 0.02 | σ 0.06 | σ 0.12 | σ 0.24 | Total / 400 | Search | Nonlinear calls |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| D · Compose | 52 | 50 | 52 | 50 | 53 | 257 | 5.29 s | 23,681 |
| Frozen E | 52 | 50 | 49 | 32 | 19 | 202 | 1.55 s | 1,020 |
| Estimated-noise E | 52 | 50 | 52 | 50 | 52 | 256 | 1.50 s | 2,135 |

Estimated-noise E solved every task D solved except one familiar
composition at σ 0.24. On that instance it estimated σ at 0.239, but
the best composition probe measured a centered residual spread of
0.405 against the capped threshold of 0.36. It routed to scratch and
exhausted its proposal budget. Its gains over frozen E were concentrated
in familiar offsets and compositions. Among the three non-additive
families, it added two rational-quartic solves at σ 0.24 and had the
same coverage as frozen E on cubic factors and phase shifts.

## Estimator readout

| Injected σ | Median estimated σ | Median applied threshold |
|---:|---:|---:|
| 0 | 0.000014 | 0.070 |
| 0.02 | 0.0209 | 0.070 |
| 0.06 | 0.0618 | 0.124 |
| 0.12 | 0.1183 | 0.237 |
| 0.24 | 0.2387 | 0.360 |

Estimation took 20.38 ms across 400 searches and is included in search
time. The 949 development acceptances yielded 715 held-out successes.
All 251 development abstentions exhausted the proposal budget. No run
hit the wall-clock limit.

The comparison tests independent Gaussian label noise on a local synthetic
suite. Local signal curvature can inflate individual estimates, and
median calibration across tasks does not establish calibration on each
draw or under other noise distributions.
