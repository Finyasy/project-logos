# 026 · Adaptive second-bracket refinement

Decision 025 gained two solves for Logos and one for PySR by always
trying a second bracket. Test whether an adaptive rule retains those
coverage benefits with fewer second refinements.

## Arms and trigger

Compare single, always top two, and adaptive at cap two for each of
Logos profiled least squares and PySR native fixed-template BFGS.
Reuse Decision 025’s fixed product skeleton, hidden parameters,
training-ranked integer grid, local optimizers, brackets, native
limits, candidate selection and fallback. The adaptive arm always
tries the first bracket. It computes the training-only gap as
(second grid RMSE − first grid RMSE) divided by training target RMS
with a floor of 1e-12.

Test gap thresholds 0.03, 0.06, 0.12 and 0.24. At each threshold
test a gap-only rule and a rule that also expands if the first
refinement fails the ordinary train/development gate. The second
bracket is scheduled if the normalized gap is at most the threshold
or the selected gate-failure trigger fires. Model selection retains
the Decision 025 rule after any second attempt.

## Development, budget and lock

Use the prior split sizes, frequency bins, noise conditions and
gates. First calibrate the single and always-top-two controls on 20
development tasks from seed 26216. Select the smallest deadline from
1, 2 and 4 seconds at which all controls finish every scheduled fit.
Use the same one-thread hard wall ceiling for all subsequent
development and locked runs, including fitting, selection and export.

Use a different tuning suite with seed 26206, six latent draws per
bin, and both noise conditions (60 tasks). For each fitter choose the
rule with most development-suite assessment solves, then the fewest
second-bracket attempts, then gap-only before the gate-failure rule,
then smaller threshold. Only rules completing all scheduled
refinements with valid offline replay for every model qualify.
Check both selected rules on the 20 deadline-calibration tasks
without changing the deadline or thresholds. Stop before drawing the
lock if a qualifying configuration or budget check is unavailable.

Freeze those choices, source and runtime, then draw 80 fresh paired
tasks from 40 private latent targets. Rotate all six arms over the
same tasks, seal the models and grade them with the prior locked
interpolation and extrapolation gates. Report adaptive versus each
control with paired gains, regressions and 95% bootstrap intervals
clustered by latent draw within frequency bin. Report second attempts,
trigger reasons, bracket coverage, median ID and OOD errors with
coverage, CPU and wall costs, and any timeouts or failed refinements.
