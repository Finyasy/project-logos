"""Write a compact report for three seeds. Keep complete traces under artifacts/."""

import json
from pathlib import Path
import subprocess
import sys


def run(*args):
    path = Path("artifacts/pilot") / ("_".join(args) + ".json")
    subprocess.run([sys.executable, "-m", "logos", *args, "--report", str(path)],
                   check=True, stdout=subprocess.DEVNULL)
    return json.loads(path.read_text())


def main():
    census = run("census")
    for k in ("shared_matrix_seconds", "batched_control_seconds"):
        census.pop(k)
    summary = {"census": census, "comparisons": []}
    for seed in ("42", "43", "44"):
        for family in ("mixed", "offgrid", "outside"):
            extra = ["--refine"] if family == "offgrid" else []
            report = run("compare", "--family", family, "--seed", seed, *extra)
            for row in report["results"]:
                summary["comparisons"].append({
                    "task": family, "seed": int(seed), "method": row["method"],
                    "accepted": row["accepted"], "first_success": row.get("first_success"),
                    "dev_rmse": row["dev"]["rmse"], "ood_rmse": row["extrapolation"]["rmse"],
                })
    print(json.dumps(summary, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
