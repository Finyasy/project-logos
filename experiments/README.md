# Run the discovery experiments

Use Python 3.11+ at the repository root. Install the numerical dependencies into a virtual environment.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[research]'
python -m unittest discover -s tests -v
logos demo
logos census --report artifacts/census.json
logos discover --family mixed --strategy residual --report artifacts/mixed.json
logos discover --family offgrid --refine --report artifacts/offgrid.json
logos compare --family mixed --report artifacts/comparison.json
python experiments/run_pilot.py > artifacts/reproduction.json
```

The [public pilot](../docs/decisions/002-discovery-pilot.md) summarizes [recorded results](pilot.json). The reproduction script saves per-attempt traces under `artifacts/pilot/`. Floating-point values and rankings near ties can vary by platform. `public_tutorial.md` is the earlier integer-only demonstration.

## Explore a hypothesis

Choose a family from `affine`, `quadratic`, `periodic`, `mixed`, `offgrid`, `rational` and `outside`. Compare `--strategy enumerate`, `random` and `residual` at fixed `--seed` and `--max-evaluations`. Try changing `--penalty` to 0, 1 or 3. The default is 1. The cap is 100 proposals or 30 seconds, checked between proposals. A full JSON report includes the trial sequence, fits, signatures that matched, failures, selection and assessment results. Terminal output omits individual trials.

`discover` promotes only an eligible expression. Exit code 2 signals abstention or an error. The `outside` example is intended to demonstrate abstention. `compare` includes unsuccessful fits for analysis and does not promote any skill.

## Fit an independent task

Use separate CSVs with the exact header `x,y` and 1–10,000 distinct finite inputs per file. Training and development inputs must be disjoint. The gate is designed for noiseless functions. Keep local data outside Git and use a fresh local store for each experiment.

```bash
logos --store artifacts/study discover --data train.csv dev.csv --report artifacts/study.json
logos --store artifacts/study skills list
# Set SKILL_ID to the 64-character identifier from discovery.
logos --store artifacts/study assess "$SKILL_ID" holdout.csv
```

Keep the holdout outside the discovery environment. The evaluator should enforce disjoint inputs, freeze the selected skill and control who sees results. A separate command provides a reproducible interface. It cannot enforce access permissions on your machine.

## Use a stored skill

```bash
logos skills list
logos skills run "$SKILL_ID" --x 7
logos skills compose "$OUTER_ID" "$INNER_ID" --x 0.5
logos discover --family mixed --skill "$SKILL_ID" --max-evaluations 10
```

Use IDs from the same store. Composition evaluates outer(inner(x)) after validating the expanded tree. The composition itself is not promoted. Explicit skill injection changes the available grammar. Record this when comparing runs.

## Optional baselines

```bash
python -m pip install -e '.[research,torch]'
logos compare --family mixed --extra torch --report artifacts/torch.json
python -m pip install -e '.[research,pysr]'
logos compare --family mixed --extra pysr --report artifacts/pysr.json
```

The PyTorch control uses a two-hidden-layer CPU MLP and 500 Adam steps. PySR uses ten iterations of serial symbolic regression. First use may download Julia and compile packages. These external fits have their own training budgets. The symbolic proposal cap only applies to Logos. Record initialization cost separately before comparing speed. Parameter or AST bytes alone exclude deployment dependencies.
