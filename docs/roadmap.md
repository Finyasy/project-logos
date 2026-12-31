# Research roadmap

## v0.1.0 · Public discovery pilot

- [x] Record first success, full search cost, termination and abstention separately.
- [x] Compare fixed and shuffled orders across all 1,331 bounded integer polynomial tasks.
- [x] Add a known-basis regression control and three sparse search strategies.
- [x] Implement training residual feedback, bounded fitting, advisory signatures and complexity weights.
- [x] Persist accepted expressions, inject saved skills and compose unary functions.
- [x] Add optional PyTorch and PySR comparison commands and separate CSV scoring.

Read the [protocol](decisions/001-symbolic-search.md) and [pilot report](decisions/002-discovery-pilot.md).

## Next experiments

- [ ] Lock task families and generators outside the search workspace. Evaluate noisy, shifted and unfamiliar structures.
- [ ] Compare the same candidate archive under complexity penalties 0, 1 and 3. Measure full deployment size and latency.
- [ ] Compare finite-difference fitting with automatic differentiation on identical starts and budgets.
- [ ] Measure redundancy before introducing bounded equality saturation.
- [ ] Compare training residual feedback with scalar feedback for a frozen proposer.
- [ ] Test skill transfer and forgetting with explicit calls, exact subtree reuse and anti-unification.

The [research specification](research_spec.md) describes the subsequent policy discovery, compression and multi-agent experiments.
