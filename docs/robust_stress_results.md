# Robust fitting gained offsets and lost cubic-factor solves

[Protocol](decisions/011-robust-fitting.md) · [Prior stress run](noise_stress_results.md) · [Studio](visualization.md)

On the separate development suite, soft L1 scale factors 0.5, 1.0 and
2.0 solved 135, 137 and 136 of 210 tasks, respectively. The predeclared
rule selected 1.0 before the locked run. This sets the loss scale to the
training noise estimate when robust fitting activates.

## Fresh locked comparison

The three policies ran 1,680 searches on 560 shared instances. Each cell
counts held-out solves out of 80 for its condition.

| Condition | D · Compose | Current E | Robust E |
|---|---:|---:|---:|
| Clean | 53 | 53 | 53 |
| Outliers · σ 0.06 | 50 | 48 | 46 |
| Outliers · σ 0.24 | 54 | 46 | 43 |
| Heavy tails · σ 0.06 | 49 | 48 | 43 |
| Heavy tails · σ 0.24 | 54 | 50 | 48 |
| x-dependent · σ 0.06 | 50 | 50 | 48 |
| x-dependent · σ 0.24 | 54 | 50 | 50 |
| **Total / 560** | **364** | **345** | **331** |

Robust E recovered six previously missed offsets and lost twenty
cubic-factor solves that current E found. Of those twenty losses,
ten exhausted the proposal budget and ten accepted a candidate that
failed held-out assessment. Clean coverage stayed identical, and
all clean tasks used ordinary fitting. Robust fitting activated on
the 480 noisy tasks.

## Cost and gate outcomes

| Policy | Development accepts | Held-out solves | Nonlinear residual calls | Search time |
|---|---:|---:|---:|---:|
| D · Compose | 483 | 364 | 32,812 | 7.65 s |
| Current E | 474 | 345 | 2,650 | 2.12 s |
| Robust E | 453 | 331 | 22,536 | 3.85 s |

Search time includes fitting and routing and excludes the 5.44 s common
library acquisition. Robust objective calls account for 22,212 of robust
E's nonlinear calls. All 270 development abstentions exhausted their
proposal budget. None hit the wall limit.

The robust objective changes the fitted coefficients and can change
later residual-guided proposals. This comparison measures that combined
effect with the first-eligible rule and ordinary RMSE gates intact.
The locked results favor current E over this all-fit robust variant
for this task mix.
