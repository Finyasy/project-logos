# Running the public pilot

From the repository root:

```bash
PYTHONPATH=src python -m logos --store artifacts/skills demo --seed 42 --max-evaluations 2000
PYTHONPATH=src python -m logos --store artifacts/skills skills list
PYTHONPATH=src python -m unittest discover -s tests -v
```

An optional CLI `--report` path writes a JSON run result. Keep generated artifacts out of source control. The sample data are public, synthetic, and reproducible. Do not use the public demo to claim generalization across task families.
