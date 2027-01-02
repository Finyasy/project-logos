# A second ranked route recovered 18 ambiguous compositions

[Protocol](decisions/014-ambiguous-memory.md) · [Studio](visualization.md)

The three policies shared eight verified source skills and one template
mined from the original library. Composition tasks used narrow first
probes and wide fitting and assessment domains. The four other task
families retained their ordinary sampling.

## Separate cap tuning

The frozen screen admitted multiple routes on 39 of 210 development
tasks. The tie-break selected two from the caps with the highest solves.

| Cap | Solved / 210 | Nonlinear calls | Full proposals | Later-route solves |
|---|---:|---:|---:|---:|
| 1 | 123 | 1,405 | 989 | 0 |
| 2 | 129 | 1,566 | 913 | 6 |
| 3 | 129 | 1,612 | 913 | 6 |
| 4 | 129 | 1,656 | 913 | 6 |

## Fresh locked comparison

Each policy ran on 560 instances. Each noise condition below contains
80 instances, paired across the three arms.

| Condition | D · Compose | Current E | Ranked E |
|---|---:|---:|---:|
| Clean | 52 | 52 | 52 |
| Outliers · σ 0.06 | 51 | 46 | 48 |
| Outliers · σ 0.24 | 51 | 37 | 40 |
| Heavy tails · σ 0.06 | 50 | 41 | 46 |
| Heavy tails · σ 0.24 | 51 | 38 | 39 |
| x-dependent · σ 0.06 | 49 | 48 | 49 |
| x-dependent · σ 0.24 | 50 | 41 | 47 |
| **Total / 560** | **354** | **303** | **321** |

For the ambiguous composition family, D solved **111/112**, current
E solved **68/112**, and ranked E solved **86/112**. Ranked E retained
every solve from current E and gained 18 composition solves. It
encountered multiple eligible routes on 102 composition instances,
tried a second route on 34, and solved 18 on that second attempt.
The other four families had identical solved sets for both E policies.

| Policy | Development accepts | Held-out solves | Nonlinear calls | Search time |
|---|---:|---:|---:|---:|
| D · Compose | 463 | 354 | 55,852 | 13.02 s |
| Current E | 438 | 303 | 2,632 | 2.52 s |
| Ranked E | 450 | 321 | 4,173 | 2.76 s |

Search includes probing and fitting and excludes 5.57 s of shared
source acquisition. All 329 development abstentions exhausted the
proposal budget. None timed out. The enlarged library also uses
more of D's proposal budget before its basis fallback.

The development comparison varied K while keeping template-only soft
L1 fixed. The locked comparison measures the complete policies:
ranked E also retains template-only soft L1 while current E fits
with least squares. The paired development gains isolate the cap on
this ambiguity design. The locked result applies to the tested
overlapping library and probe distribution.
