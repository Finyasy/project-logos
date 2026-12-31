# Implementation status

**v0.1.0** is a research pilot. The [measured results](decisions/002-discovery-pilot.md) cover the public synthetic suite.

| Area | Implemented | Open work |
|---|---|---|
| Execution | Bounded JSON arithmetic, unary functions, domain checks, offline replay | Worker isolation and enforced deadlines |
| Search | Legacy integer enumerator, sparse ordered, shuffled and residual-guided proposals | General tree search and learned proposals |
| Estimation | Linear and bounded least squares, single-frequency refinement | Autodiff comparison and more nonlinear parameters |
| Diagnostics | First success, all-trial JSON report, signed training residuals, advisory fingerprints | Equivalence rewriting and a full MDL code |
| Baselines | Mean, linear, quadratic, optional PyTorch and PySR adapters | Matched-cost independent benchmark |
| Memory | Hashed JSON files, explicit skill injection, bounded composition, exact subtree mining | Typed multi-input calls, SQLite, anti-unification and transfer study |
| Validation | Public partitions, separate CSV fitting and frozen-skill scoring | Independent locked suite with private generators |

The optional PyTorch and PySR comparisons require separate dependencies. The published pilot dataset excludes both. The project uses no LLM calls and accepts no arbitrary Python programs.

[Original research proposal](https://github.com/Finyasy/project-logos/blob/3e3f418554ce76856c8424982dace97e1114c605/docs/research_spec.md) · [Current specification](research_spec.md) · [Roadmap](roadmap.md)
