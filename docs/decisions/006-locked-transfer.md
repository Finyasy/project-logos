# 006 · Locked transfer under noise and non-additive structure

Freeze the current A–E policies and source curriculum from Decisions 004
and 005. Keep the same 20 full proposals, five-second cooperative search
deadline, first-success rule and rotating arm order. E keeps its original
1e-8 routing tolerance in both noise conditions. This tests the policy as
implemented. Do not tune it using the results of this benchmark.

## Tasks and scoring

Sample 12 independent parameter sets per family. Each instance has a clean
and noisy version sharing inputs and a latent function.

| Family | Generator | Purpose |
|---|---|---|
| Offset | x² + c, c uniform on [2, 3.5] | Previously supported template |
| Composition | (2x + 1)² + c, same offset range | Previously supported composition |
| Scaling | a(x² + 1), a uniform on [1.5, 3] | Non-additive change to a saved skill |
| Product | a x² sin(kx), a uniform on [0.75, 1.5], k in {2, 3, 4} | Non-additive interaction outside the sparse basis |

Use 64 training and 32 development points in [-2, 2], 32 distinct
interpolation points, and 32 extrapolation points with absolute x in
[2.1, 4]. Add independent Gaussian noise with standard deviation 0.06
to the training and development labels in the noisy version. Both
assessment splits use latent clean targets. Require RMSE at most 1e-8
for the clean version and 0.12 for the noisy version on each split.
These gates are absolute and fixed before generating data. Report
development acceptance separately from assessment success. Score frozen
accepted candidates even if they fail the assessment gate.

## Evaluation boundary and provenance

Generate the suite once with a private seed in a local evaluation directory
outside the repository. Store separate development and assessment partitions.
Commit their digests and the protocol, budget and policy source digests to
a manifest before search. Give the search worker only the development
partition and public configuration through standard input. Freeze outputs
from all arms before the evaluator opens assessment labels. Verify committed
digests before search and before grading. Refuse to reuse a completed run
directory. Keep raw inputs, labels, latent parameters and seed out of
repository files, exported reports and the Studio. The worker is trusted
Python and search candidates execute only as bounded expressions. Process
separation provides an evaluation boundary for this workflow without
claiming OS-level isolation against malicious Python.

Report coverage, time, attempts, routing decisions and assessment failures
by family and noise condition. Include acquisition costs. Treat the clean
and noisy versions of a parameter draw as paired. This is a local locked
comparison of frozen methods. A later confirmatory study should use an
independent custodian and new generators.
