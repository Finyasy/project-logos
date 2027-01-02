# 012 · Restrict robust fitting to stored templates

The all-fit variant in Decision 011 gained six offset solves and lost
20 cubic-factor solves relative to current E. Test whether restricting
soft L1 to fitted memory proposals preserves those gains while retaining
ordinary basis search.

## Intervention and separate tuning

Apply bounded soft L1 only when fitting the parameter of a template
or a template composed with a stored skill. Use the same training
noise estimate, activation floor 0.005, minimum loss scale 0.005,
bounds, solver limit and initialization as Decision 011. Basis weights
use the existing least-squares path. Exact replay, the estimated-noise
router, residual ranking, generation budget, and all RMSE gates stay
fixed. Basis search after an unsuccessful memory attempt uses the
same least-squares ranking and coefficient estimation as current E
with one proposal already spent.

Use the Decision 010 stress generators and gates on a separate
development suite with seed 64193 and six draws per family. Compare
template scale factors 0.5, 1.0 and 2.0. Select by held-out solves on
this development suite, then fewest nonlinear residual calls, then
fewest full proposals, then smallest factor. Keep all grid results.
Select the factor before drawing the private locked seed.

## Four-way locked comparison

On 16 fresh parameter draws per family with all seven paired observation
conditions, compare D, current estimated-noise E, all-fit robust E
with its prior factor of 1.0, and the separately tuned template-only
robust E. Give each policy the same 20 proposals and five-second
cooperative deadline. Rotate policy order. Freeze all 2,240 outcomes
before grading both assessment partitions. Report matched differences
by family, development-to-assessment failures, time and solver calls.
Verify with the trial accounting that template-only E charges no
robust calls to basis proposals. Preserve the prior comparisons in
Studio.
