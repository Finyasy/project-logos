# Implementation status

**v0.1.0** is a research pilot. The [measured results](decisions/002-discovery-pilot.md) cover the public synthetic suite.

| Area | Implemented | Open work |
|---|---|---|
| Execution | Bounded JSON arithmetic, unary functions, domain checks, offline replay | Worker isolation and enforced deadlines |
| Studio | Streamlit and Plotly comparison, routing probes, trial inspector, CSV export | Indexed run history |
| Search | Legacy integer enumerator, sparse ordered, shuffled and residual-guided proposals, [selective retrieval](selective_results.md) | General tree search and learned proposals |
| Estimation | Linear and bounded least squares, single-frequency refinement | Autodiff comparison and more nonlinear parameters |
| Diagnostics | First-success timing, cumulative optimizer and ranking counters, all-trial JSON report, signed training residuals, advisory fingerprints | Equivalence rewriting and a full MDL code |
| Baselines | Mean, linear, quadratic, optional PyTorch and PySR adapters | Matched-cost independent benchmark |
| Memory | Hashed JSON files, explicit skill injection, bounded composition, exact subtree mining, automatic fitting and [transfer pilot](transfer_results.md), [single-parameter templates](decisions/003-skill-templates.md) | Typed multi-input calls, SQLite, multi-parameter fitting and locked transfer study |
| Validation | Public partitions, separate CSV fitting and frozen-skill scoring | Independent locked suite with private generators |

The optional PyTorch and PySR comparisons require separate dependencies. The published pilot dataset excludes both. The project uses no LLM calls and accepts no arbitrary Python programs.

[Original research proposal](https://github.com/Finyasy/project-logos/blob/3e3f418554ce76856c8424982dace97e1114c605/docs/research_spec.md) · [Current specification](research_spec.md) · [Roadmap](roadmap.md)

The [locked transfer benchmark](locked_transfer_results.md) uses a sealed
local suite, separate assessment, and paired clean and noisy targets.
Independent custody remains future work.

[Noise-aware E](noise_aware_results.md) adds a development-tuned residual
spread threshold. The Studio retains the original E as a separate arm.

The [frozen noise sweep](noise_sweep_results.md) studies the same policies across five observation conditions and three new structure families.

[Estimated-noise E](estimated_noise_results.md) uses a training-only residual contrast and a multiplier frozen on a separate development suite.

The [noise stress suite](noise_stress_results.md) compares the frozen policies under outliers, heavy tails and x-dependent variance.

The [robust fitting study](robust_stress_results.md) measures bounded soft L1 fitting against the current least-squares variant.

The [template-only study](template_robust_results.md) keeps basis and replay free of robust optimization and compares four policies in Studio.

The [ranked memory study](ranked_memory_results.md) compares caps from one to four and records eligibility and actual attempts.

The [ambiguous memory study](ambiguous_memory_results.md) compares ranked E, current E and D with a shared library of nearby affine skills.

The [adaptive memory cap study](adaptive_memory_results.md) compares a training-only score-gap queue with fixed cap two under matched budgets.

The [online memory pilot](online_memory_results.md) grows bounded libraries from development-accepted expressions and grades frozen snapshots outside the worker. Studio compares cumulative solves and cost across paired streams.

The [Soft L1 screen comparison](soft_l1_screen_results.md) separates eligibility from ranking and measures forced-route usefulness on development data only.

[Decision 019](product_structure_results.md) adds a diagnostic product proposal family using the existing bounded interpreter and fitter. It examines representation and frequency search separately.

[Decision 020](offgrid_product_results.md) compares one bounded refinement window with exact-frequency, integer-grid and refined sparse controls on a fresh off-grid suite.

[Decision 021](external_baseline_results.md) completes the three-arm
CPU pilot with a development-calibrated deadline, fresh locked
extrapolation, and verified offline replay measurements. Studio shows
quality, deployment sizes and the calibration sweep.

[Decision 022](replay_footprint_results.md) defers inference-unused
imports from symbolic replay and verifies the reduced deployment
footprint against the frozen Decision 021 models.

[Decision 023](offgrid_pysr_results.md) compares the fixed product
skeleton with general-grammar PySR on a fresh locked off-grid suite
under a shared, development-calibrated CPU wall deadline.

[Decision 024](shared_product_pysr_results.md) gives both arms the
same product skeleton and bracket, then compares profiled least
squares with the PySR backend’s native constant optimizer.

[Decision 025](product_bracket_ablation_results.md) compares refining
one and two training-ranked product brackets for both optimizers under
a common CPU deadline on a fresh lock.

[Decision 026](adaptive_product_brackets_results.md) adds a
development-tuned cap-two expansion rule and compares it with
single and always-top-two refinement on a fresh lock.
