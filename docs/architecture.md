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
