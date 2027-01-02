# 009 · Estimating observation noise for selective retrieval

## Policy

Estimate the noise scale from at most the first 64 training examples.
Sort them by input, split into disjoint groups of four and compute a
third divided difference in each group. Normalize the contrast weights
to unit Euclidean norm. This cancels local quadratic signal and keeps
the contrast variance equal to the observation noise variance under
independent Gaussian noise. Estimate sigma as median absolute contrast
divided by 0.67448975. Skip groups with duplicate or numerically
indistinguishable inputs. If fewer than four usable groups remain,
fall back to the frozen threshold.

Keep the strict replay and template checks, eight-point probes, at most
one selected memory proposal, and ordinary verification. For the
centered residual screen use max(0.070, min(0.36, m × estimated sigma)).
The floor preserves the frozen setting at low estimated noise. The cap
bounds the relaxation when curvature inflates the estimate. Treat the
estimator as a proxy on functions with substantial local variation.
The router receives training examples only. Report its estimate,
contrast count, applied threshold and estimator time. Include that
time in the search budget and elapsed time.

## Separate tuning

Use the Decision 008 generators, noise levels and gates on a development
suite with seed 92143 and six draws per family. Evaluate multipliers
1.00, 1.25, 1.50 and 2.00. Select by the most held-out successes on this
development suite, then by the fewest nonlinear calls, then by the fewest
full proposals, then by the smallest multiplier. Preserve all grid
results. Do not let timing decide the setting.

## Fresh locked comparison

After tuning, freeze the selected multiplier, sources, protocol and
partitions before search. Draw 16 fresh parameter sets per family with a
private seed. Use the five paired noise conditions and unchanged gates
of Decision 008. Compare D, frozen noise-aware E at 0.070, and the new
estimated-noise E. Rotate order and allow 20 proposals and five seconds
per run. Freeze all 1,200 candidate records before scoring. Retain
failures and report coverage and costs by noise level and task family.
In Studio, expose the estimator trace and summarize estimated versus
injected noise by condition. Keep raw test data and the private seed
outside the repo and the viewer. This remains a local lock with a
trusted search worker.
