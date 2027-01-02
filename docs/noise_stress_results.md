# Estimated-noise E retained most of D's coverage under noise stress

[Protocol](decisions/010-noise-stress.md) · [Prior Gaussian study](estimated_noise_results.md) · [Studio](visualization.md)

Three frozen policies ran 1,680 searches across 560 paired task
instances. Each condition contains 80 instances. Estimated-noise E
kept multiplier 2.00, floor 0.070 and cap 0.36.

| Condition | D · Compose | Frozen E | Estimated-noise E |
|---|---:|---:|---:|
| Clean | 56 | 56 | 56 |
| Outliers · σ 0.06 | 53 | 51 | 52 |
| Outliers · σ 0.24 | 58 | 23 | 55 |
| Heavy tails · σ 0.06 | 51 | 51 | 51 |
| Heavy tails · σ 0.24 | 49 | 17 | 44 |
| x-dependent · σ 0.06 | 54 | 53 | 54 |
| x-dependent · σ 0.24 | 52 | 16 | 49 |
| **Total / 560** | **373** | **267** | **361** |

Every frozen E solve was also solved by estimated-noise E. D solved
all 361 tasks estimated-noise E solved, plus 12 more. Those 12 consisted
of three compositions, five offsets and four rational quartics.
Of the 94 gains over frozen E, 92 came at σ 0.24. The hardest high-noise
regime for estimated-noise E was the heavy-tailed condition.

## Compute and assessment

| Policy | Development accepts | Held-out solves | Nonlinear calls | Search time |
|---|---:|---:|---:|---:|
| D · Compose | 480 | 373 | 32,557 | 7.23 s |
| Frozen E | 443 | 267 | 1,276 | 1.99 s |
| Estimated-noise E | 477 | 361 | 2,754 | 2.12 s |

Estimated-noise E spent 29.0 ms estimating noise. Search time includes
that cost and excludes the common 5.51 s of library acquisition. All
280 development abstentions exhausted their proposal budget and none
reached the wall limit. There were 399 development acceptances that
did not meet the locked scoring gate.

## Noise estimates

| Condition | Nominal RMS σ | Median estimate | Median threshold |
|---|---:|---:|---:|
| Clean | 0 | 0.000013 | 0.070 |
| Outliers · low | 0.06 | 0.0355 | 0.0709 |
| Outliers · high | 0.24 | 0.1379 | 0.2758 |
| Heavy tails · low | 0.06 | 0.0450 | 0.0900 |
| Heavy tails · high | 0.24 | 0.1811 | 0.3600 |
| x-dependent · low | 0.06 | 0.0516 | 0.1031 |
| x-dependent · high | 0.24 | 0.2041 | 0.3600 |

The contrast estimator uses a median with Gaussian calibration.
Its estimates sit below nominal RMS in these three regimes, especially
when rare outliers contribute much of the variance. The pipeline still
uses ordinary least-squares fitting and absolute RMSE gates. Coverage
compares policies on one fresh synthetic suite, with 16 draws per
family paired across seven conditions. Comparisons across levels use
different absolute scoring gates.
