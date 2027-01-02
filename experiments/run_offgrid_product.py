"""Decision 020 off-grid frequency controls with sealed assessment."""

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

IMPORT_START = time.monotonic()

import numpy as np
import scipy

from experiments.run_locked_transfer import ROOT, digest, grade, samples, verify, write
from experiments.run_product_structure import GATES, GRID, NOISE
from logos.contracts import DevelopmentTask, QualityGate
from logos.dsl import parse
from logos.evaluation import rmse
from logos.fitting import FitStats, _optimize, solve
from logos.symbolic import search
from logos.transfer import BUDGET

ARMS = "BHRO"
EDGES = (0.8, 1.5, 2.5, 3.5, 4.5, 5.2)


def generate(seed, draws_per_bin=8):
    rng = random.Random(seed)
    frequencies = []
    for lo, hi in zip(EDGES, EDGES[1:]):
        for _ in range(draws_per_bin):
            frequency = rng.uniform(lo, hi)
            while abs(frequency-round(frequency)) < 0.05:
                frequency = rng.uniform(lo, hi)
            frequencies.append(frequency)
    rng.shuffle(frequencies)
    records, held = [], {}
    for index, frequency in enumerate(frequencies, 1):
        amplitude = rng.uniform(0.75, 1.5)
        inside = rng.sample(range(-2000, 2001), 128)
        outside = rng.sample(list(range(-4000, -2099)) + list(range(2100, 4001)), 32)
        xs = [i/1000 for i in inside + outside]
        points = [(x, amplitude*x*x*math.sin(frequency*x)) for x in xs]
        for condition, limit in GATES.items():
            task_id = f"o{len(records)+1:03d}"
            visible = [(x, y+rng.gauss(0, NOISE) if condition == "noisy" else y)
                       for x, y in points[:96]]
            records.append(dict(task_id=task_id, train=visible[:64], dev=visible[64:96],
                                gate=limit, supplied_frequency=frequency))
            held[task_id] = dict(family="offgrid_product", seed=index, condition=condition,
                                 frequency=frequency, interpolation=points[96:128], extrapolation=points[128:])
    return records, held


def expression_for(amplitude, frequency):
    x = {"var": "x"}
    return parse({"op": "mul", "args": [
        {"fit": float(amplitude)},
        {"op": "mul", "args": [
            {"op": "square", "args": [x]},
            {"op": "sin", "args": [{"op": "mul", "args": [{"fit": float(frequency)}, x]}]},
        ]},
    ]})


