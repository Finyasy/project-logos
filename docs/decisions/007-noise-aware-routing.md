# 007 · Noise-aware selective retrieval

## Freeze the tuning protocol

Keep original E as a reference policy. The new E first applies the original
screen to every route. If none passes, consider only fitted template and
composition routes. Rank them by the standard deviation of their signed
training residuals on the same eight probe points. Centering removes the
unknown offset. Try the lowest-discrepancy route if its standard deviation
is at most the tuned threshold. Break ties by the original route order.
Do not relax exact replay. Train the selected template on all training
points and use the existing gate. A failed fit consumes one proposal
before scratch search proceeds. The screen shares the search deadline.

Use the Decision 006 generators with a separate, reproducible development
seed of 74019 and six draws per family. Evaluate thresholds 0.045, 0.070,
0.095 and 0.120 using both paired observation conditions. Choose the
highest total held-out coverage on this development suite, then the fewest
nonlinear calls, then the fewest full proposals, then the smallest
threshold. Record every grid point and only freeze one threshold. Elapsed
time is descriptive and cannot break ties.

## Fresh locked comparison

After tuning, draw a fresh private seed and generate 16 parameter draws per
family with the same generators, observation noise and scoring gates as
Decision 006. Compare A, B, C, D, original E and tuned E. All receive the
same 20-proposal and five-second limits. Rotate order over instances.
Freeze policy and protocol digests and the selected threshold with the
suite before sending development examples to the search worker. Freeze
candidate output before grading. Keep the prior locked run available.
Retain every failure, report both observation conditions, and count
routing time and predictions even when the screen abstains.

This experiment tests a trained threshold for a fixed additive-offset
heuristic at one noise level. The local lock uses separate partitions
and a trusted search worker. The candidate representation and numerical
optimizer remain unchanged.
