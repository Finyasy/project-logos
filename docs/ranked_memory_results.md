# The stress suites offered at most one eligible memory route

[Protocol](decisions/013-ranked-memory-budget.md) · [Studio](visualization.md)

Memory caps of 1, 2, 3 and 4 all solved 139 of 210 development tasks.
Each used 789 full proposals and 1,298 nonlinear residual calls. No
development task offered multiple eligible routes. The predeclared
tie-break selected one. This suite therefore did not distinguish
larger caps from one when multiple routes are plausible.

## Fresh locked comparison

The paired comparison covered 560 task instances with three policies.
Each noise condition contains 80 instances. Ranked E queued and tried
one route on 241 tasks and started from basis search on 319. The
screen never admitted a second route, even before applying the cap.

| Condition | D · Compose | Current E | Ranked memory E |
|---|---:|---:|---:|
| Clean | 52 | 52 | 52 |
| Outliers · σ 0.06 | 50 | 46 | 45 |
| Outliers · σ 0.24 | 50 | 45 | 45 |
| Heavy tails · σ 0.06 | 52 | 51 | 51 |
| Heavy tails · σ 0.24 | 49 | 46 | 46 |
| x-dependent · σ 0.06 | 51 | 50 | 50 |
| x-dependent · σ 0.24 | 52 | 52 | 51 |
| **Total / 560** | **356** | **342** | **340** |

| Policy | Development accepts | Held-out solves | Nonlinear calls | Search time |
|---|---:|---:|---:|---:|
| D · Compose | 469 | 356 | 32,639 | 7.42 s |
| Current E | 458 | 342 | 2,674 | 2.09 s |
| Ranked memory E | 457 | 340 | 3,990 | 2.35 s |

Ranked E solved a subset of current E's tasks. The two misses relative
to current E were one offset and one rational quartic. Ranked E kept
the previously tuned template-only soft L1 configuration, while
current E used least squares throughout. The comparison measures the
complete policies and gives no causal estimate of increasing the queue
cap on ambiguous routes. Search time includes full probing and fitting
and excludes the 5.51 s common library acquisition. All 296 development
abstentions exhausted the proposal budget. None timed out.
