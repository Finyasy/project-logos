# 021 · Proposed locked external-baseline and deployment-size pilot

This is the next proposed comparison after [Decision 019](019-product-structure-controls.md).
It targets H1 and H5. Keep multivariate execution, online learning,
and product-specific extensions outside this experiment.

## Arms and what they receive

Use a fresh local locked scalar suite with paired clean and noisy observations.
Predeclare the task families, seeds, training size, quality threshold and
aggregation before seeing locked results. Include a smooth polynomial family,
transformed periodic functions, and a product family. Preserve a target
domain beyond the training domain. Use the same train, development,
interpolation and extrapolation splits for every arm.

- Freeze Adaptive E and its source library before creating locked targets.
  Record its exact library, operator grammar, probe costs and the full
  cost of preparing and loading memory. Exclude the new product-specific
  skeleton unless it is declared as a separate prior-information arm.
- Use CPU PySR with a declared operator vocabulary and an explicit candidate
  selection rule. Select using development examples if comparing candidates.
  Record residual-fitting settings, iteration counts and the exported model
  actually used for assessment.
- Use a CPU PyTorch MLP with two hidden layers of width 32. Standardize
  inputs using training statistics. Predeclare initialization, stopping,
  checkpoint selection and repeat seeds. Keep architecture and optimizer
  choices frozen on the locked suite.

Log abstention, missing predictions, invalid domains and timeouts. Include
them in coverage rather than dropping tasks from aggregates. Report
interpolation and extrapolation error alongside coverage. Error summaries
over successful predictions must show their denominator.

## Budget and timing

Calibrate per-task CPU wall allocations on a separate development suite
with all runtimes available. Freeze a common CPU thread limit and wall
deadline for search or fitting. Keep method-specific iteration and proposal
limits explicit because they measure different work. Record whether the
shared deadline or a method's native cap ended each run. Instrument
export time and prediction latency separately. Report runtime startup
and Adaptive E's source acquisition separately from steady-state
per-task time and show both target-only and amortized comparisons.

Use a separate trusted worker for model fitting. Freeze the model and
fallback behavior before giving assessment points to a scorer. A fresh
process must replay the frozen artifact and reproduce expected predictions
within a predeclared tolerance. Never import generated Python code as an
evaluation shortcut.

## Deployment measurements

For each working replay path, record:

1. Artifact bytes for the final expression or model parameters, together
   with required normalizers, architecture metadata and configuration.
2. Marginal bytes installed on a declared existing runtime.
3. Installed footprint of an isolated, verified offline replay environment.
   State exactly which interpreter, native libraries, package files and
   entry points count. Use the same measurement procedure on every arm.

If a PySR candidate replays from an exported symbolic representation, test
that representation offline and count its actual interpreter and dependent
libraries. Julia's training runtime is a separate cost unless the chosen
artifact requires Julia for inference. An unverified runtime closure is
unmeasured. Compare bytes only alongside attained quality and coverage.

## Readiness

The current PyTorch adapter and PySR adapter are exploratory baseline
fitters. A successful CPU smoke test checks availability only. A full run
requires a pinned, working PySR/Julia environment and a separate calibration
before the locked suite is drawn.

The local readiness check ran the existing CPU adapter for 500 steps
with PyTorch 2.9.1 and obtained finite predictions. Its parameters
occupied 9,224 raw tensor bytes, excluding normalization, architecture
metadata and all runtime dependencies. PySR and Julia were unavailable
in the active environment. This is setup evidence only.

## Executable pilot and freeze rule

Use CPU-only PySR 1.5.9 with its Julia requirements resolved in a
project-local depot. Record resolved Python and Julia package
versions. Use the available CPU PyTorch 2.9.1. Pin the resulting
environment before drawing locked targets. Keep remote calls and
package downloads outside the measured runs.

Use quadratic, a phase-shifted sinusoid, and a product
x² sin(kx), with frequencies 2–4 for the periodic and product
families. Use 64/32/32/32 train, development, interpolation and
extrapolation points on the Decision 006 domains. Pair clean
and Gaussian-noisy observations at σ = 0.06. Use the same 1e-8
and 0.12 gates. The development calibration uses seed 26201
and one draw per family in each condition. The locked pilot uses
a fresh private seed, three draws per family and both conditions,
or 18 tasks per policy. Report family counts. The small task sample
makes this a local pilot.

Preload and warm each worker once on a fixed public affine fixture.
Test common wall limits of 1, 2 and 4 seconds on development tasks.
Select the smallest limit for which all arms return a result on all
six calibration tasks without a hard timeout. Warmup, process startup,
export verification and source acquisition are timed separately.
The run owns one CPU computation thread per engine. Adaptive E uses
20 proposals and its frozen 0.15 gap rule and template-only robust fitter.
PySR uses serial search, four populations of size 24, up to ten
iterations, and a declared arithmetic/trigonometric vocabulary.
PyTorch uses 500 full-batch Adam updates and a preregistered single
seed per task. Native work limits remain distinct. If no calibration
limit completes, report the blocker before drawing locked targets.

Fit all models on training samples. Evaluate PySR exportable candidates
on train and development, ordering by gate passage, then development
RMSE, then expression size. Translate its symbolic output to the
existing bounded AST, record unsupported candidates, and verify the
translated expression against the original predictor on development
examples. This sets a common deployment contract for both symbolic
arms. For the MLP, serialize double weights, normalization and
architecture, and verify a trusted standard-library inference path
against PyTorch with absolute tolerance 1e-9. Keep quality gate
failures visible alongside valid OOD error and stage-wise coverage.

Use a fresh isolated Python process with site packages disabled for
replay. Record whether each artifact matches its in-process
predictions, serialized bytes including metadata, and incremental
bytes on the declared Python runtime. Count an installed verified
runtime footprint only for a separately staged environment that
replays offline. Hosting OS libraries remain outside that boundary
and must be declared. If staging fails, mark full deployment
footprint unmeasured. Freeze exported models before the scorer
reads any locked labels.
