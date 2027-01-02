# 002 · Symbolic discovery pilot

[Research specification](../research_spec.md) · [Protocol](001-symbolic-search.md) · [Reproduction commands](../../experiments/README.md) · [Results](../../experiments/pilot.json)

## What changed

The first demo enumerated integer coefficients. In v0.1.0, Logos selects up to three terms from a bank of 17 functions of one variable and fits their weights on training data. The same bank is available to all three strategies. This finite space contains 833 combinations before injection of saved skills. The search can select a mixed periodic and polynomial function without receiving its coefficients or structure. The bank itself is a strong prior.

An early depth-first-by-term-count schedule exhausted a 100-candidate budget before reaching a three-term quadratic. Sorting the fallback queue by the sum of basis node counts plus the number of additions brought that example inside the budget. This is a development decision informed by the public suite. The fixtures remain exploratory.

## Experiment A · Budget and ordering

The census evaluates all 1,331 integer coefficient triples against all 1,331 candidate expressions with a common training and development split. Exactly one candidate passed both error thresholds for each target. For speed, the census evaluates each expression once per input, computes a matrix of pairwise errors and reorders its columns. This measures search coverage. Batched timings do not predict per-task search latency.

| Order | Constants solved / 11 | Linear / 110 | Quadratic / 1,210 | Total at 1,000 |
|---|---:|---:|---:|---:|
| Fixed | 11 | 110 | 879 | 1,000 |
| Shuffle 42 | 7 | 84 | 909 | 1,000 |
| Shuffle 43 | 10 | 81 | 909 | 1,000 |
| Shuffle 44 | 9 | 79 | 912 | 1,000 |

Each order covered 75.13% at this budget. It is a counting consequence of the one-to-one match. Both continuous least squares and rounding to the allowed integers recovered 1,331/1,331 given the exact basis [1, x, x²]. This control shows how much work disappears when structure is supplied.

## Experiment B · First eligible expression

Each cell lists the first eligible attempt for seeds 42, 43 and 44. A dash means the run abstained. Search continued to 100 attempts so later eligible candidates could compete on complexity. Each fixture has 64 training, 32 development, 32 interpolation and 32 extrapolation samples. The gates require both training and development RMSE at most 1e-8. The two assessment splits never enter the search API.

| Public target | Ordered | Shuffled | Residual-guided |
|---|---|---|---|
| 2 sin(3x) + x² | 55, 55, 55 | 4, 30, 30 | 2, 2, 2 |
| 1.7 sin(2.63x) + 0.65x², frequency refinement on | 55, 55, 55 | —, —, 30 | 2, 2, 2 |
| Absolute value, absent from the finite basis | —, —, — | —, —, — | —, —, — |

For the mixed fixture at seed 42, the residual-guided winner's extrapolation RMSE was about 3.63e-15. The degree-two regression control scored 2.42. The dictionary contains a sine term at the right frequency. The three seeds resample inputs to the same functions. This pilot cannot establish general superiority, semantic understanding or a speedup from the first-success position. A single proposal with frequency refinement may require many residual evaluations.

## Limits and next controls

- Scores at near-zero error vary with platform and linear algebra backend. Compare within tolerance.
- The archive reports all attempts when a full report is requested. The strict gate targets noiseless data. A failed gate still allows diagnostic scoring of the best available expression.
- Frequency refinement uses bounded finite-difference least squares on a single harmonic with coefficients solved at each trial. It does not optimize arbitrary trees. The fit counter includes internal residual calls. An unfinished solver can contribute a candidate subject to the usual numerical checks.
- Exact duplicates in the normalized term bank collapse. Ten-point training signatures are diagnostic only. A probe match never discards a program.
- Complexity counts AST nodes plus a penalty per fitted occurrence, including inlined fitted leaves. Shared parameter bindings and an MDL code for residuals remain open.
- Composition substitutes unary expressions and rechecks the expanded tree. Repeated subtree mining identifies exact patterns. There is no automatic library consolidation or learned recognition model.
- Keep the next locked evaluation external. Freeze the grammar and strategy, vary the generating structures, include noisy data, and measure quality, time and bytes on the same independent tasks. Separate CSV inputs support this workflow. The researcher controls access to the files.
