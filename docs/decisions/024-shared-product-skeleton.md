# 024 · Shared product skeleton, hidden frequency

Decision 023 compared a supplied Logos skeleton with a general PySR
grammar. Here both arms receive exactly a x² sin(ωx), with a and ω
hidden. Compare the local optimizers after a shared initialization on
the same data. PySR is represented by the native SymbolicRegression.jl
constant optimizer used by the pinned PySR installation.

## Fixed policy

Both arms use the Decision 020 five-integer grid, bounded least-squares
amplitude projection at each grid point, lowest training RMSE to
choose the center, and a single refinement within the selected ±0.5
bracket. Use the same amplitude limits, ±16, and the same first eligible
grid fallback and acceptance rule. Neither arm sees the true frequency
or amplitude. Score a diagnostic best-development artifact for an
abstention when available, with the abstention still counted as a
non-solve.

- **Logos** uses its existing SciPy profiled least squares with 20
  nonlinear evaluations allowed by the solver.
- **PySR fixed skeleton** uses a trusted, fixed
  SymbolicRegression.jl template with one identity input and exactly
  two trainable scalars. Run the backend's BFGS constant optimizer for
  up to 20 iterations with zero restarts, initialized at the shared
  projected amplitude and integer frequency. Smooth bounded
  parameterizations constrain amplitude to ±16 and frequency to the
  chosen bracket. Disable structural mutation. Export the resulting
  fitted scalars into the same bounded JSON AST and compare its
  predictions with native template evaluation on development inputs.

Native work limits count different operations. Record the shared grid
work, native optimizer evaluations as reported, and process CPU and
wall time. Compare fits and observed costs under the same single-thread,
parent-enforced deadline for fit, selection and export. Time startup
and warmup separately. No required training computation is outsourced.

## Calibration and lock

Use the same paired clean/noisy generator, bin definitions, splits and
gates as Decision 023. Calibrate on 20 tasks (seed 26204, two draws per
bin), trying 1, 2 and 4 seconds in order. Freeze the first deadline
at which both arms finish all development tasks without worker errors
or timeouts and the native PySR refinement completes and verifies on
every development task. Stop before drawing locked targets if none qualifies.
Draw 40 fresh private latent targets, eight per bin, yielding 80
locked tasks per arm. Freeze source, runtime, partitions and all
candidate predictions before assessment.

Keep the same bounds, model class and gate for both arms. Report
paired solves with the same clustered 95% bootstrap interval as
Decision 023, ID and OOD RMSE with coverage, frequency error, shared
bracket misses and compute accounting. This tests the two configured
refinement methods and their stopping rules on a shared skeleton.
