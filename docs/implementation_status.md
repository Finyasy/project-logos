# Implementation status

**Current version:** 0.0.1 (research bootstrap, implemented, not a completed benchmark study).

| Component | Status |
|---|---|
| Public project documentation and vector brand | Implemented |
| Python package and CLI | Implemented |
| Restricted AST, bounded constants, input and tree limits | Implemented for scalar polynomials |
| Seeded synthetic tutorial with train/dev/test separation | Implemented; public fixture, not a locked suite |
| Candidate generation & evaluation | Enumerates bounded integer polynomial forms only |
| Offline skill persistence and replay | Implemented for accepted JSON expressions |
| Complex DSL, optimized continuous constants, random/evolutionary search | Planned |
| LLM proposer, PySR/MLP baselines, grid-world, RL | Planned |
| Compositional skill memory, transfer and compression experiments | Planned |
| Isolated arbitrary code execution, multi-agent orchestration | Not enabled |

The implementation is a minimal educational pilot. It has not established the research hypotheses. Its test samples are held out from the search function but reproducible and visible in source. Tests and examples verify correctness against the fixture; they are not statistically significant research results. The proposed architecture in the research specification is intentionally larger than the current package.

## Research protocols

[Decision 001](decisions/001-symbolic-search.md) includes a reproducible budget diagnostic for this release. Its proposals for numerical fitting, residual feedback, grammar expansion and abstraction mining are future experiments.
