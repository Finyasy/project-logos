# 004 · Does a learned template reduce discovery cost?

## Public development protocol

Freeze this pilot before implementing the search changes. It tests mechanisms
for H3 and H4. The curriculum deliberately includes targets aligned with
the library. A locked evaluation with unseen generators remains separate.

Learn x² + 1, x² + 4, x² + 9 and 2x + 1 by bounded integer enumeration
on source examples. Freeze only accepted programs. Mine single-slot
templates from their trees. Keep the order fixed and never add test winners.

| Arm | Priority queue before ordinary residual search |
|---|---|
| A | Empty |
| B | Replay frozen expressions unchanged |
| C | Fit mined templates, then replay B |
| D | Fit templates, then fit each template composed around each frozen skill, then replay B |

Search gets training and development points only. Estimate c from training
residuals within ±16. Validate every bound expression through the existing
parser. Charge invalid proposals and stop at the first candidate meeting
both RMSE gates of 1e-8. All arms have 20 proposals and 5 seconds per task
with cooperative deadline checks. No frequency refinement. Ordinary
discovery retains its full-budget ranking by default.

## Tasks and measurements

Use seeds 42–61 with 64 training, 32 development, 32 interpolation and
32 extrapolation inputs per task. Rotate arm order. Test exact recall,
new offsets of x², new offsets of (2x + 1)², unrelated periodic functions
and absolute value outside the grammar. Draw new offsets from 2, 3, 5,
6, 7, 8, 10, 11. Seeds repeat some formulas. Report each family separately.

Record attempts, failures, stop reasons, elapsed milliseconds, linear solves,
nonlinear objective calls including finite differences, optimizer work and
residual ranking calls. Separate first success from full search. Report
both assessment errors after freezing a candidate. Count a solution only
when both assessment RMSEs also meet 1e-8. Compare paired times on joint
successes and report all failures. Report acquisition and consolidation
separately, and amortize them across the full target stream for memory arms.
One-time costs can outweigh faster retrieval. Equal caps do not guarantee
equal work. These timings measure a local implementation.

D changes representational reach as well as order. Include a composition
that expands to a quadratic so A can express the answer. Test whether
the benefit survives unrelated tasks. If memory increases cost or reduces
coverage, report negative transfer. A win on replay alone says nothing
about generalization.
