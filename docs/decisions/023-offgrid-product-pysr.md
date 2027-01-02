# 023 · Fixed off-grid product skeleton against PySR

Compare the Decision 020 fixed-skeleton fitter with the Decision 021
general symbolic baseline. The estimand is the benefit of a declared
structural prior on this family under a common compute allowance.

## Tasks and information

Reuse the Decision 020 generator with new draws. Sample frequencies
from five bins with edges 0.8, 1.5, 2.5, 3.5, 4.5 and 5.2, excluding
frequencies within 0.05 of an integer. Amplitudes lie in [0.75, 1.5].
Pair clean and Gaussian-noisy observations (σ = 0.06) on the same
latent target. Retain the 64/32/32/32 splits, ID and OOD domains,
noiseless held-out labels and RMSE gates of 1e-8 and 0.12. Fit requests
receive only train and development observations, gate, task ID and
search seed. Keep true parameters and held-out data with the scorer.

- **Logos fixed product** receives the skeleton a x² sin(ωx) and
  the Decision 020 search policy. Fit the five integer proposals,
  choose the lowest training RMSE, then refine within ±0.5 of that
  integer with profiled bounded least squares. Retain the existing
  20-evaluation refinement limit and eligible grid fallback.
- **PySR** receives x, the same observations and its general grammar
  with +, −, ×, ÷, sin, cos, exp and log. Use Decision 021’s
  serial configuration with ten iterations, four populations of 24
  and max size 20. Select from deployable candidates by the existing
  gate, development RMSE and AST size. PySR receives no product
  skeleton or frequency grid.

## Budget and lock

Use one compute thread per arm and the same hard parent-enforced
wall deadline including fit, selection and export. Keep native work
limits explicit. Disable PySR’s additional fractional wall timeout
for this comparison. Report process CPU and task wall time separately,
alongside Logos proposals, amplitude solves and nonlinear calls and
the PySR exportable hall-of-fame counts. Record hard timeouts and
worker failures. Package setup, warmup and scoring are timed
separately from target fitting.

On a distinct development suite (seed 26203, two draws per bin),
try per-task deadlines of 1, 2 and 4 seconds, selecting the first
deadline at which both arms complete all 20 development tasks.
If no deadline qualifies, stop before drawing the locked suite.
Draw the fresh locked suite from a private seed with eight latent
draws per bin, yielding 80 paired tasks per arm. Alternate arm order
per task. Hash the protocol, source, Julia environment and partitions
before search. Freeze all model outputs before scoring.

Replay the frozen bounded JSON models in an isolated Python process.
Report held-out solves with every task in the denominator, ID and
OOD RMSE with coverage, and paired wins and losses. For diagnostic
RMSE, retain Logos’s lowest-development-error scored proposal when
it abstains, and retain PySR’s best exportable abstention as in
Decision 021. These artifacts still count as abstentions. Report the
percentage-point difference in locked solves with a 95% percentile
bootstrap interval over latent draws, stratified by frequency bin,
resampling the clean and noisy observations together. Bracket
containment and parameter error are post-lock diagnostics. This
comparison gives one arm a specified structural prior and measures
local recovery, without attributing the difference to a general
search advantage.
