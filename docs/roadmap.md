# Roadmap and initial backlog

| Milestone | Deliverable | Status |
|---|---|---|
| Bootstrap | Branding, spec, package, safe offline tutorial, tests | Implemented |
| v0.1 | Richer DSL, numerical constant fitting, locked suite and fair baselines | Next |
| v0.2 | Feedback-guided LLM search, policy discovery and compression experiment | Planned |
| v0.3 | Persistent skill transfer, retention and composition | Planned |
| Stretch | Matched-budget multi-proposer study and meta-search | Planned |

## Immediate engineering tickets

Follow [Decision 001](decisions/001-symbolic-search.md) for the controls and evaluation protocol.

- [ ] Record the first eligible candidate separately from the stop reason and total evaluations.
- [ ] Compare fixed and shuffled enumeration on the finite polynomial census. Add a known-basis least-squares control.

- [ ] Create separate independent evaluator with versioned task templates and private test seeds.
- [ ] Add random search over the same expression grammar and exact matched budgets.
- [ ] Implement linear/polynomial regression baseline and richer numerical search.
- [ ] Add a small MLP baseline and PySR adapter; measure ID/OOD NRMSE and exact deployable size.
- [ ] Add versioned run records and quality/size/latency convergence plots.

Use the twelve-week research roadmap and predeclared evaluation criteria in the [specification](research_spec.md). The v0.0.1 bootstrap is infrastructure and a public proof-of-work; it is not a successful confirmatory study.
