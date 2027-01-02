# Adaptive queue length recovered 11 solves beyond fixed cap two

[Protocol](decisions/015-adaptive-memory-cap.md) · [Studio](visualization.md)

Adaptive E and fixed cap-two E used the same verified library, eligibility
screen, template-only soft L1 factor and least-squares basis fitter.
Only the queue length rule changed between them. Current E used its
existing single-route least-squares policy. D used its existing fixed
order with the same library.

## Separate development tuning

Each setting ran on the same 210 development instances. The selected
rule queues eligible routes within 0.15 times the screen threshold of
the best score, up to four. The top three settings tied on coverage,
nonlinear calls and full proposals. The smaller gap ratio broke the tie.

| Policy or gap ratio | Solves | Nonlinear calls | Full proposals | Queued routes |
|---|---:|---:|---:|---:|
| Fixed cap two | 126 | 1,734 | 1,012 | 137 |
| 0.05 | 125 | 1,733 | 1,035 | 128 |
| **0.15** | **131** | **1,851** | **960** | **153** |
| 0.35 | 131 | 1,851 | 960 | 173 |
| 0.75 | 131 | 1,851 | 960 | 195 |

## Fresh locked ambiguity comparison

The four arms ran 2,240 searches on the same 560 instances per policy.
Each noise condition contains 80 instances.

| Condition | D | Current E | Fixed cap-two E | Adaptive E |
|---|---:|---:|---:|---:|
| Clean | 58 | 58 | 58 | 58 |
| Outliers · σ 0.06 | 54 | 52 | 52 | 52 |
| Outliers · σ 0.24 | 53 | 41 | 44 | 49 |
| Heavy tails · σ 0.06 | 55 | 52 | 54 | 54 |
| Heavy tails · σ 0.24 | 54 | 45 | 47 | 50 |
| x-dependent · σ 0.06 | 53 | 52 | 53 | 53 |
| x-dependent · σ 0.24 | 53 | 43 | 47 | 50 |
| **Total / 560** | **380** | **343** | **355** | **366** |

Adaptive E preserved every fixed cap-two solve and added 11 ambiguous
compositions. Seven were solved on the third memory proposal and four
on the fourth. Composition coverage was 111/112 for D, 78/112 for
current E, 90/112 for fixed cap two and 101/112 for adaptive E. The two
ranked policies had the same solved set on the four control families.

Adaptive E shortened 40 queues and lengthened 47 compared with fixed cap
two. The policies queued 398 and 354 routes, respectively, and attempted
301 and 276. Each attempted route counted against the same 20 full
proposals.

| Policy | Development accepts | Held-out solves | Nonlinear calls | Target search time |
|---|---:|---:|---:|---:|
| D | 502 | 380 | 53,863 | 12.14 s |
| Current E | 485 | 343 | 2,751 | 2.27 s |
| Fixed cap-two E | 493 | 355 | 4,271 | 2.60 s |
| Adaptive E | 496 | 366 | 4,661 | 2.65 s |

Search time includes routing and excludes the 5.49 s shared source
acquisition. All 264 development abstentions exhausted the proposal
budget. None timed out. The comparison concerns this local synthetic
suite with intentionally overlapping memory probes and one timing run.

## Post-hoc routing audit

D solved 15 cases Adaptive E missed. Adaptive E solved one case D
missed, producing the net difference of 14. Adaptive E exhausted its
proposal budget on seven of the 15 D-only cases. On the other eight,
it accepted a development candidate that failed the locked assessment.
The 15 cases were ten compositions and five offsets.

Match D's accepted route to the corresponding Adaptive E probe by
template kind and composed expression. The first point at which the
route left Adaptive E's queue was:

| Where D's winning route was excluded | Cases |
|---|---:|
| Centered residual spread exceeded the eligibility threshold | 10 |
| Passed eligibility and the score-gap rule, but ranked beyond cap four | 4 |
| Passed eligibility, but lay outside the score gap | 1 |

This traces the route through screening and ranking. D and Adaptive E
use different fitting losses. The audit cannot establish whether
forcing the recorded route through Adaptive E would recover a solve.
A development acceptance also terminates search, so queuing a route
does not guarantee reaching it.

## Observed efficiency

| Policy | Solves / 560 | Full proposals | Memory attempts | Search time | Solves/s | Solves/s with setup |
|---|---:|---:|---:|---:|---:|---:|
| Current E | 343 | 2,373 | 247 | 2.27 s | 151.1 | 44.2 |
| Fixed cap-two E | 355 | 2,230 | 276 | 2.60 s | 136.5 | 43.9 |
| Adaptive E | 366 | 2,169 | 301 | 2.65 s | 138.2 | **44.9** |
| D · Compose | **380** | 6,690 | 6,024 | 12.14 s | 31.3 | 21.5 |

Throughput uses unrounded elapsed values from the same 560 tasks.
Setup includes acquisition and template mining. All four points are
nondominated on these observed search time and solve-count values.
The small differences in setup-inclusive throughput among the E
variants come from one timing run. Memory attempts count evaluated
non-basis proposals, including replay. Full proposals include basis
proposals as well and should not be inferred from queue lengths.

The [offline interactive plot](../artifacts/adaptive_stress/pareto_frontier.html)
toggles setup cost and shows proposal counts and nonlinear calls on hover.
Generate it with `PYTHONPATH=src python experiments/plot_adaptive_pareto.py`
using the optional `plots` dependencies and the saved adaptive trace.

## Follow-up experiment to consider

Compare the existing centered RMSE screen with a median-centered
soft L1 spread on a new development suite. Soft L1 reduces the influence
of extreme residuals while retaining a signal from large errors. Its
score distribution differs from centered RMSE. Test threshold
calibration or match candidate volume before attributing any gain to
the loss. Record the loss scale, estimator fallback, and threshold as
separate settings. Keep strict replay unchanged. For routes rejected by
the screen, use a development-only forced-route control through Adaptive
E's existing fitter and gates to measure how often an available route
would actually succeed.

Record useful-route recall, screening volume, second-stage fit costs,
and changes in held-out coverage after freezing the policy for a fresh
lock. Track premature development acceptance separately. Test larger
hard caps and a wider score gap in separate arms. Reserve multiplicative
probes for a separate task family because the misses in this audit
already had additive memory routes.

A subsequent [original-route audit](original_forced_route_results.md)
forced the ten rejected routes through the archived Adaptive E fitter
and all ten passed. The original policy outcomes above remain the
baseline for search performance.
