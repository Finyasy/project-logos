# 015 · Adapt the memory cap to gaps between eligible routes

Use the Decision 014 library, narrow composition probes, seven stress
conditions and quality gates. Compare four policies. D uses its existing
fixed order. Current E tries at most one screened route and fits with
least squares. Fixed cap-two E and adaptive E share the ranked screen,
template-only soft L1 factor 2.0 and least-squares basis fallback.

## Adaptive rule

Use the unchanged eligibility screen and ranking. Give strict matches
a gap score of zero and keep them first in source order. For each
eligible fitted route use its centered residual spread as the score.
Keep the first route and retain successors only while their score
minus the best score is at most δ times that task's existing screening
threshold. Keep at most four routes. With no eligible route, go straight
to basis search. This only changes the number of queued memory proposals.
Every attempted proposal consumes the same budget and evaluation stops
at the first training and development gate pass. Test-time assessment
never affects queue length.

## Tune separately and freeze

Use six draws per family from Decision 014 with development seed 93267.
Tune δ over 0.05, 0.15, 0.35 and 0.75. Maximize held-out successes on this
development suite, then minimize nonlinear residual calls, full proposals,
and δ, in that order. Record fixed cap-two E on the same development
suite as a reference. Its score does not choose δ. Record how often the
adaptive queue is shorter or longer than the eligible cap-two queue.
Timing does not break ties.

After tuning, freeze δ, code and gate digests and create a fresh private
suite with 16 draws per family. Run all four arms in rotated order at
20 proposals and a five-second cooperative limit. Freeze all 2,240
outcomes before opening assessment partitions. Report paired differences
against cap two as the direct adaptive-cap comparison. Report counts of
queued and actually attempted memory proposals, later-route solves,
and search and setup costs. Make the gap decision visible in Studio.
This remains a local locked synthetic evaluation.
