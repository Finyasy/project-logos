# 010 · Frozen routing under outliers, heavy tails and x-dependent noise

Freeze D, frozen E at 0.070 and estimated-noise E at multiplier 2.00
with the 0.070 floor and 0.36 cap from Decision 009. Keep the existing
template library, least-squares fitting, training-only estimator, eight
probe points, 20-proposal budget and five-second cooperative deadline.
No tuning or policy selection uses this stress suite.

## Paired noise regimes

Use 16 fresh parameter draws per family from Decision 008. Reuse each
draw's inputs and latent function across a clean control and six noisy
conditions. Perturb training and development independently. Use no noise
on interpolation or extrapolation labels. The nominal sigma is 0.06 or
0.24 in each noisy regime.

| Regime | Observation error |
|---|---|
| Rare outliers | A 95% Gaussian component with standard deviation 0.5σ and a 5% Gaussian component with standard deviation √15.25 σ. The mixture variance is σ². |
| Heavy tails | Student t with three degrees of freedom, scaled by σ/√3 so the variance is σ². |
| x-dependent | Gaussian with standard deviation σ(0.4 + 0.6 abs(x))/√1.12. The average variance over uniform inputs on [-2, 2] is σ². |

The clean gate is 1e-8. For noisy observations use 2σ RMSE on each
split, following Decision 008. Sigma in the gate denotes the nominal
scale, even when one sample contains unusually large residuals. Retain
development rejections and report them separately from assessment
failures. The existing gate and fitting rules are part of the test.

## Lock and reports

Use the local sealed-partition workflow of Decision 006. Freeze source
digests, policy settings and protocol before search. Use a private seed
and keep raw partitions outside the repository. Rotate arm order across
560 task instances and freeze all 1,680 candidates or abstentions before
scoring. Report results by regime, nominal scale and family. Show
estimates against nominal RMS noise, which may differ from the typical
residual spread under a mixture or a heavy-tailed law. Preserve earlier
Studio datasets. This test measures how the frozen pipeline behaves on
these synthetic generators.
