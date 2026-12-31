# 001 · How should Logos search for a function?

**Status** Proposed research protocol for v0.1 through v0.3. Only the public polynomial diagnostic below has been run. The implementation remains v0.0.1.

[Research specification](../research_spec.md) · [Implementation status](../implementation_status.md) · [Roadmap](../roadmap.md)

## Decision in brief

Start with a test of how Logos allocates search effort. On the tutorial, full enumeration succeeds because its grammar includes the answer and its budget covers all candidates. The next experiment should separate three questions.

1. **Representation** — Can the allowed operations and parameter bounds express a solution?
2. **Search** — Does the proposer reach a suitable structure before its budget runs out?
3. **Estimation** — Once a suitable structure is available, can the fitter recover its constants?

These questions require different controls. Use the known generating structure only in a separate diagnostic arm, with free constants fitted from training examples. Keep the generating structure out of discovery prompts and candidate selection. Record ambiguous failures as unresolved.

## Evidence from the current implementation

The public seed-42 diagnostic ran against [the baseline revision](https://github.com/Finyasy/project-logos/tree/3e3f418554ce76856c8424982dace97e1114c605) using Python 3.12. The order comes from the enumeration code. The seed controls the sampled data.

| Candidate limit | Evaluated | Best expression | Development RMSE | Outcome |
|---:|---:|---|---:|---|
| 1,000 | 1,000 | 4x² + 2x + 3 | 1.291 | Abstained at budget |
| 2,000 | 1,331 | 3x² + 2x + 5 | 1.02 × 10⁻¹⁵ | Accepted after enumeration |

The successful expression is candidate **1,267** using one-based indexing. The algorithm visits all 1,331 entries before returning. A report should distinguish when the first eligible candidate appears from how much work the complete run performs.

All 1,331 candidates produced different output triples at x = −1, 0 and 1. For a quadratic $p(x)=ax^2+bx+c$, these three values determine the coefficients exactly in this small integer example.

$$
c=p(0),\qquad b=\frac{p(1)-p(-1)}{2},\qquad a=\frac{p(1)+p(-1)}{2}-c.
$$

This makes the current enumerator a useful negative control for deduplication. There is no duplicate evaluation to remove in this run. The three probes are diagnostic inputs, separate from the training samples. They do not establish equivalence for a richer grammar.

### Reproduce the diagnostic

From the repository root, run this on the baseline revision. The script reads the public fixture and writes no skills.

```bash
PYTHONPATH=src python - <<'PY'
from logos.benchmark import tutorial
from logos.contracts import Budget
from logos.search import candidates, discover

programs = list(candidates())
signatures = {tuple(p.evaluate(x) for x in (-1, 0, 1)) for p in programs}
print("programs, signatures", len(programs), len(signatures))
task = tutorial(42).development
for cap in (1000, 2000):
    result = discover(task, Budget(max_evaluations=cap))
    best = result.best
    assert best is not None
    print(cap, result.evaluated, best.expression.render(), best.dev_rmse,
          result.stop_reason, result.passed_gate)
    if result.passed_gate:
        print("winner position", programs.index(best.expression) + 1)
PY
```

## First experiment · Search order and constant fitting

**Question.** How often does the search miss an expressible solution under a fixed budget, and how much of the cost can a direct coefficient solve eliminate?

- **Control population.** Use every one of the 1,331 bounded integer coefficient triples exactly once as a generating task. Keep the seed-42 example as a smoke test. Use independent input splits and repeat randomized methods with at least three recorded seeds. Keep this finite census separate from a later locked suite of unseen structures.
- **Matched search arms.** Compare the existing enumeration order and seeded sampling without replacement over exactly the same programs. Evaluate prefixes of 100, 500, 1,000 and 1,331 on each permutation. A single trace can provide all four prefix results. Use identical evaluation, domain checks and quality gates.
- **Sanity check.** With one exact acceptable solution per task, no timeout and an order fixed across tasks, a prefix of length B solves exactly B of the 1,331 tasks. At 1,000 this is 75.13%. This is a prediction under those conditions. Report departures and inspect tolerance, timeouts, data or duplicate generation. Show results by degree and coefficient size because the aggregate hides strong ordering effects.
- **Direct-fit control.** Fit the basis [1, x, x²] by least squares on training data, check matrix rank, then round to the nearest allowed integers for the bounded comparison. Also report the unconstrained fit separately. This arm knows the basis. Compare end-to-end cost and quality with search, and keep its structural advantage explicit.
- **Generalization test.** Move next to affine, quadratic, periodic and mixed families. Include out-of-grammar targets and noisy tasks. Freeze the task generator, parameter bounds, splits, thresholds and all analysis choices before the locked run. Only the independent evaluator can see locked labels. Use the existing strict RMSE gate for the noiseless tutorial. Calibrate separate noise-aware thresholds using development tasks before locking the noisy suite.
- **Report.** Record attempted proposals, unique structures, fitted programs, first success, elapsed time, residual calls, failures, abstention, per-family success, interpolation and extrapolation error. Include unsuccessful runs in the denominator. For sampled task families, use paired task-level comparisons with repeated seeds grouped by task. Report the full finite census directly.

## Design decisions for the expanded grammar

### 1. Keep exact and approximate equivalence separate

Use canonical JSON for identical syntax, normalize commutative operand order and preserve parameter sharing. For instance, a repeated parameter and two independent parameters define different model families. Cache fits only when the key also captures the training split, domain, numerical semantics, constraints, optimizer settings, initialization and budget.

Use numeric signatures to group candidates for inspection or scheduling. Never discard a free-parameter structure solely because its initial predictions match another candidate. At a = 0, both $ax$ and $ax^2$ return zero on every possible probe. Fitting them can yield entirely different predictions. Even after fitting, matching on ten probes is empirical evidence. Preserve the input-domain validity mask alongside predictions.

Once the expanded grammar produces measurable redundancy, compare canonical syntax alone against a bounded [e-graph](https://arxiv.org/abs/2004.03082) implementation. Record rewrite rules, assumptions, extraction cost, saturation time, peak memory and node limits. For example, simplifying x/x to 1 loses the exclusion at zero. Real-number distributivity can also change floating-point rounding or trigger an intermediate magnitude limit. Retain original validity checks and revalidate extracted forms. Skip rewrites whose preconditions cannot be justified.

**Test.** Compare with exhaustive evaluation on small grammars. Measure confirmed duplicates, missed eligible programs, total wall time and peak memory. An optimization that loses eligible solutions needs a separate approximate-search label and explicit error accounting.

### 2. Fit constants according to their role

For $a\sin(bx)+cx^2$, fixing b makes a and c linear coefficients. Fit these by a linear solve within each trial of b. Use a bounded solver when the coefficients have box constraints. This isolates a one-dimensional nonlinear problem and provides a useful control against joint fitting.

For genuinely nonlinear parameters, compare [bounded nonlinear least squares](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.least_squares.html) with an optional automatic-differentiation Jacobian on the same structures, starts, data type and parameter bounds. Test a second backend only if the first baseline leaves a measurable bottleneck. Log invalid domains, non-finite gradients, bound hits, rank deficiency and solver termination. A failed fit can leave structure quality unresolved.

Charge all restarts, residual calls, gradient or Jacobian passes and line-search work. Report cold and warmed execution on CPU. Fifty optimizer steps can consume more than fifty function evaluations. Include compilation and framework costs in the comparisons.

### 3. Price fitted constants explicitly

Track a heuristic score alongside error and serialized size.

$$
C_\lambda(P)=N_{\mathrm{AST}}(P)+\lambda k_{\mathrm{free}}(P),
\qquad \lambda\in\{0,1,3\}.
$$

Each leaf already costs one node. With λ = 3, a fitted scalar appearing once costs four units. Count independent fitted parameters once each, including learned values rounded to integers. Count each syntactic reference in the tree. A fixed named constant must belong to the frozen grammar. Track the realized precision and byte cost of fitted values separately.

Compare weights on the same archived candidates. Report sensitivity of selection, noisy-data error, extrapolation and true structure recovery where identifiable. Freeze a selection rule on development data. Reserve the term MDL for experiments that specify how to encode structure, parameter precision and residuals in common units. See [Exhaustive Symbolic Regression](https://arxiv.org/abs/2211.11461).

### 4. Give proposers informative feedback without exposing evaluation data

In a future LLM experiment, compare scalar training loss alone against the same loss plus the three largest absolute training residuals. Use $r=y-\hat y$, break ties by stable sample ID, and include the sampling range. A positive residual means the model underpredicts. Prefer aggregate bins in a noisy-data arm. Suppress raw examples outside the approved synthetic dataset.

Illustrative feedback for a candidate that predicts zero on examples from a square function follows.

```json
{
  "split": "train",
  "residual_definition": "target - prediction",
  "largest_errors": [
    {"x": -2, "prediction": 0, "residual": 4},
    {"x": 2, "prediction": 0, "residual": 4},
    {"x": 1, "prediction": 0, "residual": 1}
  ]
}
```

**Proposer instruction**

> Given the allowed grammar, current expression, remaining budget and training diagnostics, propose one valid JSON expression tree. Use only declared inputs and operations. Return the tree alone.

The trusted controller handles model selection on development validation. Exclude validation examples, locked scores and test labels from the prompt and skill memory. Compare identical model revisions, operator sets, candidate limits and total token caps. Log actual tokens and cost. Test the feedback serializer with sentinel values unique to forbidden splits.

### 5. Learn reusable abstractions in stages

For v0.3, first inject a small, ranked set of compatible skill calls as typed grammar productions. A unary skill accepts an expression argument. Store the stable skill ID, version, input and output types, domain, parameter bindings and dependency hashes. Enforce acyclic dependencies and budgets after expansion. Charge the total footprint of any required library.

Then mine repeated subtrees from accepted development programs. Anti-unification replaces differing parts with typed arguments. For instance, $x^2+1$ and $x^2+4$ suggest a shared function $g(x,c)=x^2+c$. Accept a proposed abstraction only after checking substitution, domain safety and regression tests, then measuring whether reuse offsets definition and call overhead.

This is a [DreamCoder-inspired](https://arxiv.org/abs/2006.08381) library experiment. A learned recognition model and sleep-phase training on generated tasks would be additional experiments. Compare no memory, retrieval only, typed calls, and typed calls plus abstraction mining on unseen combinations. Report success, time to solution, forgetting, expanded execution cost and total library size at matched quality.

## Review criteria

Advance beyond the pilot when the research report can explain a missed solution, reproduce the ranking of the selected program, and distinguish structural advantage from numerical fitting. Keep a negative result if deduplication costs more than it saves or a more elaborate fitter fails to improve recovery.
