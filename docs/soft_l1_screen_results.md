# Volume-matched Soft L1 eligibility lost six held-out solves

[Protocol](decisions/017-soft-l1-screen.md) · [Studio](visualization.md)

Both arms used the same verified library, rank score, adaptive gap,
hard queue cap, fitter and gates. Only the eligibility test changed.
The Soft L1 spread was median-centered, with an estimated-noise loss
scale. The reference used ordinary centered RMSE.

## Development tuning and isolated control

The reference admitted 257 routes across 210 development tasks. The
only threshold within 10% of that volume was the 0.75 multiplier,
which admitted 262 and tied the reference on solves. The volume
fallback was unnecessary.

| Screen | Eligible routes | Solves / 210 | Full proposals | Nonlinear calls | Useful rejected routes admitted |
|---|---:|---:|---:|---:|---:|
| Current RMSE | 257 | 125 | 1,144 | 1,639 | 0 |
| Soft L1 · 0.60 | 196 | 121 | 1,218 | 1,374 | 0 |
| Soft L1 · 0.75 | 262 | 125 | 1,142 | 1,669 | 0 |
| Soft L1 · 0.90 | 318 | 127 | 1,109 | 1,821 | 2 |
| Soft L1 · 1.05 | 342 | 127 | 1,096 | 1,943 | 4 |

The forced-route control independently fitted **1,633** routes rejected
by the current screen. Nine passed training and development, and five
solved five distinct tasks when graded in isolation. The selected
setting admitted none of those five. The wider settings admitted some
at higher candidate volume. Admission alone does not ensure a route is
queued or reached. Forced fits incurred 27,852 nonlinear objective
calls and 5.48 s of additional development work. Their cost and results
were kept separate from normal policy runs. No routes were forced on
locked data.

## Fresh locked comparison

| Condition | Current RMSE | Soft L1 · 0.75 |
|---|---:|---:|
| Clean | 49 | 49 |
| Outliers · σ 0.06 | 43 | 43 |
| Outliers · σ 0.24 | 43 | 42 |
| Heavy tails · σ 0.06 | 49 | 49 |
| Heavy tails · σ 0.24 | 48 | 46 |
| x-dependent · σ 0.06 | 48 | 48 |
| x-dependent · σ 0.24 | 51 | 48 |
| **Total / 560** | **331** | **325** |

Soft L1 gained zero paired solves and lost six: three offsets, two
rational quartics and one composition. It admitted 684 routes versus
662. Development acceptances were 435 versus 436, with 110 and 105
subsequent assessment failures, respectively. Search totals were
2.85 s for Soft L1 and 2.83 s for the reference, excluding 5.37 s of
shared library acquisition. Soft L1 used 3,303 full proposals and
4,740 nonlinear objective calls, versus 3,283 and 4,688.

This local experiment changed eligibility with ranking held fixed.
Its matched-volume tuning did not find a benefit for this Soft L1
screen. The forced-route control establishes that some lost routes
can work under the existing fitter. It does not identify a screening
rule that reliably recovers them at comparable compute.
