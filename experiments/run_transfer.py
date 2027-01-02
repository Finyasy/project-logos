"""Run from the repo root with PYTHONPATH=src python experiments/run_transfer.py."""

import hashlib
import json
from pathlib import Path
import subprocess

from logos.transfer import experiment, summarize


def main():
    output = Path("artifacts/transfer_e")
    output.mkdir(parents=True, exist_ok=True)
    files = sorted(Path("src/logos").glob("*.py")) + [Path(__file__)]
    report = experiment()
    report["source_sha256"] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    report["base_commit"] = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    if "failure" not in report:
        report["summary"] = summarize(report)
    (output / "trace.json").write_text(json.dumps(report, allow_nan=False) + "\n")
    if "failure" in report:
        raise SystemExit(report["failure"])
    summary = {k: v for k, v in report.items() if k not in ("sources", "runs")}
    (output / "summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n")
    print(json.dumps(summary["summary"], indent=2))


if __name__ == "__main__":
    main()
