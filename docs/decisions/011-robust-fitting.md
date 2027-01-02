# 011 · Robust fitting after estimated-noise routing

## Policy

Keep the Decision 009 router unchanged, including the 2.00 multiplier,
0.070 floor, 0.36 cap and at most one memory proposal. Use the same
training-only noise estimate for the fitting scale. When the estimate
is available and at least 0.005, fit selected templates, compositions
and ordinary basis weights with the bounded soft L1 objective. Its loss
grows approximately linearly for residuals much larger than its scale.
Use scale equal to the estimate times a tuned factor, with a minimum
of 0.005. When the estimate is unavailable or below 0.005, use current E's
least-squares fits. Exact replay stays unchanged. Warm-start basis
weights from the existing bounded linear solution. Use the existing
template start. Allow up to 20 objective evaluations per optimizer
call and retain the ±16 coefficient bounds. No frequency refinement
in this comparison.

Keep the existing residual ranking and unweighted RMSE gates. Basis
fits can change the incumbent residuals and therefore later proposals.
Count robust objective calls, steps and unfinished fits. Include fitting
in search time. Record where a candidate passed the development gate
and failed the locked assessment. Robust fitting can protect coefficient
estimates while the fixed RMSE gates remain sensitive to extreme labels.

## Separate tuning

Use the Decision 010 generators and exact gates with development seed
38127 and six draws per family. Compare fitting scale factors 0.5,
1.0 and 2.0. Choose by held-out solves on this development suite, then
the fewest nonlinear objective calls, then fewest full proposals, then
the smallest factor. Save every grid point. Freeze the only selected
factor before drawing a private test seed. Timing is descriptive.

## Locked stress comparison

Use 16 fresh parameter draws per family across the seven paired noise
conditions of Decision 010. Compare D, current estimated-noise E with
ordinary least squares and robust estimated-noise E, under the same
20-proposal and five-second cooperative budgets and full RMSE gates.
Freeze all 1,680 search outcomes before held-out scoring. Report coverage
by noise condition and family, plus search time, optimizer calls,
development acceptances and amortized setup cost. Preserve the previous
Studio datasets and expose the scale used for each robust trial.