def product_search(task, gate, frequencies, *, refine=False, budget=BUDGET, refiner=None, bracket_limit=1,
                   adaptive_gap=None, expand_on_rejection=False):
    if bracket_limit not in (1, 2):
        raise ValueError("expected one or two refinement brackets")
    start = time.monotonic()
    x = np.array([point.x for point in task.train])
    y = np.array([point.y for point in task.train])
    envelope = x*x
    stats = FitStats()
    trials = []
    grid_ranks = []
    grid_winner = refined_winner = None
    stop = "search_exhausted"

    def has_budget():
        nonlocal stop
        if len(trials) >= budget.max_evaluations:
            stop = "evaluation_budget"
            return False
        if time.monotonic()-start >= budget.max_wall_seconds:
            stop = "wall_budget"
            return False
        return True

    def column(frequency):
        return (envelope*np.sin(frequency*x)).reshape(-1, 1)

    def score_proposal(row, frequency, amplitude=None):
        if amplitude is None:
            amplitude = float(solve(column(frequency), y, stats)[0])
        candidate = expression_for(amplitude, frequency)
        train, dev = rmse(candidate, task.train), rmse(candidate, task.dev)
        eligible = gate.passes(train, dev)
        row.update(frequency=frequency, amplitude=amplitude, train_rmse=train, dev_rmse=dev,
                   eligible=eligible)
        return candidate

    for frequency in frequencies:
        if not has_budget():
            break
        trial = dict(attempt=len(trials)+1, kind="grid", frequency=frequency)
        trials.append(trial)
        try:
            candidate = score_proposal(trial, frequency)
            grid_ranks.append((trial["train_rmse"], frequency, trial["amplitude"]))
            if trial["eligible"] and grid_winner is None:
                grid_winner = (candidate, frequency)
                if not refine:
                    break
        except (ValueError, ArithmeticError, np.linalg.LinAlgError) as exc:
            trial["failure"] = str(exc)

    starts = sorted(grid_ranks)[:bracket_limit] if refine and len(trials) == len(frequencies) else ()
    normalized_gap, expansion_reason = None, None
    if adaptive_gap is not None and len(starts) == 2:
        target_rms = np.linalg.norm(y)/math.sqrt(len(y))
        normalized_gap = float((starts[1][0]-starts[0][0])/max(target_rms, 1e-12))
    for rank, (_, center, initial_amplitude) in enumerate(starts, 1):
        if rank == 2 and adaptive_gap is not None:
            near = normalized_gap <= adaptive_gap
            rejected = expand_on_rejection and refined_winner is None
            if not near and not rejected:
                expansion_reason = "not_triggered"
                break
            expansion_reason = "gap_and_rejection" if near and rejected else "gap" if near else "first_rejected"
        if not has_budget():
            break
        bracket = (center-0.5, center+0.5)
        trial = dict(attempt=len(trials)+1, kind="refined", center=center, bounds=bracket,
                     bracket_rank=rank)
        trials.append(trial)

        def residual(parameters):
            stats.nonlinear_calls += 1
            matrix = column(parameters[0])
            return matrix @ solve(matrix, y, stats) - y

        try:
            if refiner is None:
                estimate = float(_optimize(residual, center, bracket, stats)[0])
                trial["refined_frequency"] = estimate
                candidate = score_proposal(trial, estimate)
            else:
                amplitude, estimate = refiner(x, y, center, initial_amplitude, trial)
                trial["refined_frequency"] = estimate
                candidate = score_proposal(trial, estimate, amplitude)
            if trial["eligible"]:
                selection = (trial["dev_rmse"], rank)
                if refined_winner is None or selection < refined_winner[0]:
                    refined_winner = (selection, (candidate, estimate))
        except (ValueError, ArithmeticError, np.linalg.LinAlgError) as exc:
            trial["failure"] = str(exc)

    winner = refined_winner[1] if refined_winner is not None else grid_winner
    first = next((trial for trial in trials if trial["kind"] == "refined"), {})
    if winner is not None:
        stop = "quality_gate"
    result = dict(candidate=winner[0].to_dict() if winner else None, accepted=winner is not None,
                selected_frequency=winner[1] if winner else None, bracket=first.get("bounds"),
                refined_frequency=first.get("refined_frequency"),
                selected_bracket_rank=refined_winner[0][1] if refined_winner else None,
                stop=stop, elapsed_ms=(time.monotonic()-start)*1000,
                trials=trials, diagnostics=asdict(stats))
    if adaptive_gap is not None:
        result.update(normalized_grid_gap=normalized_gap, expansion_reason=expansion_reason,
                      expansion_requested=expansion_reason not in (None, "not_triggered"))
    return result


def worker(records):
    rows = []
    for index, record in enumerate(records):
        task = DevelopmentTask(record["task_id"], samples(record["train"]), samples(record["dev"]))
        gate = QualityGate(record["gate"])
        shift = index % len(ARMS)
        for arm in ARMS[shift:] + ARMS[:shift]:
            if arm == "B":
                run = search(task, budget=BUDGET, gate=gate, refine=True, stop_first=True)
                run.diagnostics.pop("training_feedback", None)
                result = run.search
                row = dict(candidate=result.best.expression.to_dict() if result.passed_gate else None,
                           accepted=result.passed_gate, stop=result.stop_reason, trials=run.trials,
                           elapsed_ms=result.elapsed_seconds*1000, diagnostics=run.diagnostics)
            else:
                frequencies = (record["supplied_frequency"],) if arm == "O" else GRID
                row = product_search(task, gate, frequencies, refine=arm == "R")
            rows.append(dict(arm=arm, task_id=task.task_id, **row))
    return {"runs": rows}


