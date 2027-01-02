# 005 · When should Logos use memory?

## Question and comparison

Can a cheap training-only screen preserve D's coverage while reducing its
search time on unrelated inputs? Repeat [the four-arm protocol](004-transfer.md)
with all five policies in one process. Rotate their order over seeds 42–61.
Keep the 20-proposal, five-second budgets, source library, first-success stop
and four RMSE checks unchanged. Preserve the earlier run separately.

## E · Selective retrieval

Freeze this heuristic before the comparison. Inspect at most eight training
examples in input order. Never pass a family label, seed, development score
or assessment sample to the router.

1. Probe exact replay first. Select the first matching stored program.
2. For each mined template, bind its median source value and compare the
   range of signed residuals on the probe. Try the direct template before
   compositions with frozen skills. A nearly constant residual suggests a
   missing additive offset. Use an absolute tolerance of 1e-8.
3. Send at most one matching route to the normal proposal queue. If no
   route matches, search from scratch. If the candidate fails, spend the
   remaining budget on scratch search. Bypass memory on fewer than three
   training points. The normal solver estimates the parameter on all
   training points and the evaluator still owns every acceptance decision.

Count partial probes, scalar predictions, domain failures and routing time
separately. Include routing time in the search deadline and total. Probes
are extra work outside the full-proposal count. Log each decision and
compare total time, coverage, nonlinear calls and amortized library costs.
Compare E with A as well as D to detect residual overhead.

This is a hand-designed selector for noiseless offset transfer, informed
by the first pilot. Non-additive slots and noise can defeat the screen.
A false match costs a proposal. Reusing public tasks is exploratory and
cannot establish learned routing or H6. A future policy should learn from
development histories and face new generators under independent evaluation.

## Research Studio

Read saved public runs without starting experiments on interaction.
Keep failures in denominators. Allow filtering by task, policy and seed,
inspection of individual proposals and comparison of setup and search cost.
Never display private assessment inputs or change the evaluator from the UI.
