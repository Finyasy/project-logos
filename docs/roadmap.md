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
- [x] Extract [single-parameter templates](decisions/003-skill-templates.md) from selected saved programs.
- [ ] Test skill transfer and forgetting with explicit calls, exact subtree reuse and anti-unification.

The [research specification](research_spec.md) describes the subsequent policy discovery, compression and multi-agent experiments.

## Transfer pilot

[Decision 004](decisions/004-transfer.md) defines the four memory conditions, compute accounting and negative controls for H3 and H4.

- [x] Run the [public transfer comparison](transfer_results.md) with compute accounting and automatic fitting.
- [ ] Compare selective retrieval with the four fixed policies on unfamiliar families.
- [ ] Measure forgetting across changing library snapshots.

See the [visualization plan](visualization.md) for the offline report and future workbench.

## Selective retrieval

[Decision 005](decisions/005-selective-retrieval.md) defines Logos E and its five-arm evaluation before implementation.

- [x] Compare E on the original public curriculum and inspect the [five-arm results](selective_results.md) in [Studio](visualization.md).

## Locked transfer benchmark

[Decision 006](decisions/006-locked-transfer.md) fixes the clean and noisy
task design and assessment procedure before the A–E benchmark.

## Noise-aware selective retrieval

[Decision 007](decisions/007-noise-aware-routing.md) defines separate tuning and fresh locked evaluation of the noise-aware screen.

- [x] Tune and compare the [noise-aware router](noise_aware_results.md) with original E and A–D.

## Frozen noise sweep

[Decision 008](decisions/008-noise-sweep.md) fixes the noise levels, unseen generators and scoring before the locked evaluation.

- [x] Run the [frozen noise sweep](noise_sweep_results.md) and expose paired conditions in Studio.

## Estimated-noise routing

[Decision 009](decisions/009-estimated-noise-routing.md) fixes the training-only estimator, tuning grid and fresh comparison.

- [x] Tune and test the [estimated-noise router](estimated_noise_results.md) on a fresh locked suite.

## Noise stress test

[Decision 010](decisions/010-noise-stress.md) freezes the outlier, heavy-tail and x-dependent noise comparison.

- [x] Run the [frozen noise stress test](noise_stress_results.md) and publish the redacted comparison in Studio.

## Robust fitting

[Decision 011](decisions/011-robust-fitting.md) fixes the soft L1 fitting rule, separate tuning grid and stress comparison.

- [x] Tune and evaluate [robust fitting](robust_stress_results.md) on a separate development suite and a fresh locked stress suite.

## Template-only robust fitting

[Decision 012](decisions/012-template-only-robustness.md) isolates robust fitting to stored templates and fixes the four-arm evaluation.

- [x] Tune and compare [template-only robust fitting](template_robust_results.md) on a fresh locked suite.

## Ranked memory budget

[Decision 013](decisions/013-ranked-memory-budget.md) fixes the ranking, tuning rule and three-arm locked comparison.

- [x] Tune and evaluate [ranked memory routing](ranked_memory_results.md) on a fresh locked stress suite.

## Ambiguous memory stress test

[Decision 014](decisions/014-ambiguous-memory.md) specifies overlapping memory routes and the frozen comparison.

- [x] Run the [ambiguous memory comparison](ambiguous_memory_results.md) and expose eligible, queued and attempted routes in Studio.

## Adaptive memory cap

[Decision 015](decisions/015-adaptive-memory-cap.md) defines the score-gap rule, separate tuning and four-policy comparison.

- [x] Tune and compare the [adaptive memory cap](adaptive_memory_results.md) with fixed cap two, current E and D on a fresh locked ambiguity suite.

## Online memory and amortization

The [joint empirical review](roadmap_review.md) ties the next steps to the
completed comparisons. [Decision 016](decisions/016-online-memory-pilot.md)
proposes the first online memory, retention and amortization pilot.

- [x] Compare scratch, online replay and online template reuse on [three paired streams](online_memory_results.md).
- [ ] Measure cumulative coverage and whole-stream cost before defining a break-even horizon.
- [x] Grade replay retention on frozen snapshots.
- [ ] Compare memory capacity and retention across longer and differently ordered streams.

## Soft L1 eligibility screen

[Decision 017](decisions/017-soft-l1-screen.md) defines the separate tuning suite, forced-route control and locked screen comparison.

- [x] Tune the Soft L1 eligibility screen, isolate rejected routes on development data and run the [fresh locked comparison](soft_l1_screen_results.md).

## Original forced-route audit

[Decision 018](decisions/018-original-forced-route-audit.md) defines a retrospective check of the ten originally rejected routes.

- [x] Verify and replay the [ten original rejected routes](original_forced_route_results.md) in isolation.

## Product structure controls · Proposed

The [screen-study review](roadmap_review.md#decision-after-the-screen-experiments)
records the limits of the negative result. The proposed Decision 019
compares a supplied product structure, a frequency search in a fixed
product skeleton, and the existing sparse basis before changing mining
or routing.

[Decision 019](decisions/019-product-structure-controls.md) fixes the three product controls and local lock before implementation.

- [x] Compare the [supplied and hidden-frequency product controls](product_structure_results.md) with the sparse basis on a fresh local lock.

## External baselines and deployable footprint

[Decision 021](decisions/021-external-baseline-pilot.md) specifies the
Adaptive E, CPU PyTorch and PySR comparison. Calibrate wall budgets on
development tasks with all runtimes offline. Validate each frozen
replay path before counting its deployment footprint.

- [x] Run the [locked external-baseline pilot](external_baseline_results.md) and report extrapolation and verified deployment sizes in Studio.

## Off-grid product frequency

[Decision 020](decisions/020-offgrid-product-refinement.md) fixes
the bracket, refinement budget and four-arm comparison.

- [x] Run the [off-grid product comparison](offgrid_product_results.md) with separate accounting for outer proposals and frequency optimization.

## Offline replay footprint

- [x] Run the [Decision 022 audit](replay_footprint_results.md) with frozen artifacts and verified staged dependencies.

## Off-grid product external baseline

- [x] Run the [Decision 023 head-to-head](offgrid_pysr_results.md) under a shared CPU wall limit with the structural prior declared.
- [x] Compare the [same fixed skeleton and initialization](shared_product_pysr_results.md) with native PySR constant optimization on a fresh lock.
- [x] Measure the [solve and compute effects of a second bracket](product_bracket_ablation_results.md) for both fixed-skeleton fitters.
- [x] Tune and lock an [adaptive second-bracket rule](adaptive_product_brackets_results.md) against both fixed policies.
