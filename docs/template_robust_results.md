# Template-only robust fitting matched current E's solved set

[Protocol](decisions/012-template-only-robustness.md) · [Prior robust study](robust_stress_results.md) · [Studio](visualization.md)

All three scale factors solved 130 of 210 tasks on the separate
development suite. Factors 0.5, 1.0 and 2.0 used 1,606, 1,523 and
1,472 nonlinear residual calls, respectively. The predeclared
tie-break selected 2.0. All-fit robust E retained its earlier factor
of 1.0.

## Fresh locked comparison

Each policy ran on the same 560 task instances. Each condition
below contains 80 instances.

| Condition | D · Compose | Current E | All-fit robust E | Template-only robust E |
|---|---:|---:|---:|---:|
| Clean | 52 | 52 | 52 | 52 |
| Outliers · σ 0.06 | 48 | 45 | 45 | 45 |
| Outliers · σ 0.24 | 51 | 46 | 43 | 46 |
| Heavy tails · σ 0.06 | 52 | 52 | 48 | 52 |
| Heavy tails · σ 0.24 | 51 | 50 | 49 | 50 |
| x-dependent · σ 0.06 | 49 | 48 | 46 | 48 |
| x-dependent · σ 0.24 | 51 | 49 | 47 | 49 |
| **Total / 560** | **354** | **342** | **330** | **342** |

Template-only E and current E solved the exact same instances.
Against all-fit robust E, template-only E gained 16 solves and
lost four. It restored the cubic-factor count to 20 from eight
and phase shifts to 108 from 105. All-fit E solved three more
offsets in aggregate. D solved every task both current E and
template-only E solved, plus 12 others.

## Cost and gate outcomes

| Policy | Development accepts | Held-out solves | Nonlinear calls | Search time |
|---|---:|---:|---:|---:|
| D · Compose | 461 | 354 | 32,434 | 7.62 s |
| Current E | 455 | 342 | 2,727 | 2.19 s |
| All-fit robust E | 438 | 330 | 24,870 | 4.09 s |
| Template-only robust E | 455 | 342 | 3,797 | 2.40 s |

Trial-level accounting confirms zero robust objective calls in
template-only E's basis and replay proposals. Of its total
nonlinear calls, 3,473 used soft L1 for templates or compositions.
Search time includes routing and fitting and excludes the 5.49 s
shared source acquisition. All 431 development abstentions exhausted
the proposal budget. No run timed out.

The template-only policy avoided the basis regressions in the
all-fit variant. On this locked task mix, current E delivered the
same coverage with lower observed search time. The two robust
policies use separately selected scale factors, so comparing them
measures the complete policies as configured.
