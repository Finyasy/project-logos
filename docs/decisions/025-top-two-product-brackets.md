# 025 · Single versus top-two bracket refinement

Decision 024 missed all 18 tasks whose shared first bracket excluded
the true frequency. Test whether refining a second training-ranked
bracket improves locked recovery enough to justify the extra work.

## Four paired arms

Give all arms the shared a x² sin(ωx) skeleton from Decision 024.
Keep both parameters hidden. Fit the bounded amplitude at each
integer frequency from 1 through 5 using training data. Rank grid
points by training RMSE and then ascending integer frequency.

| Arm | Refine |
| --- | --- |
| Logos, single | Highest-ranked ±0.5 bracket using profiled least squares |
| Logos, top two | Both highest-ranked distinct ±0.5 brackets using profiled least squares |
| PySR, single | Highest-ranked ±0.5 bracket using the native fixed-template BFGS optimizer |
| PySR, top two | Both highest-ranked distinct ±0.5 brackets using the native fixed-template BFGS optimizer |

Retain each solver’s Decision 024 local settings on every attempted
bracket. Top-two arms try both brackets even if the first passes
development. Select the eligible refined result with the lowest
development RMSE and use training-grid rank to break ties. Use the
first eligible grid result in ascending integer order if no refined
result passes. With no eligible result, retain the best scored
development artifact for diagnostic replay and count an abstention.

## Matched CPU ceiling and lock

Use one compute thread and the same hard wall deadline per task per
arm, including grid search, refinement, candidate selection and export.
The top-two arms may do more work within this ceiling. Measure that
work separately. Log grid and refine proposals, amplitude projection
solves, native work, process CPU and wall time. Keep warmup,
startup and locked scoring outside the task deadline.

Use the Decision 024 task design and gates, with a separate 20-task
development suite (seed 26205, two latent draws per frequency bin).
Try 1, 2 and 4 second limits in order. Freeze the first deadline
where all four arms complete every development task and every
scheduled refinement returns a scored candidate. If none qualifies,
stop before drawing the lock. Use 40 fresh private latent targets,
eight per frequency bin, for 80 paired clean/noisy tasks per arm.
Rotate arm order, seal source and partitions, and freeze the models
before replaying against held-out labels.

Report solves and paired gains and regressions for top two versus
single within each fitter, with the clustered percentile bootstrap
used in Decision 024. Report ID and OOD RMSE and prediction coverage.
After the lock, count how often the true frequency was in the first
bracket, in the second alone, or outside both. Distinguish added
coverage from actual added solves. Report the cost of the extra
bracket without equating the two native optimizers’ work counters.
