# Selective retrieval kept coverage and reduced search time

[Decision 005](decisions/005-selective-retrieval.md) · [Prior pilot](transfer_results.md) · [Research Studio](visualization.md)

The five policies ran on the same 100 public targets each. We rotated the
order over 20 seeds. A solve required RMSE at most 1e-8 on all four splits.
All 180 failures exhausted the 20-proposal budget. None timed out.

| Policy | Solved | Full proposals | Nonlinear calls | Search total | Mean including setup |
|---|---:|---:|---:|---:|---:|
| A · Scratch | 60 | 1,583 | 0 | 525 ms | 5.25 ms |
| B · Replay | 40 | 1,340 | 0 | 445 ms | 63.73 ms |
| C · Fit | 60 | 960 | 1,157 | 523 ms | 64.52 ms |
| D · Compose | 80 | 740 | 4,922 | 1,221 ms | 71.50 ms |
| E · Selective | 80 | 480 | 488 | 374 ms | 63.03 ms |

E spent 18.20 ms screening 680 partial candidates with 5,440 point
predictions. This is included in search time and excluded from the full
proposal and optimizer counts. E made 20 replay, 20 direct template,
20 composition and 40 scratch decisions. The frozen library took 5.928 s
to acquire and 0.103 ms to mine. Each memory policy bears the acquisition
cost independently. C through E also pay for mining.

## Family results

Each cell gives solves out of 20 and median search milliseconds across
all 20 instances, including abstentions. The dashboard's time chart uses
means instead to make the setup cost additive.

| Family | A | B | C | D | E |
|---|---:|---:|---:|---:|---:|
| Recall | 20 · 5.68 | 20 · 1.58 | 20 · 1.87 | 20 · 1.84 | 20 · 1.44 |
| Offset | 20 · 5.86 | 0 · 5.49 | 20 · 3.14 | 20 · 3.08 | 20 · 3.15 |
| Composition | 0 · 6.27 | 0 · 5.83 | 0 · 7.98 | 20 · 15.76 | 20 · 4.51 |
| Periodic | 20 · 1.67 | 20 · 2.13 | 20 · 3.96 | 20 · 17.80 | 20 · 1.97 |
| Absolute value | 0 · 6.39 | 0 · 6.04 | 0 · 7.97 | 0 · 20.44 | 0 · 6.65 |

The strongest saving came from skipping unnecessary nonlinear fits.
E still paid for screening on periodic tasks where scratch search already
solved the target on its first attempt. The 69% reduction versus D concerns
target search only. The library did not pay for itself versus A over this
stream, although A solved fewer instances.

This is one local timing run on a familiar, noiseless curriculum. The router
is a fixed rule designed around additive offsets. Its test on the same public
families does not demonstrate learned strategy selection. Next compare
policies on independently generated non-additive and noisy tasks, including
false matches and cases where a template is helpful despite nonconstant
residuals. Freeze any noise-specific gates before collecting those results.