def assess(output, held):
    for row in output["runs"]:
        truth = held[row["task_id"]]["frequency"]
        if row["arm"] == "O":
            row.pop("selected_frequency")
            for trial in row["trials"]:
                trial.pop("frequency", None)
            continue
        if row.get("selected_frequency") is not None:
            row["frequency_error"] = abs(row["selected_frequency"]-truth)
        if row.get("bracket") is not None:
            lo, hi = row["bracket"]
            row["bracket_distance"] = abs((lo+hi)/2-truth)
            row["inside_bracket"] = lo <= truth <= hi
        if row.get("refined_frequency") is not None:
            row["refined_frequency_error"] = abs(row["refined_frequency"]-truth)
    grade(output, held, ARMS, GATES)


def read(path):
    return json.loads(path.read_text())


def main():
    seed = secrets.randbits(128)
    directory = Path(tempfile.mkdtemp(prefix="logos-offgrid-"))
    records, held = generate(seed)
    dev, assay = directory/"development.json", directory/"assessment.json"
    write(dev, records)
    write(assay, held)
    del records, held
    source = [Path(__file__).resolve(), ROOT/"experiments/run_locked_transfer.py",
              ROOT/"experiments/run_product_structure.py",
              ROOT/"docs/decisions/020-offgrid-product-refinement.md",
              *sorted((ROOT/"src/logos").glob("*.py"))]
    paths = [dev, assay, *source]
    hashes = {str(path): digest(path) for path in paths}
    base = subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip()
    manifest = directory/"manifest.json"
    write(manifest, dict(seed=seed, source_and_partition_sha256=hashes, base_commit=base,
                         arms=ARMS, edges=EDGES, grid=GRID, gates=GATES, noise=NOISE,
                         budget=asdict(BUDGET)))
    commitment = digest(manifest)
    verify(paths, hashes)
    frozen = directory/"candidates.json"
    worker_start = time.monotonic()
    with dev.open() as inputs, frozen.open("x") as outputs, (directory/"worker.log").open("x") as errors:
        env = {**os.environ, "PYTHONPATH": os.pathsep.join((str(ROOT), str(ROOT/"src")))}
        subprocess.run([sys.executable, "-m", "experiments.run_offgrid_product", "--worker"],
                       cwd=tempfile.gettempdir(), env=env, stdin=inputs, stdout=outputs,
                       stderr=errors, check=True)
    worker_wall_ms = (time.monotonic()-worker_start)*1000
    frozen_digest = digest(frozen)
    verify(paths, hashes)
    if digest(manifest) != commitment:
        raise ValueError("sealed manifest changed during search")
    output = read(frozen)
    assessment_start = time.monotonic()
    assess(output, read(assay))
    assessment_ms = (time.monotonic()-assessment_start)*1000
    if digest(frozen) != frozen_digest or digest(manifest) != commitment:
        raise ValueError("frozen files changed during assessment")
    output.update(schema=1, kind="offgrid_product", public=True, locked=True, arms=ARMS,
                  grid=GRID, gates=GATES, noise=NOISE, budget=asdict(BUDGET), base_commit=base,
                  suite_commitment=commitment, candidate_sha256=frozen_digest,
                  source_sha256={p.name: hashes[str(p)] for p in source},
                  python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__,
                  worker_wall_ms=worker_wall_ms, assessment_ms=assessment_ms)
    folder = ROOT/"artifacts/offgrid_product"
    folder.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=folder, mode="w", delete=False) as out:
        json.dump(output, out, allow_nan=False)
        out.write("\n")
    Path(out.name).replace(folder/"trace.json")
    for arm in ARMS:
        rows = [r for r in output["runs"] if r["arm"] == arm]
        print(arm, sum(r["solved"] for r in rows), "/", len(rows),
              "outer proposals", sum(len(r["trials"]) for r in rows),
              "nonlinear calls", sum(r["diagnostics"]["nonlinear_calls"] for r in rows))
    print(f"Private evaluation files retained in {directory}")


if __name__ == "__main__":
    if sys.argv[1:] == ["--worker"]:
        import_ms = (time.monotonic()-IMPORT_START)*1000
        output = worker(json.load(sys.stdin))
        output["worker_import_ms"] = import_ms
        json.dump(output, sys.stdout, allow_nan=False)
    else:
        main()
