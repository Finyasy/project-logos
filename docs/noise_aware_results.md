# Noise-aware routing recovered 19 additional noisy tasks

[Protocol](decisions/007-noise-aware-routing.md) · [Previous locked run](locked_transfer_results.md) · [Studio](visualization.md)

The separate development suite contained 48 tasks. Thresholds of 0.070,
0.095 and 0.120 each solved 34 and required the same number of nonlinear
calls and proposals. The predeclared tie-break chose 0.070. A threshold
of 0.045 solved 30. Timing did not affect selection.

## Fresh locked results

The comparison ran 768 searches, 128 per policy. Search time includes
routing. The common frozen library took 5.44 seconds to acquire and is
charged to each memory policy in the amortized Studio view.

| Policy | Clean / 64 | Noisy / 64 | Total / 128 | Full proposals | Nonlinear calls | Search time |
|---|---:|---:|---:|---:|---:|---:|
| A · Scratch | 32 | 25 | 57 | 2,434 | 0 | 717 ms |
| B · Replay | 0 | 0 | 0 | 2,482 | 0 | 694 ms |
| C · Fit | 16 | 16 | 32 | 1,940 | 1,519 | 788 ms |
| D · Compose | 32 | 32 | 64 | 1,464 | 7,347 | 1,756 ms |
| Original E | 48 | 25 | 73 | 1,839 | 322 | 712 ms |
| E · Noise-aware | 48 | 44 | 92 | 1,402 | 634 | 644 ms |

Each cell below is clean / noisy solves out of 16 per condition.

| Family | A | B | C | D | Original E | Noise-aware E |
|---|---:|---:|---:|---:|---:|---:|
| Offset | 16 / 10 | 0 / 0 | 16 / 16 | 16 / 16 | 16 / 10 | 16 / 16 |
| Composition | 0 / 0 | 0 / 0 | 0 / 0 | 16 / 16 | 16 / 0 | 16 / 13 |
| Scaling | 16 / 15 | 0 / 0 | 0 / 0 | 0 / 0 | 16 / 15 | 16 / 15 |
| Product | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |

Noise-aware E selected 15 direct fits and 13 compositions on noisy tasks.
It routed the remaining 36 to scratch, including all noisy scaling and
product tasks. Original E sent all noisy tasks to scratch. The new method
retained the clean coverage of original E and lowered overall local
search time despite doing more nonlinear fits. D retained higher noisy
composition coverage. The higher tolerance is evaluated here at one
Gaussian noise level and within the same generator families used for
development. Library acquisition still dominates total time.

There were 341 development acceptances and 318 held-out successes.
All 427 development abstentions exhausted the proposal budget. No
search reached the wall-clock limit.
