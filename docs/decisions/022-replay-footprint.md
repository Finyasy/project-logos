# 022 · Frozen offline replay footprint

Decision 021 measured a smaller Adaptive E model artifact and a larger
standalone replay bundle than the PyTorch MLP. Test whether removing
inference-unused imports changes the staged size ordering for H5.

## Freeze and controls

- Reuse all 18 Adaptive E and 18 MLP artifacts from Decision 021,
  including abstentions. Verify their identity against the original
  candidate and suite commitments. Preserve the original partitions,
  acceptance rules, serialization and reported solve counts.
- Compare three bundles built with the same CPython executable and
  staging rules. Replay the archived Decision 021 Adaptive E path, the
  slim Adaptive E path and the archived Decision 021 MLP path. Defer
  imports used only for content hashing or the other model type. Keep
  the existing AST parser, limits, evaluation order and numerical
  guards. No new search, training or selection is part of this audit.
- Run each bundle in a fresh isolated Python process. Check the
  original development probes and both held-out splits. Require exact
  equality against archived Adaptive E predictions on the same host
  and the original 1e-9 absolute tolerance for native development
  probes. Reproduce the saved held-out errors and gate outcomes for
  both model sets. Reject a bundle that requires a Python file outside
  its staged directory or loads a host non-system native library.

## Size accounting

Report model, replay code and runtime bytes separately, plus their
sum for each artifact. Report which runtime files account for the
size change. Count regular file payloads in the staged directory, with
macOS system libraries provided by the host. Keep training dependencies
outside the replay boundary. Verify startup dependency inventory over
the actual frozen workload as well as the staging smoke test. This
audit compares packaging at the existing attained quality. A
quality-matched H5 comparison requires a separate experiment.
