<p align="center">
  <img src="assets/logos-banner.svg" alt="Project Logos — executable intelligence beyond neural weights" width="100%">
</p>

# Project Logos

**Can intelligence acquire, verify, compress and compose executable skills without retraining its underlying neural model?**

Logos is an experimental neuro-symbolic learning research project. It studies function discovery, heuristic program search, persistent procedural memory and compositional generalization alongside conventional machine learning. It is inspired by PyBot, FunSearch, PySR, Voyager, DreamCoder and the discussion around heuristic learning.

> Research prototype. Logos is not AGI, not a general-purpose agent, and not a reproduction of PyBot.

## Research direction

- **Discover:** search for explicit functions and algorithms using observations and feedback.
- **Verify:** evaluate candidates against independent data and declared constraints.
- **Compress:** investigate error versus executable representation size and resource use.
- **Compose:** retrieve and combine validated skills on new tasks.

The full [research specification](docs/research_spec.md) defines our hypotheses, proposed architecture, experiments, baselines, safety boundaries and twelve-week roadmap. Read [implementation status](docs/implementation_status.md) for the distinction between executable code and future work.

## Run v0.1.0

Python 3.11+ runs the original offline demo. The research commands add NumPy and SciPy.

```bash
git clone https://github.com/Finyasy/project-logos.git
cd project-logos
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[research]'
logos discover --family mixed --report artifacts/mixed.json
logos discover --family offgrid --refine
logos compare --family mixed
logos census
python -m unittest discover -s tests -v
```

For the original demo without installing anything, run `PYTHONPATH=src python -m logos demo`.

## What Logos found

On the public example $2\sin(3x)+x^2$, residual-guided search reached its first eligible expression on proposal 2 across seeds 42, 43 and 44. Ordered enumeration reached it on proposal 55. Both continued to the 100-proposal cap. The bank already contains sine at frequency 3. A second experiment fitted frequency 2.63 using numerical refinement. All methods abstained on the absolute-value example.

Read the [pilot results and limitations](docs/decisions/002-discovery-pilot.md) or [run your own CSV experiment](experiments/README.md). The current model class consists of sparse sums of at most three terms. General program synthesis, autonomous consolidation and LLM-guided proposals remain research goals.

## Repository map

```text
project-logos/
├── assets/                 # Original vector mark and README banner
├── docs/
│   ├── research_spec.md     # Full research and engineering proposal
│   ├── implementation_status.md
│   ├── architecture.md
│   └── roadmap.md
├── src/logos/
│   ├── contracts.py        # Typed tasks, samples, candidate and budget
│   ├── dsl.py              # Restricted, bounded AST interpreter
│   ├── search.py           # Legacy integer polynomial enumerator
│   ├── symbolic.py         # Sparse symbolic proposal search
│   ├── fitting.py          # Coefficients and frequency refinement
│   ├── skills.py           # Composition and subtree mining
│   ├── research.py         # Reports and baseline comparison
│   ├── evaluation.py      # Trusted evaluation metrics
│   ├── registry.py        # Persistent content-addressed skill store
│   ├── benchmark.py       # Public synthetic data fixture
│   └── cli.py             # Entry point / orchestration
├── tests/                  # Unit and end-to-end regression tests
├── experiments/            # Local reproducible demo instructions
├── configs/                # Planned experiment configuration
├── .github/workflows/      # CI, when enabled
├── AGENTS.md               # Collaboration guidelines
└── pyproject.toml          # Installable Python package
```

## Next milestones

1. Freeze an independently controlled suite of unfamiliar task structures.
2. Measure fitting cost and deployment footprint across the baseline adapters.
3. Introduce an optional frozen LLM proposer and bounded evaluation budgets.
4. Evaluate persistent skills, transfer, composition and compression.
5. Compare heuristic policy discovery with RL on original simulated environments.

See the [roadmap](docs/roadmap.md) and [architecture](docs/architecture.md).

## Research integrity

Do not treat toy examples as AGI demonstrations. Keep test data isolated, count failed trials, compare matched resource budgets, and retain the provenance of every accepted skill. Generated expressions are evaluated by a restricted interpreter; arbitrary Python execution is not supported.

No employer/customer data or credentials belong in this project.

## References and licensing

See the research specification for full references. Logos is independent of its inspirations. A release license is pending maintainer review; no third-party project source is bundled.
