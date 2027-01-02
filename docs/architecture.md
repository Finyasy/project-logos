# Implemented architecture · v0.1.0

```mermaid
flowchart TD
  A[Training and development examples] --> S[Propose basis terms]
  K[Saved unary skills] -->|Optional injection| S
  S --> F[Fit coefficients on training points]
  F --> D[Validate bounded JSON tree]
  D --> T[Training errors]
  T -->|Residual-guided mode| S
  D --> G[Development gate and ranking]
  G -->|Eligible winner| R[Save expression by content hash]
  G -->|No eligible winner| N[Abstain and report]
  R --> X[Offline replay or composition]
  R --> H[Separate assessment command]
```

The original `demo` enumerates degree 0–2 integer polynomials. The research commands `discover` and `compare` use a larger grammar in [symbolic.py](../src/logos/symbolic.py). They form sums of up to three different basis terms drawn from 1, x, x², x³, 1/(1+x²), exp(x), log(1+x²) and sine and cosine at frequencies 1 through 5. Up to eight explicit unary skills may extend the bank.

The residual-guided mode selects an extension by the absolute inner product of the current training residual and a unit-normalized column. It falls back to the ordered queue when extensions are exhausted. Development scores determine eligibility and final ranking. Among eligible programs the controller prefers lower complexity, then smaller development error. With no eligible candidate the controller reports the lowest development error and abstains from promotion.

[Fitting](../src/logos/fitting.py) uses NumPy least squares, bounded SciPy solves when weights exceed ±16 and optional refinement of a single frequency within ±0.5 of its initial integer. Rank-deficient fits are rejected. [Diagnostics](../src/logos/diagnostics.py) report signed training residuals separately from numerical fingerprints.

[The registry](../src/logos/registry.py) stores canonical trees. Identical expression hashes reuse the first manifest. Save a separate run report for each experiment to retain its evidence. A skill call expands the stored expression before evaluation. No arbitrary code or external model is required for replay. Time checks occur between proposals in the same process.

The public fixtures score a frozen candidate on interpolation and extrapolation samples. For independent work, use `--data TRAIN DEV` and run `assess` on a separately held input after freezing the skill. See [experiment instructions](../experiments/README.md).

The read-only [template miner](decisions/003-skill-templates.md) loads two to eight selected skills through the registry. It groups programs by masking one numeric leaf at a time. Only the fully bound tree passes through the expression parser. With explicit template sources, the discovery loop fits the slot on training data before trying ordinary basis proposals. A bounded SciPy solve starts at the median source value. Every objective call rebuilds and validates the expression, including expanded composition. Local fitting can miss alternate optima. Only the ordinary gate may accept a candidate.

The [transfer runner](../src/logos/transfer.py) adds optional exact replay and composition. It precomputes ordinary basis columns and candidate order even if memory succeeds. It stops at the first accepted proposal. The standard CLI still ranks the entire budget. Cumulative diagnostics separate proposal counts, optimizer work and elapsed time. Scalar assessment occurs outside the search timer.

[Logos E](decisions/005-selective-retrieval.md) calls the training-only
router before basis preparation. Its trace includes probe discrepancies
and costs under diagnostics.routing. The [read-only studio](visualization.md)
loads saved public schema 1 and 2 runs independently of the search process.

The locked benchmark passes development examples to a separate worker and
freezes its candidate output before the evaluator reads assessment labels.
Studio reads the redacted schema 3 report. See [Decision 006](decisions/006-locked-transfer.md).

The [external-baseline pilot](decisions/021-external-baseline-pilot.md)
uses trusted persistent fitters with one compute thread each and a
supervising process that enforces per-task wall deadlines. Fit requests
carry training and development examples only. The scorer reads locked
labels after all candidates are frozen. Symbolic replay parses a bounded
JSON AST. Network replay evaluates a fixed two-layer tanh architecture
from serialized numeric parameters. Both paths can run without
training-framework imports in a fresh Python process.

[Decision 022](decisions/022-replay-footprint.md) reuses the bounded
AST parser and evaluator for symbolic deployment, with hashing loaded
on content-hash access and binary weight decoders loaded on MLP
replay. The staged bundle inventory is verified across the actual
frozen workload.

The noise-aware router shares the original training probes and preserves
strict replay. If the strict screen finds no match, it may select the
fitted route with the smallest centered residual RMSE. The threshold is
frozen on a separate development suite before the locked worker runs.

The estimated-noise router computes unit-norm local contrasts from
training observations before applying the centered-residual screen.
It records its estimate, usable contrast count and elapsed time with
the ordinary routing diagnostics. See [Decision 009](decisions/009-estimated-noise-routing.md).

The [robust fitting protocol](decisions/011-robust-fitting.md) uses bounded soft L1 fitting while retaining the full RMSE gates.

[Template-only robustness](decisions/012-template-only-robustness.md) limits soft L1 to stored templates and compositions. The fallback basis fitter uses the original bounded least-squares path.

[Ranked memory routing](decisions/013-ranked-memory-budget.md) queues strict matches in source order and sorts other eligible fitted routes by training residual spread. The bounded queue runs before the least-squares basis fallback.

[Decision 014](decisions/014-ambiguous-memory.md) adds verified affine neighbors as replay and composition inputs while keeping the original template miner scope.

[Decision 015](decisions/015-adaptive-memory-cap.md) allows a bounded ranked queue to shrink or grow relative to cap two using only training probe scores.

The [online curriculum protocol](decisions/016-online-memory-pilot.md) starts each policy with an empty library and logs bounded promotion, eviction and mining. The evaluator receives candidate outputs and snapshots after the development-only worker finishes.

[Decision 017](decisions/017-soft-l1-screen.md) adds an optional median-centered Soft L1 eligibility score while retaining ordinary centered RMSE for rank and gap.
