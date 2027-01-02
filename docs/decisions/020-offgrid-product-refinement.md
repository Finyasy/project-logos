# 020 · Off-grid product frequency refinement

Decision 019 showed that a supplied product skeleton
a x² sin(ωx) can be fitted with bounded least squares and that a
small integer grid succeeds on the tested integer targets. This
follow-up keeps that skeleton fixed and tests continuous frequency.
The external baseline and footprint protocol moves to proposed
[Decision 021](021-external-baseline-pilot.md).

## Locked suite

Draw 40 continuous frequencies, eight in each nonoverlapping bin
bounded by 0.8, 1.5, 2.5, 3.5, 4.5 and 5.2. Within each bin, draw
uniformly and reject any frequency within 0.05 of an integer.
Draw amplitudes uniformly on [0.75, 1.5]. Use the Decision 019 split
sizes, input domains, clean and σ = 0.06 Gaussian observations and
RMSE gates. Pair clean and noisy observations with the same latent
function and inputs. Shuffle parameter draws. Keep the fresh private
seed, latent metadata and raw inputs outside the repo.

## Arms and compute accounting

| Arm | Search rules |
|---|---|
| Exact frequency supplied | One proposal with the true frequency. Fit amplitude from training only. |
| Integer grid | Existing product grid 1 through 5. Stop on the first training and development gate pass. |
| Grid plus local refinement | Fit all five integer proposals. Select the lowest training RMSE, breaking ties by ascending integer. Make one additional proposal with frequency optimized in its ±0.5 bracket. Optimize training residuals with bounded least squares, profiling out amplitude at each evaluation. Prefer a passing refined candidate and fall back to the first passing integer candidate if refinement fails. |
| Sparse basis plus refinement | Existing residual-guided additive basis with its existing one-harmonic refinement enabled. No product skeleton or true frequency. |

Use the existing interpreter and coefficient bounds. All arms get
20 full proposals and a five-second cooperative wall limit. Local
frequency optimization uses the existing 20-evaluation optimizer
limit. Count amplitude solves, actual nonlinear residual calls
including finite differences, optimizer steps when available,
unfinished optimizations, and elapsed search time independently of
outer proposals. Report startup and evaluation separately.

Rotate arm order and freeze all 320 outcomes before locked scoring.
Record the selected integer bracket, distance from its center to the
latent frequency, whether it contains the true frequency, the refined
estimate and its distance to truth. Diagnose misses after scoring.
A bracket miss establishes only that the chosen interval excluded the
truth. An in-bracket miss can involve optimization, parameter error,
or any of the gates. Neither outcome identifies a spectral mechanism.
Use the supplied-frequency results to distinguish failure to fit or
pass the gates at the true frequency from search failure. Export
redacted records and preserve the original Decision 019 results.
