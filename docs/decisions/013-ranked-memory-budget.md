# 013 · How many ranked memory candidates should E try?

Keep the training-only estimator and the existing eight-point screen.
Strict matches keep the original order and come first. Remaining
fitted templates and compositions must pass the existing centered
residual threshold. Rank those by centered residual spread and break
ties by original order. Exact replay stays strict. If no route passes,
start basis search immediately. Try up to K ranked routes before
falling back to ordinary least-squares basis search. Each attempted
route consumes one of the same 20 proposals. Stop at the first
candidate that passes the unchanged training and development RMSE
gates. Probe all candidates when ranking, including their costs in
the five-second cooperative budget.

Freeze the template-only soft L1 scale factor at 2.0 from Decision
012. Exact replay and basis search retain their previous fitting
rules. Compare the complete ranked policy with current E, which
tries at most one route and uses ordinary least squares throughout,
and with D. A difference from current E may reflect both the
memory queue and template fitting, so do not attribute it solely to K.

## Tune on a separate suite

Use the Decision 010 stress generators with seed 75291 and six
draws per family. Compare K = 1, 2, 3 and 4. Select by most held-out
solves on the development suite, then the fewest nonlinear residual
calls, then fewest full proposals, then smallest K. Save all four
records, including how many tasks offered multiple eligible routes
and how often a second memory proposal was actually attempted.

## Fresh locked comparison

After tuning, freeze K and the policy sources. Evaluate all three
arms on 16 fresh private draws per family with the seven paired
conditions of Decision 010. Rotate arm order and freeze all 1,680
search outcomes before opening the assessment split. Report
coverage, paired changes, target search time, optimizer work and
library setup. In Studio, display the ranked routes and actual
proposals separately. Preserve the previous stress comparisons.
