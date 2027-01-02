"""Decision 019 product controls using the sealed evaluation workflow."""

from dataclasses import asdict
import json
import math
import os
from pathlib import Path
import platform
import random
import secrets
import subprocess
import sys
import tempfile
import time

import numpy as np
import scipy

from experiments.run_locked_transfer import ROOT, digest, grade, samples, verify, write
from logos.contracts import DevelopmentTask, QualityGate
from logos.dsl import parse
from logos.evaluation import rmse
from logos.fitting import FitStats, fit
from logos.symbolic import search
from logos.transfer import BUDGET

ARMS = "BHO"
GRID = (1, 2, 3, 4, 5)
GATES = {"clean": 1e-8, "noisy": 0.12}
NOISE = 0.06


def generate(seed, draws_per_frequency=12):
    rng = random.Random(seed)
    frequencies = [k for k in (2, 3, 4) for _ in range(draws_per_frequency)]
    rng.shuffle(frequencies)
    development, assessment = [], {}
    for draw, frequency in enumerate(frequencies, 1):
        amplitude = rng.uniform(0.75, 1.5)
        xs = rng.sample(range(-2000, 2001), 128)
        xs += rng.sample(list(range(-4000, -2099)) + list(range(2100, 4001)), 32)
        points = [(i/1000, amplitude*(i/1000)**2*math.sin(frequency*i/1000)) for i in xs]
        for condition, limit in GATES.items():
            key = f"p{len(development)+1:03d}"
            visible = [(x, y+rng.gauss(0, NOISE) if condition == "noisy" else y)
                       for x, y in points[:96]]
            development.append(dict(task_id=key, train=visible[:64], dev=visible[64:],
                                    gate=limit, supplied_frequency=frequency))
            assessment[key] = dict(family="product", seed=draw, condition=condition,
                                   frequency=frequency, interpolation=points[96:128],
                                   extrapolation=points[128:])
    return development, assessment


def product_term(frequency):
    if type(frequency) is not int or frequency not in GRID:
        raise ValueError("product frequency is outside the declared integer grid")
    x = {"var": "x"}
    return parse({"op": "mul", "args": [
        {"op": "square", "args": [x]},
        {"op": "sin", "args": [{"op": "mul", "args": [{"const": frequency}, x]}]},
    ]})


def product_search(task, gate, frequencies, budget=BUDGET):
    start = time.monotonic()
    x = np.array([point.x for point in task.train])
    y = np.array([point.y for point in task.train])
    stats = FitStats()
    trials, accepted = [], None
    stop = "search_exhausted"
    for frequency in frequencies:
        if len(trials) >= budget.max_evaluations:
            stop = "evaluation_budget"
            break
        if time.monotonic()-start >= budget.max_wall_seconds:
            stop = "wall_budget"
            break
        row = dict(attempt=len(trials)+1, frequency=frequency)
        trials.append(row)
        try:
            term = product_term(frequency)
            column = np.array([[term.evaluate(point.x)] for point in task.train])
            expression = fit((term,), column, x, y, stats, refine=False)
            train, dev = rmse(expression, task.train), rmse(expression, task.dev)
            eligible = gate.passes(train, dev)
            row.update(train_rmse=train, dev_rmse=dev, eligible=eligible,
                       expression=expression.to_dict())
            if eligible:
                accepted = expression.to_dict()
                stop = "quality_gate"
                break
        except (ValueError, ArithmeticError, np.linalg.LinAlgError) as exc:
            row["failure"] = str(exc)
    return dict(candidate=accepted, accepted=accepted is not None, stop=stop,
                elapsed_ms=(time.monotonic()-start)*1000, trials=trials,
                diagnostics=asdict(stats))


def basis_search(task, gate):
    run = search(task, budget=BUDGET, gate=gate, stop_first=True)
    result = run.search
    run.diagnostics.pop("training_feedback", None)
    return dict(candidate=result.best.expression.to_dict() if result.passed_gate else None,
                accepted=result.passed_gate, stop=result.stop_reason, trials=run.trials,
                elapsed_ms=result.elapsed_seconds*1000, diagnostics=run.diagnostics)


