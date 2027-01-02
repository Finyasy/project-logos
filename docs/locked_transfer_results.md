# Noise exposed a limit of selective retrieval

[Protocol](decisions/006-locked-transfer.md) · [Research Studio](visualization.md)

The local locked benchmark ran 480 searches across 96 tasks and five
frozen policies. Each row uses the same task instances and paired clean
and noisy inputs. The timings come from one run.

| Policy | Clean solved / 48 | Noisy solved / 48 | Total / 96 | Search time |
|---|---:|---:|---:|---:|
| A · Scratch | 24 | 23 | 47 | 548 ms |
| B · Replay | 0 | 0 | 0 | 518 ms |
| C · Fit | 12 | 12 | 24 | 592 ms |
| D · Compose | 24 | 24 | 48 | 1,294 ms |
| E · Selective | 36 | 23 | 59 | 506 ms |

Search time includes routing and excludes the 5.58 seconds spent acquiring
the library. The Studio can include amortized setup. A and E each accepted
one additional candidate on development that failed held-out assessment.
B accepted one on development and it also failed assessment.

## Where the policies diverged

Each cell shows clean and noisy solves, respectively, out of 12 each.

| Family | A | B | C | D | E |
|---|---:|---:|---:|---:|---:|
| Offset | 12 / 11 | 0 / 0 | 12 / 12 | 12 / 12 | 12 / 11 |
| Composition | 0 / 0 | 0 / 0 | 0 / 0 | 12 / 12 | 12 / 0 |
| Scaling | 12 / 12 | 0 / 0 | 0 / 0 | 0 / 0 | 12 / 12 |
| Product | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |

E bypassed memory on all 48 noisy tasks, where its coverage exactly
matched scratch search. Its fixed 1e-8 screen rejects residuals affected
by Gaussian noise. With clean observations, E kept D's composition
coverage and preserved the scratch search budget on scaling tasks.
All policies failed on the product family. This comparison isolates the
behavior of the frozen router on these generators. A noise-aware router
would require a fresh development suite and a separate locked run.
