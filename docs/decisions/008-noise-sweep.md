# 008 · Frozen routing across noise levels and unseen structures

Evaluate A–D, original E and noise-aware E as they stood after Decision
007. Keep the noise-aware threshold at 0.070. Use the same four source
skills, first-eligible stop, 20 full proposals and five-second cooperative
wall limit. Keep exact replay strict. No training, tuning or policy
selection uses this benchmark.

## Task distribution

Draw 12 parameter sets per family with a fresh private seed. Use 64
training points, 32 development points, 32 held-out interpolation points
and 32 held-out extrapolation points per draw. Use the disjoint domains
and input sampling of Decision 006. Share the same latent law and inputs
across all five observation conditions for each draw.

| Family | Latent law | Parameter draw |
|---|---|---|
| Offset control | x² + c | c uniform in [2, 3.5] |
| Composition control | (2x + 1)² + c | c uniform in [2, 3.5] |
| Cubic factor | a x²(x + b) | a in [0.75, 1.5], b in [0.5, 1.5] |
| Phase shift | a sin(kx + p) | a in [0.75, 1.5], k in {1, 2, 3, 4, 5}, p in [0.4, 1.2] |
| Rational quartic | a x⁴/(1 + x²) | a in [0.75, 1.5] |

The last three generators are new to the Logos transfer suites. They
modify factors, phase or numerator shape beyond an additive offset.
Each can be represented by at most three existing basis terms with an
appropriate choice of coefficients. The benchmark can therefore reveal
budget or selection failures even on these new structures.

## Noise and scoring

Perturb training and development labels with independent zero-mean
Gaussian draws at standard deviations 0, 0.02, 0.06, 0.12 and 0.24. Use
latent labels for both assessment splits. The clean gate is 1e-8. For
positive noise levels, use RMSE at most twice the noise standard deviation
on each split, including both assessment splits. The gates scale with
noise. Compare policies within each level and interpret cross-level
coverage with that change in mind. Record actual errors and cases in which
the development gate passed but assessment failed.

## Lock and reporting

Use the same trusted worker and separate grading boundary as Decision 006.
Freeze the generated partitions, policy sources, protocol, frozen
threshold and gates before dispatch. Rotate order across the 300 task
instances and grade only after all 1,800 searches freeze their candidates.
Export redacted results to a new Studio dataset and preserve the earlier
runs. Compare coverage and compute by noise level and split out the three
new families from the two familiar controls. Count probes and library
acquisition costs. These are local synthetic results with paired noise
conditions. The independent unit is the parameter draw, not each search.
