# First public tutorial run

This is a smoke test of the initial implementation, not a blinded or confirmatory experiment.

Command: `PYTHONPATH=src python -m logos --store artifacts/skills demo --seed 42 --max-evaluations 2000`

| Metric | Observed |
|---|---:|
| Candidate expressions evaluated | 1,331 |
| Invalid candidates | 0 |
| Accepted | Yes |
| Training RMSE | 9.93e-16 |
| Development RMSE | 1.02e-15 |
| Unseen interpolation RMSE | 9.59e-16 |
| Unseen extrapolation RMSE | 3.24e-15 |
| Canonical expression bytes | 172 |
| AST nodes | 10 |
| Local unit / integration tests | 13 passed |

Recovered expression: `(((2 * x) + 5) + ((x)^2 * 3))`, equivalent to $3x^2+2x+5$.

A fresh Python process loaded the persisted expression and evaluated it at x = 7, returning 166. No model or external API was needed.

The underlying function is intentionally in the finite hypothesis class. The data generator is public, so these results establish functioning infrastructure, not a general intelligence or novel mathematical-discovery result. Runtime and memory comparisons against neural and symbolic baselines remain future work.
