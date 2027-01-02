# 019 · Separate product representation from frequency search

Use the Decision 006 product family, y = a x² sin(kx). Take 36 fresh
parameter draws with amplitude uniform on [0.75, 1.5] and 12 draws
at each of k = 2, 3 and 4. Shuffle their order. Pair clean and noisy
tasks on the same latent target and inputs. Keep 64 training and
32 development samples, 32 independent interpolation samples,
and 32 extrapolation samples in the original domains. Add independent
Gaussian noise with σ = 0.06 to noisy training and development labels
only. Grade against latent targets. Use the existing RMSE threshold
of 1e-8 for clean and 0.12 for noisy tasks on all four splits.

## Three arms

| Arm | Information and search |
|---|---|
| Supplied structure and frequency | Receive the correct product skeleton and frequency. Fit only amplitude on training points using bounded least squares and try the resulting expression once. This is a diagnostic control. |
| Product skeleton, hidden frequency | Receive the product skeleton and search integer frequencies 1 through 5 in ascending order. At each frequency fit amplitude exactly as in the supplied control. Stop at the first training and development pass. |
| Current sparse basis | Residual-guided discovery with the existing basis, no memory and no frequency refinement. No access to the product skeleton or true frequency. |

The two product controls use the existing parsed DSL and bounded
least-squares fitter. Reuse the same gates and first-eligible stopping
rule. Apply a cap of 20 proposals and a five-second cooperative wall
limit to all arms. Report the product arms' smaller finite search spaces
and count every attempt including invalid fits. The supplied frequency
and the product skeleton are prior information. Report both controls
separately from unrestricted discovery claims.

## Local lock

Generate a fresh private seed, seal development and assessment
partitions, and commit source and protocol digests before execution.
Keep true frequency in the supplied control's input and the assessor
metadata. Neither the hidden frequency function nor sparse search receives
it. Rotate arm order and freeze all 216 outcomes before grading.
Report coverage, assessment RMSE, proposals, solve time and hidden-grid
frequency recovery. Preserve the private seed and raw data outside the
repo and publish only redacted results. A continuous-frequency or
multi-slot study requires a separate experiment.
