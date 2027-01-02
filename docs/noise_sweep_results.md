# Frozen noise-aware E helped familiar compositions at lower noise

[Protocol](decisions/008-noise-sweep.md) · [Prior comparison](noise_aware_results.md) · [Studio](visualization.md)

The fresh local lock scored 1,800 searches on 60 parameter draws across
five paired observation conditions. All policies kept their prior
settings. Noise-aware E used 0.070 throughout. The table shows solved
tasks out of 60 at each level. Search time is the total across all 300
tasks per policy and includes routing. Library acquisition took 5.42
seconds and is excluded from that column.

| Policy | Clean | σ 0.02 | σ 0.06 | σ 0.12 | σ 0.24 | Total / 300 | Search |
|---|---:|---:|---:|---:|---:|---:|---:|
| A · Scratch | 28 | 27 | 27 | 24 | 15 | 121 | 1.22 s |
| B · Replay | 16 | 15 | 15 | 16 | 15 | 77 | 1.20 s |
| C · Fit | 28 | 27 | 27 | 28 | 29 | 139 | 1.52 s |
| D · Compose | 40 | 39 | 39 | 40 | 41 | 199 | 3.91 s |
| Original E | 40 | 27 | 27 | 24 | 15 | 133 | 1.21 s |
| Noise-aware E | 40 | 39 | 36 | 25 | 15 | 155 | 1.19 s |

## Where coverage changed

Noise-aware E gained 22 solves over original E. Every gain came from
the familiar composition control. At σ 0.02, σ 0.06, σ 0.12 and σ 0.24,
it solved 12, 9, 1 and 0 of 12 compositions, respectively. D solved all
12 at every level. At σ 0.24 noise-aware E routed all 60 tasks to scratch.
The two E policies had the same coverage as scratch at that level.

Across the three unseen families, A, B and both E variants each solved
77 of 180. C and D solved 79 of 180. All six solved every phase-shift
instance at the predeclared thresholds. Cubic-factor coverage was 17
of 60 in every arm. The rational quartic had two solves in each of C
and D at σ 0.24, where the absolute error tolerance was widest. All
other attempts on that family failed locked assessment or abstained.

## Costs and interpretation

Noise-aware E used 716 nonlinear residual calls, original E used 242,
and D used 17,965. The two E timings differ by about 24 ms in one local
run. Library setup dominates both. The 1,227 development acceptances
produced 824 assessment successes. The other 573 searches exhausted
their proposal budget and none timed out. Look at held-out errors in
Studio alongside gating outcomes. The gates widen with noise and
success at one level uses a different error tolerance from success at
another level.

This sweep shows that the fixed router salvaged some known
compositions under modest noise. It produced zero additional solves on
the three unseen non-additive generators. Each family had only 12
parameter draws, with five paired observation conditions per draw.
