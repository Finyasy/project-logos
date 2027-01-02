# Empirical review after Decision 015

[Research roadmap](roadmap.md) · [Adaptive-cap results](adaptive_memory_results.md)

The clearest current result is a paired comparison within a frozen
library. Adaptive E solved all 355 instances fixed cap-two E solved,
plus 11 ambiguous compositions. Seven passed on route three and four
on route four. Both used the same screen, fitter, gates and proposal
budget. The shortlist changed on 87 of 560 tasks. This supports
adaptive queue sizing on the overlapping library and narrow probes
used in the suite.

| Claim in the review | Reading of the evidence |
|---|---|
| Residual guidance cuts discovery cost | Proposal 2 versus 55 measures first eligible structure on a public target. It supports faster discovery in proposal count on that fixture. |
| D is compute-prohibitive | D remains useful as a coverage reference. It solved 380/560 versus adaptive E's 366/560 in Decision 015. Adaptive E used 2.65 s versus D's 12.14 s in target search. Including the shared 5.49 s setup in both costs gives 8.14 s versus 17.63 s in that run. The comparison also changes coverage. |
| Noise-aware routing is solved | The estimator was useful under several local synthetic regimes. Median estimates fell below nominal RMS noise under heavy tails and outliers. A policy tuned for one generator may behave differently under shifts in noise or probe geometry. |
| Soft L1 belongs only in templates | All-fit soft L1 lost cubic-factor solves on the tested stress suite. Template-only soft L1 and current E solved the same set on a different locked run. These results support freezing current fitters during the next ablation. They do not establish a general choice of loss for basis fitting. |
| Product failures establish the need for two slots | Decision 006's product family was outside the sparse basis. Decision 014 used a different ambiguity curriculum. Adding two slots to the miner could help only if the library first contains a useful structure. Test representation, proposal order and parameter fitting as separate controls. |
| The current platform demonstrates continual learning | These studies use libraries frozen before target search. The local grading boundary protects held-out scores from the trusted worker. Independent custody, online retention and learned routing remain open. |

[Discovery pilot](decisions/002-discovery-pilot.md) · [Stress results](noise_stress_results.md) · [Robust fits](robust_stress_results.md) · [Template-only fits](template_robust_results.md)

## Sequence for the next phase

1. Run a bounded online-memory pilot with existing expressions and
   templates. Compare scratch search, online concrete reuse and online
   template reuse on the same ordered streams. Record acquisition,
   mining and replay costs separately and charge them to the policy
   that incurred them. Keep the evaluator outside the learning loop.
2. Establish a representation control for products and transformed
   periodic functions. A supplied correct structure with fitted
   constants tests whether the fitter can recover the target. Then
   compare single-slot multiplicative probes against additive probes
   before introducing two-slot mining. Ratio features need domain guards
   where the saved program vanishes or changes sign.
3. Compare frozen variants with PySR and CPU PyTorch in an independent
   experiment. Publish budget and completion criteria and distinguish
   candidate bytes, marginal bytes in an existing runtime and the full
   cold deployment footprint needed to reproduce inference.
4. Prototype multivariate execution in a separate milestone. A plane in
   two input dimensions has three coefficients. Three generic points can
   fit it exactly, leaving no residual contrast to estimate noise.
   Validate contrasts on larger, well-conditioned neighborhoods before
   using a multivariate noise estimate for routing. Sequential control
   also needs environment contracts and evaluation of full trajectories.

Keep explicit source lineage and task attempts from the first pilot.
A small run can use the existing file-backed registry and versioned
JSON reports. Add SQLite when selecting experiments or querying lineage
becomes a measured bottleneck, and separate the identity of an expression
from the evidence for each promotion. Count queued, attempted,
development-accepted and held-out outcomes separately. Study quarantine
as an ablation with enough observations and a recovery path before
enabling it. A small apparent success rate can reflect hard tasks or
ineligible routes as much as poor templates.

## Decision after the screen experiments

Keep centered RMSE as the default for the tested ambiguity suite.
The development-only forced-route control recovered 5 of 1,633
rejected routes (0.31%). This is the recovery rate among rejected
routes under one fitter and gate, not the precision of admitted
routes or an upper bound on future coverage gains. The retrospective
Decision 018 audit was selected differently: it forced D's known
winning routes for ten original screen rejections, and all ten passed
in isolation. The results answer different questions.

On the fresh Decision 017 lock, Soft L1 admitted 684 routes versus
662 for centered RMSE and solved 325 tasks versus 331. The extra
admissions were not individually graded, so they cannot be counted
as false positives. The six losses identify a change in full-search
coverage. The trace does not establish that moderate uniform residuals
caused them. Retain these distinctions in future summaries.

[Soft L1 results](soft_l1_screen_results.md) · [Original route audit](original_forced_route_results.md)

## Recommended next experiment · Product structure

Use the next decision number, 019. Decision 016 already ran the
[online memory pilot](online_memory_results.md), including frozen
replay retention. Longer and differently ordered streams can test
amortization more reliably. Decision 018 already records the
original forced-route audit.

Start product discovery with the Decision 006 generator
`a*x²*sin(k*x)`, for which each arm solved zero of 24 instances
across the clean and noisy conditions. Compare three controls:

| Control | Information available | What it isolates |
|---|---|---|
| Correct product with frequency supplied | Known skeleton and frequency, amplitude fit on training samples | Whether the bounded fitter and evaluator can recover a representable target |
| Fixed product skeleton with frequency hidden | Search a declared frequency grid and fit amplitude from training samples | Whether a small multiplicative search can recover the structure at a measured cost |
| Current sparse basis | Ordinary proposals, matched task and evaluation protocol | Coverage under the existing representation |

The supplied-structure control is diagnostic because it receives extra
information. It should never count as discovery from scratch. For
scale probing, use normalized projection onto a candidate's prediction
vector and log ill-conditioned cases. This avoids division at the zero
crossings of sine. Hold a later continuous-frequency condition separate
from the integer-grid pilot. Consider two-slot mining only after the
fixed-skeleton search shows a performance gain and the library has
examples with the relevant product structure. Multivariate execution
and Grid-World belong in a separate design and evaluation milestone.

## Status correction after Decision 019

The three product controls are complete. The target was c x² sin(kx).
Both supplied and hidden-frequency product arms solved 72/72. The
sparse basis solved 0/72. The hidden grid recovered integer frequency
in all 72 cases. This does not establish continuous-frequency search
or automated two-slot mining. [Product results](product_structure_results.md)

The adaptive-cap speed ratio of 4.58 refers to target search alone.
With acquisition included, the observed comparison was about 2.17×,
with D solving more tasks. A matched proposal cap does not equalize
optimizer work. The online amortized cost per solve was 5.216 ms for
template reuse and 5.223 ms for scratch on these streams. The values
round to the same number at two decimals. Template reuse used more
total time and solved more tasks, so this does not show a general
break-even point.

The expression interpreter bounds generated execution. Existing local
locks use trusted worker processes and separate scoring, without an
OS sandbox claim for arbitrary code. The next proposed evidence gap
is a controlled external-baseline and replay-footprint comparison.
[Proposed protocol](decisions/021-external-baseline-pilot.md)
