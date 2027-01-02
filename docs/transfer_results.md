# Memory improved coverage at a cost

[Protocol](decisions/004-transfer.md) · [Run instructions](../experiments/README.md) · [Visualization plan](visualization.md)

**Public development pilot** · 100 target instances × four arms · 20 proposals
and five seconds per search · seeds 42–61. Every success passed train,
development, interpolation and extrapolation RMSE thresholds of 1e-8.

## Which tasks benefited?

Each cell shows successes out of 20 and median search time in milliseconds
across all attempts, including abstentions. Timing excludes source acquisition,
mining and final assessment. A quick abstention is still a failure.

| Family | A · Scratch | B · Replay | C · Fit | D · Compose |
|---|---:|---:|---:|---:|
| Recall x² + 4 | 20 · 5.73 | 20 · 1.55 | 20 · 1.88 | 20 · 1.80 |
| New x² + c | 20 · 5.77 | 0 · 5.43 | 20 · 3.05 | 20 · 3.08 |
| New (2x + 1)² + c | 0 · 6.07 | 0 · 5.71 | 0 · 8.03 | 20 · 15.85 |
| Unrelated sine | 20 · 1.64 | 20 · 2.06 | 20 · 3.87 | 20 · 17.66 |
| Absolute value | 0 · 6.37 | 0 · 5.95 | 0 · 7.75 | 0 · 19.77 |
| **Solved / 100** | **60** | **40** | **60** | **80** |

**The strongest transfer signal was fitting new offsets.** C reached the
threshold on proposal one, versus a median of 19 for A. Its median paired
A/C time ratio was 1.84. B spent four proposals on fixed expressions,
leaving only 16 for ordinary search. It lost all 20 offset successes.

**Composition bought coverage under a tight proposal cap.** D solved every
composition on proposal five. In a separate post-hoc check with a 100-proposal
cap, A solved all 20 on proposals 47–48, taking a median 14.78 ms versus
15.85 ms for D in the original run. These timings came from separate runs.
The data support a difference in search order. They establish no general
wall-clock advantage for composition.

## What did the extra work cost?

Totals cover 100 target searches per arm. Objective calls count vectors of
training residuals evaluated by the nonlinear optimizer, including numerical
differentiation. Steps count optimizer iterations via the SciPy callback.

| Arm | Proposals | Linear solves | Nonlinear calls | Steps | Search total | Mean incl. setup |
|---|---:|---:|---:|---:|---:|---:|
| A | 1,583 | 1,583 | 0 | 0 | 519 ms | 5.19 ms |
| B | 1,340 | 980 | 0 | 0 | 440 ms | 62.95 ms |
| C | 960 | 620 | 1,157 | 431 | 520 ms | 63.74 ms |
| D | 740 | 240 | 4,922 | 2,061 | 1,180 ms | 70.35 ms |

The four source problems each used 6,859 enumeration attempts. Learning
and recording them took 5.854 seconds once. Mining took 0.107 ms. The final
column charges the full source cost to each standalone memory strategy,
plus mining for C and D, spread over 100 targets. This deliberately expensive
source enumerator dominates that result. All 160 unsuccessful target runs
exhausted their proposal budget. None timed out.

## What to test next

D spent ten proposals on a sine task that A solved in one. Test a retrieval
policy that uses training evidence to decide when to bypass memory. Keep
a scratch-search budget in reserve. Compare against all four frozen policies
on new families and include the cost of making the routing decision.

This is a small, deliberately aligned curriculum. Twenty seeds resample
inputs and reuse eight new offsets. The library stays fixed. There is no
test of forgetting, open-ended abstraction discovery or locked generalization.
Timing is local and includes instrumentation. The pilot excludes PySR and
neural baselines.