def worker(records):
    rows = []
    for index, record in enumerate(records):
        task = DevelopmentTask(record["task_id"], samples(record["train"]), samples(record["dev"]))
        gate = QualityGate(record["gate"])
        shift = index % len(ARMS)
        for arm in ARMS[shift:] + ARMS[:shift]:
            if arm == "B":
                outcome = basis_search(task, gate)
            elif arm == "H":
                outcome = product_search(task, gate, GRID)
            else:
                outcome = product_search(task, gate, (record["supplied_frequency"],))
            rows.append(dict(arm=arm, task_id=task.task_id, **outcome))
    return {"runs": rows}


def assess(output, assessment):
    for row in output["runs"]:
        if row["accepted"]:
            row["formula"] = parse(row["candidate"]).render()
            if row["arm"] == "H":
                row["frequency_correct"] = (
                    row["trials"][-1]["frequency"] == assessment[row["task_id"]]["frequency"]
                )
        elif row["arm"] == "H":
            row["frequency_correct"] = False
    grade(output, assessment, ARMS, GATES)


def main():
    seed = secrets.randbits(128)
    private = Path(tempfile.mkdtemp(prefix="logos-product-"))
    development, assessment = generate(seed)
    dev_file, test_file = private/"development.json", private/"assessment.json"
    write(dev_file, development)
    write(test_file, assessment)
    del development, assessment
    source = [Path(__file__).resolve(), ROOT/"experiments/run_locked_transfer.py",
              ROOT/"docs/decisions/019-product-structure-controls.md",
              *sorted((ROOT/"src/logos").glob("*.py"))]
    sealed_paths = [dev_file, test_file, *source]
    hashes = {str(path): digest(path) for path in sealed_paths}
    base = subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip()
    manifest = private/"manifest.json"
    write(manifest, dict(seed=seed, source_and_partition_sha256=hashes, base_commit=base,
                         grid=GRID, gates=GATES, noise=NOISE, budget=asdict(BUDGET)))
    commitment = digest(manifest)
    verify(sealed_paths, hashes)
    candidates = private/"candidates.json"
    with dev_file.open() as inputs, candidates.open("x") as outputs, (private/"worker.log").open("x") as errors:
        env = {**os.environ, "PYTHONPATH": os.pathsep.join((str(ROOT), str(ROOT/"src")))}
        subprocess.run([sys.executable, "-m", "experiments.run_product_structure", "--worker"],
                       cwd=tempfile.gettempdir(), env=env, stdin=inputs, stdout=outputs,
                       stderr=errors, check=True)
    candidate_digest = digest(candidates)
    verify(sealed_paths, hashes)
    if digest(manifest) != commitment:
        raise ValueError("sealed manifest changed during search")
    output = read_json(candidates)
    assess(output, read_json(test_file))
    if digest(candidates) != candidate_digest or digest(manifest) != commitment:
        raise ValueError("frozen files changed during assessment")
    output.update(schema=1, kind="product_structure", public=True, locked=True, arms=ARMS,
                  grid=GRID, gates=GATES, noise=NOISE, budget=asdict(BUDGET),
                  base_commit=base, suite_commitment=commitment, candidate_sha256=candidate_digest,
                  source_sha256={p.name: hashes[str(p)] for p in source},
                  python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__)
    folder = ROOT/"artifacts/product_structure"
    folder.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=folder, mode="w", delete=False) as out:
        json.dump(output, out, allow_nan=False)
        out.write("\n")
    Path(out.name).replace(folder/"trace.json")
    for arm in ARMS:
        rows = [r for r in output["runs"] if r["arm"] == arm]
        print(arm, sum(r["solved"] for r in rows), "/", len(rows),
              "proposals", sum(len(r["trials"]) for r in rows))
    print(f"Private evaluation files retained in {private}")


def read_json(path):
    return json.loads(path.read_text())


if __name__ == "__main__":
    if sys.argv[1:] == ["--worker"]:
        json.dump(worker(json.load(sys.stdin)), sys.stdout, allow_nan=False)
    else:
        main()
