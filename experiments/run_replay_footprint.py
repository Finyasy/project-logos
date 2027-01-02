"""Audit verified replay footprints on the original Decision 021 artifacts."""

import argparse
import hashlib
import json
import math
from pathlib import Path
import platform
import subprocess
import sys
import tempfile

from experiments.external_replay_bundle import PYTHON, ROOT, invoke, prepare, verify_isolation

OUTPUT = ROOT/"artifacts/replay_footprint"
BASELINE = ROOT/"artifacts/external_baselines/trace.json"
VARIANTS = {"adaptive_original": "adaptive", "adaptive_slim": "adaptive", "torch": "torch"}
SPLITS = ("interpolation", "extrapolation")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def compact(model):
    return json.dumps(model, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def check_files(checks):
    for path, expected in checks.items():
        if sha(path) != expected:
            raise ValueError(f"Decision 021 commitment mismatch for {path.name}")


def frozen_inputs(source, baseline):
    manifest = read(source/"manifest.json")
    archive = source/"runtime"
    hashes = manifest["hashes"]
    entry = hashes[str(ROOT/"experiments/replay_external_model.py")]
    checks = {
        source/"manifest.json": baseline["suite_commitment"],
        source/"candidates.json": baseline["candidate_sha256"],
        source/"assessment.json": hashes[str(source/"assessment.json")],
        archive/"expression/app/replay.py": entry,
        archive/"mlp/app/replay.py": entry,
        archive/"expression/app/logos/dsl.py": hashes[str(ROOT/"src/logos/dsl.py")],
    }
    check_files(checks)
    public = {(row["arm"], row["task"]): row for row in baseline["rows"]}
    assessment = read(source/"assessment.json")
    cases = {arm: [] for arm in ("adaptive", "torch")}
    for row in read(source/"candidates.json"):
        arm, task = row["arm"], row["task"]
        if arm in cases:
            recorded, held = public[(arm, task)], assessment[task]
            if (row["artifact"] != recorded["model"] or row["accepted"] != recorded["accepted"]
                    or recorded["gate"] != held["gate"] or not recorded["replay_verified"]):
                raise ValueError(f"frozen model or evaluation metadata differs for {arm}/{task}")
            cases[arm].append((row, recorded, held))
    if any(len(group) != 18 or len({r["task"] for r, _, _ in group}) != 18
           for group in cases.values()):
        raise ValueError("expected the original 18 uniquely paired cases per arm")
    return cases, checks


def jobs_for(cases):
    jobs = []
    for row, _, held in cases:
        for points in (row["probe_x"], *([x for x, _ in held[split]] for split in SPLITS)):
            jobs.append(dict(artifact=row["artifact"], points=points))
    return jobs


def verify_case(row, recorded, held, predictions):
    if any(abs(a-b) > 1e-9 for a, b in zip(predictions[0], row["probe_y"], strict=True)):
        raise ValueError(f"native probe changed for {row['arm']}/{row['task']}")
    errors = {}
    for split, observed in zip(SPLITS, predictions[1:], strict=True):
        labels = [y for _, y in held[split]]
        rmse = math.sqrt(math.fsum((a-b)**2 for a, b in zip(observed, labels, strict=True))/len(labels))
        name = f"{split}_rmse"
        if rmse != recorded[name]:
            raise ValueError(f"{split} error changed for {row['arm']}/{row['task']}")
        errors[name] = rmse
    solved = row["accepted"] and all(value <= held["gate"] for value in errors.values())
    if solved != recorded["solved"]:
        raise ValueError(f"locked outcome changed for {row['arm']}/{row['task']}")
    return dict(task=row["task"], family=held["family"], condition=held["condition"],
                verified_points=sum(map(len, predictions)), solved=solved, **errors)


def measure(variant, cases, source_app, run_dir):
    kind = cases[0][0]["artifact"]["kind"]
    jobs = jobs_for(cases)
    executable, entry, footprint = prepare(run_dir/variant, kind, source_app=source_app, jobs=jobs)
    if footprint["staged_bytes"] is None:
        raise RuntimeError(f"{variant} staging failed: {footprint['staged_failure']}")
    bundle = entry.parent.parent
    if sha(executable) != sha(PYTHON):
        raise ValueError("staged interpreter differs from the common host executable")
    staged = invoke(executable, entry, jobs, inventory=True)
    verify_isolation(bundle, staged)
    if any("predictions" not in result for result in staged["results"]):
        raise ValueError(f"{variant} failed to replay a frozen split")
    predictions = [r["predictions"] for r in staged["results"]]
    files = {str(p.relative_to(bundle)): p.stat().st_size for p in bundle.rglob("*") if p.is_file()}
    rows = []
    for index, (row, recorded, held) in enumerate(cases):
        result = verify_case(row, recorded, held, predictions[index*3:index*3+3])
        artifact = compact(row["artifact"])
        if len(artifact) != recorded["artifact_bytes"]:
            raise ValueError("frozen artifact serialization size changed")
        result.update(variant=variant, artifact_bytes=len(artifact),
                      artifact_sha256=hashlib.sha256(artifact).hexdigest(),
                      staged_bytes=footprint["staged_bytes"]+len(artifact))
        rows.append(result)
    return rows, files, predictions


def run(source):
    baseline_digest = sha(BASELINE)
    baseline = read(BASELINE)
    cases, checks = frozen_inputs(source, baseline)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    run_dir = Path(tempfile.mkdtemp(prefix="verified-", dir=OUTPUT))
    predictions, inventories, rows = {}, {}, []
    for variant, arm in VARIANTS.items():
        original = source/"runtime"/("mlp" if arm == "torch" else "expression")/"app"
        selected_source = None if variant == "adaptive_slim" else original
        results, files, values = measure(variant, cases[arm], selected_source, run_dir)
        rows.extend(results)
        inventories[variant] = files
        predictions[variant] = values
        print(f"{variant}: {sum(files.values()):,} staged bundle bytes before model", flush=True)
    if predictions["adaptive_original"] != predictions["adaptive_slim"]:
        raise ValueError("slim Adaptive E predictions differ from archived replay")
    check_files({**checks, BASELINE: baseline_digest})
    for arm, group in cases.items():
        model_dir = run_dir/"models"/arm
        model_dir.mkdir(parents=True)
        for row, _, _ in group:
            (model_dir/f"{row['task']}.json").write_bytes(compact(row["artifact"]))
    report = dict(schema=1, kind="replay_footprint", public=True, rows=rows, files=inventories,
                  python=sys.version.split()[0], interpreter_sha256=sha(PYTHON), platform=platform.platform(),
                  base_commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                  source_suite=baseline["suite_commitment"], source_candidates=baseline["candidate_sha256"],
                  baseline_sha256=baseline_digest, bundle_dir=run_dir.name,
                  exact_adaptive_prediction_match=True, os_libraries_excluded=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=OUTPUT, delete=False) as temp:
        json.dump(report, temp, allow_nan=False)
        temp.write("\n")
    Path(temp.name).replace(OUTPUT/"trace.json")
    print(f"Verified {len(rows)} bundle/model pairs. Replay bundles and frozen artifacts: {run_dir}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-run", type=Path, required=True, help="private Decision 021 run directory")
    run(parser.parse_args().source_run.absolute())
