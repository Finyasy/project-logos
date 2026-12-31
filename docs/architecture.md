# Implemented architecture: v0.0.1

```mermaid
flowchart LR
  A[Public seeded task] --> S[Train and development samples]
  S --> P[Bounded candidate enumerator]
  P --> D[Restricted AST interpreter]
  D --> E[Trusted RMSE evaluator]
  E --> P
  E --> G{Quality gate passed?}
  G -->|Yes| R[Content-addressed skill registry]
  G -->|No| N[Abstain; report failure]
  R --> X[Offline execution]
  R --> H[Separate unseen-sample evaluation]
```

The only learnable representation currently explored is a bounded polynomial expression in one variable, with integer coefficients. Enumeration proposes increasingly complex degree-0, degree-1, and degree-2 expressions. The candidate is selected using development RMSE with a deterministic complexity/hash tie-break. Training RMSE and development RMSE must both meet a strict quality threshold before promotion; the test split is not passed to the search API. The demo does not tune on test outcomes.

Expressions are JSON tree values parsed by trusted code. Only constants, the variable x, and bounded arithmetic operations are accepted. The registry validates stored expression hashes and replays accepted programs using that interpreter. It is an integrity and reproducibility mechanism, not a security sandbox for arbitrary code.

The project uses a single Python orchestrator and no generative model. The future design adds a provider-agnostic proposer, additional search strategies, typed domains, stronger verification, independent hidden suites and compositional memory. See [research specification](research_spec.md) for hypotheses and future architecture.
