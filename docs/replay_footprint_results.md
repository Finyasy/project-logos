# Decision 022 · Offline replay footprint results

The [protocol](decisions/022-replay-footprint.md) reused the 18 Adaptive E
and 18 PyTorch MLP artifacts from Decision 021 with no fitting or model
selection. The audit verified their original suite and candidate
commitments, rebuilt the archived replay controls, and staged the slim
Adaptive E replay on the same macOS arm64 CPython 3.12.3 executable.

| Replay path | Model bytes, median | Replay code bytes | Runtime bytes | Staged bytes, median |
| --- | ---: | ---: | ---: | ---: |
| Adaptive E, original | 343.5 | 8,418 | 13,591,023 | 13,599,784.5 |
| Adaptive E, slim | 343.5 | 8,436 | 8,094,158 | 8,102,937.5 |
| PyTorch MLP | 12,417 | 2,720 | 7,763,626 | 7,778,763 |

The slim path reduced Adaptive E’s staged size by **5,496,847 bytes
(40.4%)**. The MLP’s staged deployment was still **324,174.5 bytes
smaller**. Deferring the hashing import removed the 5,038,944-byte
`libcrypto.3.dylib` and its Python bindings. Deferring network-only
imports removed `base64`, `struct`, `binascii` and `libz` from
symbolic deployment. The existing AST validator and evaluator still
pull in standard-library dependencies such as `dataclasses`,
`inspect`, and `typing`.

All 54 bundle/model pairs reproduced their saved held-out RMSE and
locked outcomes. Slim and original Adaptive E agreed exactly on all
1,728 development, interpolation and extrapolation predictions.
Adaptive E retained 6/18 locked solves with median OOD RMSE 0.7824.
The MLP retained 0/18 with median OOD RMSE 5.2803. This measures
packaging at the attained quality of the frozen models. H5’s
quality-matched size comparison remains open.

Each staged total counts the uncompressed interpreter, required native
libraries and standard-library files, application code and one model.
macOS system libraries are shared by all paths and excluded. Bundles
were verified in fresh isolated Python processes with inventories
checked over the entire frozen workload.

Run `PYTHONPATH=src python -m experiments.run_replay_footprint --source-run <private-decision-021-run-directory>`
with the original Decision 021 private files and public trace. The audit
writes `artifacts/replay_footprint/trace.json` and keeps the verified
bundles and frozen model files alongside it. Studio’s
**Replay footprint · Decision 022** view shows the size breakdown and
per-task verification.
