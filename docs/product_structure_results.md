# Supplying the product skeleton made this family discoverable

[Protocol](decisions/019-product-structure-controls.md) · [Studio](visualization.md)

The comparison used 36 fresh product draws, paired clean and noisy.
The product targets used integer frequencies 2, 3 and 4. Both product
arms estimated amplitude with the existing bounded least-squares fitter.
The hidden-frequency arm searched integers 1 through 5 in order.
All three arms shared the same sample splits, gate, and upper budget.

| Arm | Clean / 36 | Noisy / 36 | Total / 72 | Full proposals | Median proposals | Search time |
|---|---:|---:|---:|---:|---:|---:|
| Current sparse basis | 0 | 0 | 0 | 1,440 | 20 | 416.6 ms |
| Product skeleton, frequency hidden | 36 | 36 | 72 | 216 | 3 | 64.9 ms |
| Product skeleton and frequency supplied | 36 | 36 | 72 | 72 | 1 | 22.4 ms |

The hidden-frequency arm selected the true frequency on all 72 tasks
and produced the same held-out errors as the supplied-frequency control.
It stopped at proposals 2, 3 and 4 on 24 tasks each. On noisy tasks,
median extrapolation RMSE was 0.03755 and maximum extrapolation RMSE
was 0.11511 against a gate of 0.12. The sparse basis accepted no
candidate on development and exhausted its proposal budget on all 72
tasks. No run timed out.

This separates amplitude estimation from frequency search within the
provided skeleton. The supplied-frequency arm is a fitting control.
The hidden-frequency arm discovers frequency from a small known grid
while receiving structural information. The result supports adding a
structured product proposal family for these targets. It does not
resolve how to discover the skeleton from experience, recover
continuous frequencies, or balance products against other structures
within a mixed search budget.

Search times exclude suite generation, assessment and report I/O.
They are one local timing measurement, and the arms have different
finite proposal spaces. Both product arms have zero upfront
skill-library acquisition cost, as does the sparse baseline.

## Scale fitting and the boundary of the frequency result

Each product proposal evaluates the parsed skeleton to form one training
column, then calls the existing bounded least-squares fitter. For a
nonzero column, ordinary least squares is equivalent to the scalar
projection c = (sᵀy)/(sᵀs). The solver rejects a rank-deficient column and
enforces the expression language's coefficient range [−16, 16].
Individual zeros in the prediction vector are valid. There is no
pointwise division by s(x), and a zero or numerically rank-deficient
column is rejected. No separate scale-probe API is needed for
this control.

Decision 019 used x² sin(kx) and a fixed integer grid with frequency
refinement disabled. Its result establishes recovery within that
skeleton and grid. A separate off-grid study could hold the skeleton and
amplitude fitter fixed and compare:

1. The exact real frequency supplied, to test fitting and the gates.
2. Integer-grid search alone, to measure the effect of grid coverage.
3. The same grid with positive and negative 0.5 refinement windows,
   profiling out the amplitude on training data at each trial frequency.
4. The current sparse basis, to preserve the representation baseline.

Report both full proposals and the internal frequency-objective and
linear-solve counts, alongside wall time. Freeze the number of refined
starts, window bounds and budget before grading. If a known-frequency
fit passes where refinement fails, use the recorded trial frequencies
to distinguish a missing interval, a failed optimization and rejection
by the gates. That comparison alone cannot identify a specific cause
such as initialization. Any future two-slot miner would also need to
show that it discovers a useful skeleton under its own budget.
