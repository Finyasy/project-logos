# 017 · Soft L1 eligibility with a forced-route control

Use the Decision 014 ambiguity suite, noise regimes, source library
and RMSE gates. Both arms use the adaptive E policy from Decision 015:
noise multiplier 2.0, score-gap ratio 0.15, hard cap four, template-only
soft L1 factor 2.0, and least-squares basis fallback. Use 20 proposals
and a five-second cooperative deadline. Change eligibility alone.
Keep strict matches and exact replay unchanged. Rank admitted fitted
routes by ordinary centered RMSE and use the original score-gap
allowance on that scale.

## Eligibility and separate tuning

For the new screen, median-center the eight signed probe residuals.
Use the square root of mean Soft L1 loss with scale equal to twice the
estimated noise, floored at 0.005. If the estimator has no value, use
scale 0.070. Admit a fitted route when this spread is no greater than
a tuned multiple of the original eligibility threshold. Measure
candidate volume as the total number of eligible routes over the
paired development suite.

Use six draws per family and seed 108271 for the separate development
suite. Compare threshold multipliers 0.60, 0.75, 0.90 and 1.05.
Among settings within 10% of baseline candidate volume, maximize
held-out solves, then minimize nonlinear residual calls, full
proposals, and threshold multiplier. If none is within 10%, choose
the smallest absolute volume difference first and use the same
tie-breaks. Record any fallback and the baseline run.

## Forced-route development control

For every fitted route rejected by the ordinary screen, try that route
in isolation on the same development task with Adaptive E's template
fitter and full RMSE training and development gates. Grade any
development acceptance against both held-out splits of the tuning
suite. These forced fits do not alter any queue, scores or time for the
normal policy runs. Log their work separately. Count routes that
succeed, tasks with at least one such route and how many of those
routes each Soft L1 threshold would admit. A useful admitted route
can still be ranked out or reached after an earlier candidate passes.
Do not use a forced-route control on the locked suite.

## Fresh locked comparison

Freeze the selected multiplier, source digests and protocol, then
generate 16 private fresh draws per family across the seven paired
conditions. Rotate arm order and freeze all 1,120 normal outcomes
before grading. Report paired coverage, accepted candidates that fail
assessment, eligible route volume, search time and nonlinear calls.
In Studio expose the tuning grid, isolated forced-route counts and
both eligibility and ranking scores. Preserve previous datasets.
