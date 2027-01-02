# Online replay saved time and templates added nine composition solves

[Protocol](decisions/016-online-memory-pilot.md) · [Studio](visualization.md)

Three 40-task streams began with empty libraries. Each policy saw the
same ordered training and development splits on each stream. The
evaluator scored 360 frozen outcomes after the search worker completed.
Promotion and template mining were based on development acceptance.

| Policy | Solved / 120 | Composition / 24 | Fresh revisits / 24 | Cumulative cost |
|---|---:|---:|---:|---:|
| Scratch | 90 | 0 | 18 | 470.1 ms |
| Online replay | 90 | 0 | 18 | 387.2 ms |
| Online template reuse | 100 | 9 | 19 | 521.6 ms |

Replay solved the exact same 90 instances as scratch, with 17.6% less
observed total time. Template reuse retained those 90 solves and added
ten. Nine came from composing a saved skill with a mined template. The
tenth came on a fresh revisit. Template reuse spent 2.10 ms on mining
and 51.5 ms more than scratch in total. These timings include retrieval,
search, promotion and snapshot creation. They exclude evaluator and
report I/O. No library was acquired before task one.

## Per-stream totals

| Stream | Scratch solves / ms | Replay solves / ms | Template solves / ms |
|---|---:|---:|---:|
| 1 | 30 / 150.8 | 30 / 128.3 | 33 / 186.0 |
| 2 | 30 / 166.6 | 30 / 136.1 | 33 / 178.0 |
| 3 | 30 / 152.7 | 30 / 122.8 | 34 / 157.7 |

All arms solved all 72 affine, quadratic and periodic instances.
The composition stage separated the policies. Residual-guided basis
search and exact replay never passed on that stage within 20 proposals.
All 80 abstentions exhausted the proposal budget. None timed out.

## Retention and storage

Frozen replay retention and fresh revisit solves answer different
questions. Fresh revisits allow fitting and search on new observations.
Frozen replay chooses from a stored snapshot using the original
development gate, then scores the chosen expression on locked inputs.

| Memory policy | Final replay ACC | Replay BWT | Final active snapshot | Archived distinct expressions |
|---|---:|---:|---:|---:|
| Online replay | 50.0% | −33.3 percentage points | 805–806 bytes | 1,151 bytes |
| Online template reuse | 40.6% | −58.3 percentage points | 2,219–2,222 bytes | 1,736 bytes |

Retention values were the same across the three streams at the displayed
precision. The archive is cumulative expression payload only. The
snapshot includes active template descriptors and provenance. Their
different scopes prevent interpreting this comparison as compression
at equivalent coverage. Replay's faster cumulative time concerns these
small streams and one timing pass per stream. The template policy
delivered more solves at higher total cost. A general break-even horizon
remains unmeasured.
