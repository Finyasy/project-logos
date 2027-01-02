# One local refinement bracket recovered 50 of 80 off-grid products

[Protocol](decisions/020-offgrid-product-refinement.md) · [Integer-frequency controls](product_structure_results.md) · [Studio](visualization.md)

The sealed suite contained 40 continuous frequency draws paired with
clean and σ = 0.06 observations. Each arm faced the same 80 tasks.
The sparse baseline used the existing additive frequency refinement.
The three product arms shared the skeleton and bounded amplitude fit.

| Arm | Clean / 40 | Noisy / 40 | Total / 80 | Full proposals | Linear solves | Nonlinear calls | Optimizer steps | Search time |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Sparse basis + refinement | 0 | 0 | 0 | 1,495 | 20,952 | 18,661 | 7,840 | 1,596.8 ms |
| Product integer grid | 0 | 0 | 0 | 396 | 396 | 0 | 0 | 87.5 ms |
| Product grid + one local bracket | 30 | 20 | 50 | 480 | 1,677 | 1,197 | 514 | 174.1 ms |
| Exact frequency supplied | 40 | 40 | 80 | 80 | 80 | 0 | 0 | 17.1 ms |

The integer grid accepted one noisy candidate on development and it
failed held-out assessment. The sparse basis accepted six candidates
and none passed held-out assessment. The exact-frequency control
passed all gates. The common worker imports took 827.7 ms, total
worker execution including imports and file output took 2,976.1 ms,
and the assessment pass took 26.7 ms. Per-arm search times exclude
those shared import and assessment costs. No search timed out.

## What limited refinement

The selected bracket contained the truth for 60 of 80 tasks. All
20 out-of-bracket tasks failed held-out scoring. Of the 60 in-bracket
tasks, all 30 clean instances solved. Twenty of 30 noisy instances
solved. The other ten passed training and development, then failed
extrapolation. The optimizer reported completion for all 80 product
refinements. Completion alone does not establish parameter accuracy.
Median absolute refined frequency error across all 80 attempts was
0.002184. Median noisy extrapolation RMSE among accepted candidates
was 0.08344 for refinement and 0.02685 for the exact-frequency control.

The outcome identifies two separate constraints: training-only
selection can choose an interval that excludes the true frequency,
and a frequency estimated from noisy in-range data can miss the
extrapolation gate inside the right interval. These results support
bounded local refinement over this integer grid on this suite.
They do not attribute bracket misses to spectral broadening, establish
an optimal bracket policy, or discover a new product skeleton.

Reproduce a fresh lock with
`PYTHONPATH=src python -m experiments.run_offgrid_product`.
