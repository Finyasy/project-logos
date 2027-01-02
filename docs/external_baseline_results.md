# Decision 021 · External baselines and deployment size

The [protocol](decisions/021-external-baseline-pilot.md) compares
Adaptive E, PySR and a small CPU PyTorch MLP on the same scalar tasks.
The extrapolation split extends beyond the training domain to measure
OOD error. Clean and noisy versions of each draw share held-out points.

## Locked results

All three arms returned results for all six development tasks at each
of the 1, 2 and 4 s deadlines. The preregistered rule selected 1 s.
All 54 locked attempts returned replay-verifiable models within that
deadline. A solve required passage on train, development, interpolation
and extrapolation.

| Arm | Locked solves | Clean | Noisy | Quadratic | Phase | Product | Median ID RMSE | Median OOD RMSE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Adaptive E | 6/18 | 3/9 | 3/9 | 0/6 | 6/6 | 0/6 | 0.0206 | 0.7824 |
| PySR | 5/18 | 1/9 | 4/9 | 2/6 | 2/6 | 1/6 | 0.0569 | 0.0688 |
| PyTorch MLP | 0/18 | 0/9 | 0/9 | 0/6 | 0/6 | 0/6 | 0.0311 | 5.2803 |

Each RMSE median covers 18 models per arm, including those below the
acceptance standard. Adaptive E passed train and development on nine
tasks. Its three accepted quadratics also passed interpolation and
missed extrapolation. PySR passed train and development on five tasks,
and all five passed both held-out gates. PyTorch passed train,
development and interpolation on eight tasks, all of which missed
extrapolation. Clean and noisy counts use different gates.

| Arm | Artifact bytes | Artifact plus replay code bytes | Staged bytes | 32-point OOD replay ms | Fit and export ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Adaptive E | 343.5 | 8,761.5 | 13,599,784.5 | 0.197 | 6.4 |
| PySR | 268 | 8,686 | 13,599,709 | 0.154 | 321.9 |
| PyTorch MLP | 12,417 | 15,137 | 7,778,763 | 1.866 | 93.1 |

Sizes and latencies are medians over 18 verified artifacts per arm.
Replay latency includes loading the artifact and evaluating 32 points
inside the already started scoring process. On an existing compatible
Python runtime, both symbolic arms used fewer model and application
bytes. The packaged MLP had the smallest staged footprint because its
replay path loaded fewer standard-library files and native libraries.
This pilot does not establish compression at matched predictive quality.

Adaptive E, PySR and PyTorch took 0.115 s, 5.511 s and 1.678 s,
respectively, across the 18 target fits per arm. Including runtime
startup, warmup and the 5.397 s Adaptive E source acquisition, mean
costs per task were 369.5 ms, 862.3 ms and 260.8 ms, respectively.
These totals exclude package setup and the calibration sweep. PySR
returned within the outer deadline on every attempt. The adapter
records its configured ten-iteration limit and internal time limit,
without a native stop-reason breakdown. It rejected five locked
hall-of-fame entries during export verification.

The run used Python 3.12.3, PySR 1.5.9, Julia 1.10.11,
SymbolicRegression.jl 1.11.3, PyTorch 2.9.1, NumPy 2.4.1 and SciPy 1.16.1.
The report identifies the base commit and the sealed inputs, source,
environment and candidate commitments. There were three paired draws
per family, so observed ranks and solve rates are local pilot evidence.

## Local runner

Install PySR 1.5.9, JuliaCall 0.9.26 and JuliaPkg 0.1.28 alongside the
project and its CPU PyTorch 2.9.1 environment. The local pilot uses
Julia 1.10.11 with a dedicated depot and project. Set
`PYTHON_JULIAPKG_EXE` to the Julia executable and set
`JULIA_DEPOT_PATH` and `PYTHON_JULIAPKG_PROJECT` to the dedicated
directories. Import PySR once with network access to resolve and
precompile its Julia packages before benchmarking. The locked runner
records hashes of the Julia project and manifest.

```sh
PYTHONPATH=.:src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
  python -m experiments.run_external_baselines
```

Add `--calibrate-only` to stop after scoring the six development tasks.
Each full run draws a fresh private locked suite after choosing the
deadline. The public trace is written to
`artifacts/external_baselines/trace.json`. The runner prints the
temporary directory containing detailed logs, sealed data, staged
replay bundles and the frozen manifest.

The reported artifact is the canonical compact JSON payload.
Marginal size adds the trusted inference code. Staged deployment size
adds the Python executable, observed standard-library modules and
required non-system native libraries. Both artifacts use a fresh
isolated Python process with site packages disabled. The host macOS
libraries are shared by both and are outside the measured footprint.
This boundary excludes Julia and PyTorch because the selected replay
paths run using the Python standard library and checked-in code.
