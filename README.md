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

## First working prototype (v0.0.1)

The offline demo searches bounded integer polynomial structures, represented as a restricted expression tree, using separate training and development samples. It promotes eligible skills, stores a content-addressed manifest, then evaluates unseen interpolation and extrapolation points. A fresh process can execute the saved skill using only the standard library.

This pilot is intentionally narrow: it does not yet perform unrestricted program synthesis, LLM-based search, neural distillation, RL or continual-learning experiments. Its public synthetic fixture is not a locked research benchmark.

### Quick start

Python 3.11+ is required. No runtime third-party dependencies or API keys are needed.

```bash
git clone https://github.com/Finyasy/project-logos.git
cd project-logos

# Local editable install (optional)
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .

logos --store artifacts/skills demo
logos --store artifacts/skills skills list
# Replace <skill-id> with the ID printed by the demo.
logos --store artifacts/skills skills run <skill-id> --x 7
```

Alternatively, without installing the package:

```bash
PYTHONPATH=src python -m logos demo
PYTHONPATH=src python -m unittest discover -s tests -v
```

### Example

The public tutorial demonstrates recovery of a low-degree polynomial from synthetic observations, using a deliberately bounded search space. The demo logs development error and candidate count, saves the expression as JSON, and reports held-out sample RMSE. The generating formula is in the trusted fixture code and is never passed to the search function. A true locked-test protocol will be implemented separately.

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
│   ├── search.py           # Budgeted polynomial candidate discovery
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

1. Expand the restricted grammar and build a genuinely locked task suite.
2. Add polynomial regression, MLP, PySR and random-search baselines.
3. Introduce an optional frozen LLM proposer and bounded evaluation budgets.
4. Evaluate persistent skills, transfer, composition and compression.
5. Compare heuristic policy discovery with RL on original simulated environments.

See the [roadmap](docs/roadmap.md) and [architecture](docs/architecture.md).

## Research integrity

Do not treat toy examples as AGI demonstrations. Keep test data isolated, count failed trials, compare matched resource budgets, and retain the provenance of every accepted skill. Generated expressions are evaluated by a restricted interpreter; arbitrary Python execution is not supported.

No employer/customer data or credentials belong in this project.

## References and licensing

See the research specification for full references. Logos is independent of its inspirations. A release license is pending maintainer review; no third-party project source is bundled.
