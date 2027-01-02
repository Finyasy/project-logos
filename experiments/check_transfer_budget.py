"""Post-hoc control. Give scratch search more proposals on the same compositions."""

from dataclasses import asdict
import json
from pathlib import Path

from logos.contracts import Budget
from logos.symbolic import search
from logos.transfer import assess, data, targets


def main():
    root = Path("artifacts/transfer_e")
    original = json.loads((root / "summary.json").read_text())
    budget = Budget(100, 5)
    runs = []
    for seed in original["seeds"]:
        functions, _, _ = targets(seed)
        suite = data("composition", functions["composition"], seed)
        run = search(suite.development, seed=seed, budget=budget, stop_first=True)
        row = assess(run, suite)
        row["arm"] = "A"
        runs.append(row)
    (root / "sensitivity.json").write_text(json.dumps(
        dict(post_hoc=True, budget=asdict(budget), runs=runs), allow_nan=False))
    print("Solved", sum(r["solved"] for r in runs), "of", len(runs))
    print("Attempts", [len(r["trials"]) for r in runs])


if __name__ == "__main__":
    main()
