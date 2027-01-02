"""Run the paired, sealed Decision 023 comparison under a common CPU budget."""

import argparse
from bisect import bisect_right
import json
import os
from pathlib import Path
import platform
import random
import secrets
import subprocess
import tempfile
import time

import numpy as np
import scipy

from experiments.external_replay_bundle import prepare
from experiments.run_external_baselines import LIMITS, Worker, assess
from experiments.run_locked_transfer import ROOT, digest, verify, write
from experiments.run_offgrid_product import EDGES, GATES, NOISE, generate

ARMS = ("logos_product", "pysr")
BRACKET_ARMS = {"logos_single": 1, "logos_top_two": 2, "pysr_single": 1, "pysr_top_two": 2}
GAP_THRESHOLDS = (0.03, 0.06, 0.12, 0.24)
SOURCES = [
    Path(__file__).resolve(), ROOT/"docs/decisions/023-offgrid-product-pysr.md",
    *[ROOT/"experiments"/name for name in (
        "run_offgrid_product.py", "run_product_structure.py", "run_locked_transfer.py",
        "run_external_baselines.py", "external_baseline_worker.py",
        "external_replay_bundle.py", "replay_external_model.py",
    )],
    *sorted((ROOT/"src/logos").glob("*.py")),
]


def suite(seed, draws):
    raw, assessment = generate(seed, draws_per_bin=draws)
    tasks = [
        dict(id=r["task_id"], train=r["train"], dev=r["dev"], gate=r["gate"], seed=23000+index)
        for index, r in enumerate(raw)
    ]
    random.Random(seed ^ 23000).shuffle(tasks)
    for task in tasks:
        hidden = assessment[task["id"]]
        hidden.update(bin=bisect_right(EDGES, hidden["frequency"])-1, gate=task["gate"])
    return tasks, assessment


def pair_runs(workers, tasks, seconds, bracket_limits, rules=None):
    rules = rules or {}
    arms = tuple(workers)
    rows = []
    for index, task in enumerate(tasks):
        shift = index % len(arms)
        order = arms[shift:] + arms[:shift]
        for arm in order:
            row = workers[arm].fit(dict(task, parent_deadline_only=True,
                                        bracket_limit=bracket_limits.get(arm, 1), **rules.get(arm, {})), seconds)
            rows.append(dict(row, arm=arm))
    return rows


def grade(rows, held, bundles):
    for row in rows:
        hidden = held[row["task"]]
        frequency = hidden["frequency"]
        row.update(frequency_bin=hidden["bin"], draw=hidden["seed"])
        if row.get("bracket") is not None:
            lo, hi = row["bracket"]
            row["inside_bracket"] = lo <= frequency <= hi
        if row.get("refined_frequency") is not None:
            row["refined_frequency_error"] = abs(row["refined_frequency"]-frequency)
        if "diagnostics" in row:
            row["proposals"] = len(row["attempts"])
            for counter in ("linear_solves", "nonlinear_calls", "optimizer_steps", "unfinished"):
                row[counter] = row["diagnostics"][counter]
            refinements = [attempt for attempt in row["attempts"] if attempt["kind"] == "refined"]
            row["refinements"] = [
                dict(attempt, contains_truth=attempt["bounds"][0] <= frequency <= attempt["bounds"][1])
                for attempt in refinements
            ]
            native = [attempt["native_evaluations"] for attempt in refinements
                      if "native_evaluations" in attempt]
            if native:
                row["native_evaluations"] = sum(native)
            failures = [attempt["failure"] for attempt in refinements if "failure" in attempt]
            if failures:
                row["refinement_failure"] = "; ".join(failures)
    assess(rows, held, bundles, export=True)
    return rows


def solve_difference(rows, condition, *, arms=ARMS, resamples=5000):
    selected = [r for r in rows if r["arm"] in arms and (condition == "all" or r["condition"] == condition)]
    groups, solves = {}, {}
    for row in selected:
        solves.setdefault((row["frequency_bin"], row["draw"], row["condition"]), {})[row["arm"]] = row["solved"]
    wins = losses = ties = 0
    for (bin_id, draw, _), pair in solves.items():
        diff = int(pair[arms[0]])-int(pair[arms[1]])
        groups.setdefault(bin_id, {}).setdefault(draw, []).append(diff)
        wins += diff == 1
        losses += diff == -1
        ties += diff == 0
    rng = random.Random(2323)
    clusters = [tuple(map(sum, draws.values())) for draws in groups.values()]
    total = len(solves)
    bootstrap = sorted(sum(sum(rng.choices(bin_values, k=len(bin_values))) for bin_values in clusters)
                       for _ in range(resamples))
    lo, hi = np.percentile(bootstrap, [2.5, 97.5])
    return dict(logos_only=wins, pysr_only=losses, ties=ties,
                difference_pp=100*(wins-losses)/total, interval_pp=[100*lo/total, 100*hi/total])


def completed(row, required_brackets, *, native=False):
    if row["stop"] in ("hard_timeout", "worker_error"):
        return False
    if required_brackets == 0:
        return True
    return sum(t["kind"] == "refined" and "dev_rmse" in t
               and (not native or "native_evaluations" in t)
               for t in row.get("attempts", ())) == required_brackets


def verify_shared_starts(rows):
    common = {}
    for row in rows:
        for slot, trial in enumerate(row.get("refinements", ()), 1):
            bounds = trial["bounds"]
            previous = common.setdefault((row["task"], slot), bounds)
            if previous != bounds:
                raise ValueError("arms chose different brackets under the shared grid policy")


def adaptive_complete(row):
    return completed(row, 1+int(row.get("expansion_requested", False)),
                     native=row["arm"].startswith("pysr"))


def tune_expansion(workers, seconds, bundles, private):
    tasks, held = suite(26206, draws=6)
    limits = dict.fromkeys(workers, 2)
    scores = {arm: [] for arm in workers}
    for trigger in (False, True):
        for gap in GAP_THRESHOLDS:
            rule = dict(adaptive_gap=gap, expand_on_rejection=trigger)
            rows = pair_runs(workers, tasks, seconds, limits, dict.fromkeys(workers, rule))
            write(private/f"tuning-{int(trigger)}-{gap}.json", rows)
            completions = {arm: sum(r["arm"] == arm and adaptive_complete(r) for r in rows)
                           for arm in workers}
            grade(rows, held, bundles)
            for arm in workers:
                results = [r for r in rows if r["arm"] == arm]
                scores[arm].append(dict(**rule, completed=completions[arm],
                                        replay_verified=sum(r["replay_verified"] for r in results),
                                        solves=sum(r["solved"] for r in results),
                                        second_attempts=sum(len(r.get("refinements", ())) == 2 for r in results)))
    rules = {}
    for arm, candidates in scores.items():
        feasible = [r for r in candidates if r["completed"] == r["replay_verified"] == len(tasks)]
        if not feasible:
            raise RuntimeError(f"no adaptive configuration completed tuning for {arm}")
        winner = min(feasible, key=lambda r: (-r["solves"], r["second_attempts"],
                                               r["expand_on_rejection"], r["adaptive_gap"]))
        rules[arm] = {key: winner[key] for key in ("adaptive_gap", "expand_on_rejection")}
    print(f"Frozen adaptive rules: {rules}", flush=True)
    return dict(tasks=len(tasks), scores=scores, rules=rules)


def run(*, shared_skeleton=False, bracket_ablation=False, adaptive=False):
    bracket_ablation = bracket_ablation or adaptive
    shared_skeleton = shared_skeleton or bracket_ablation
    decision = 26 if adaptive else 25 if bracket_ablation else 24 if shared_skeleton else 23
    kind = {23: "offgrid_pysr", 24: "shared_product_pysr", 25: "product_bracket_ablation",
            26: "adaptive_product_brackets"}[decision]
    sources = list(SOURCES)
    if shared_skeleton:
        sources.extend([ROOT/"docs/decisions/024-shared-product-skeleton.md",
                        ROOT/"experiments/shared_product_optimizer.jl"])
    if bracket_ablation:
        sources.append(ROOT/"docs/decisions/025-top-two-product-brackets.md")
    if adaptive:
        sources.append(ROOT/"docs/decisions/026-adaptive-product-brackets.md")
    parent = ROOT/"artifacts"/f"{kind}_private"
    parent.mkdir(parents=True, exist_ok=True)
    private = Path(tempfile.mkdtemp(prefix="run-", dir=parent))
    print(f"Private Decision {decision:03d} files: {private}", flush=True)
    workers = {arm: Worker(arm, None, private) for arm in ARMS}
    if shared_skeleton:
        workers["pysr"] = Worker("pysr_fixed", None, private)
    limits = BRACKET_ARMS if bracket_ablation else {}
    if bracket_ablation:
        workers = {arm: Worker("pysr_fixed" if arm.startswith("pysr") else "logos_product",
                               None, private) for arm in limits}
    bundles = {"expression": prepare(private/"runtime", "expression")}
    try:
        for arm, worker in workers.items():
            worker.launch()
            print(f"{arm}: ready and warm", flush=True)
        development, dev_held = suite(26216 if adaptive else 26180+decision, draws=2)
        calibration = []
        deadline = None
        for seconds in LIMITS:
            rows = pair_runs(workers, development, seconds, limits)
            complete = {
                arm: sum(r["arm"] == arm and completed(r, limits.get(arm, int(shared_skeleton and arm == "pysr")),
                                                       native=arm.startswith("pysr")) for r in rows)
                for arm in workers
            }
            write(private/f"calibration-{seconds}s.json", rows)
            calibration.append(dict(seconds=seconds, completed=complete,
                                    rows=grade(rows, dev_held, bundles)))
            print(f"Development {seconds}s: {complete}", flush=True)
            if all(n == len(development) for n in complete.values()):
                deadline = seconds
                break
        if deadline is None:
            write(private/"calibration.json", calibration)
            raise RuntimeError("no deadline completed the development suite")
        rules, tuning = {}, None
        if adaptive:
            adaptive_workers = {arm: Worker(engine, None, private) for arm, engine in
                                (("logos_adaptive", "logos_product"), ("pysr_adaptive", "pysr_fixed"))}
            workers.update(adaptive_workers)
            for worker in adaptive_workers.values():
                worker.launch()
            tuning = tune_expansion(adaptive_workers, deadline, bundles, private)
            write(private/"tuning.json", tuning)
            rules = tuning["rules"]
            limits = {**limits, **dict.fromkeys(adaptive_workers, 2)}
            checks = pair_runs(adaptive_workers, development, deadline, limits, rules)
            write(private/"selected-budget-check.json", checks)
            if not all(adaptive_complete(row) for row in checks):
                raise RuntimeError("selected adaptive configuration failed the budget check")
            calibration[-1]["completed"].update(dict.fromkeys(adaptive_workers, len(development)))
            calibration[-1]["rows"].extend(grade(checks, dev_held, bundles))
        write(private/"calibration.json", calibration)
        print(f"Sealing fresh locked suite at {deadline}s per arm per task", flush=True)
        seed = secrets.randbits(128)
        locked, hidden = suite(seed, draws=8)
        visible_path, hidden_path = private/"visible.json", private/"assessment.json"
        write(visible_path, locked)
        write(hidden_path, hidden)
        del locked, hidden
        julia = Path(os.environ["PYTHON_JULIAPKG_PROJECT"])
        paths = [visible_path, hidden_path, private/"calibration.json",
                 julia/"Project.toml", julia/"Manifest.toml", *sources]
        if adaptive:
            paths.extend([private/"tuning.json", private/"selected-budget-check.json",
                          *sorted(private.glob("tuning-*.json"))])
        checks = {str(path): digest(path) for path in paths}
        base = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True, cwd=ROOT).strip()
        pysr_worker = workers["pysr_single" if bracket_ablation else "pysr"]
        versions = dict(python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__,
                        **pysr_worker.starts[-1]["versions"])
        manifest = private/"manifest.json"
        write(manifest, dict(seed=seed, files=checks, base_commit=base, seconds=deadline,
                             versions=versions, gates=GATES, edges=EDGES, noise=NOISE,
                             shared_skeleton=shared_skeleton, bracket_limits=limits, adaptive_rules=rules))
        commitment = digest(manifest)
        verify(paths, checks)
        frozen = private/"candidates.json"
        write(frozen, pair_runs(workers, json.loads(visible_path.read_text()), deadline, limits, rules))
        candidate_sha256 = digest(frozen)
        verify([*paths, manifest], {**checks, str(manifest): commitment})
        start = time.monotonic()
        rows = grade(json.loads(frozen.read_text()), json.loads(hidden_path.read_text()), bundles)
        if shared_skeleton:
            verify_shared_starts(rows)
        assessment_ms = (time.monotonic()-start)*1000
        verify([*paths, manifest, frozen], {**checks, str(manifest): commitment, str(frozen): candidate_sha256})
        conditions = ("all", *GATES)
        pairs = {condition: solve_difference(rows, condition) for condition in conditions} if not bracket_ablation else {
            fitter: {condition: solve_difference(rows, condition, arms=(f"{fitter}_top_two", f"{fitter}_single"))
                     for condition in conditions} for fitter in ("logos", "pysr")
        }
        if adaptive:
            pairs = {
                fitter: {
                    control: {condition: solve_difference(rows, condition,
                                                           arms=(f"{fitter}_adaptive", f"{fitter}_{control}"))
                              for condition in conditions}
                    for control in ("single", "top_two")
                } for fitter in ("logos", "pysr")
            }
        report = dict(schema=1, public=True, locked=True, kind=kind, rows=rows,
                      seconds=deadline, edges=EDGES, gates=GATES, pairs=pairs, calibration=calibration,
                      startups={arm: worker.starts for arm, worker in workers.items()},
                      versions=versions, base_commit=base, assessment_ms=assessment_ms,
                      suite_commitment=commitment, candidate_sha256=candidate_sha256)
        if adaptive:
            report["tuning"] = tuning
        folder = ROOT/"artifacts"/kind
        folder.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=folder, mode="w", delete=False) as temp:
            json.dump(report, temp, allow_nan=False)
            temp.write("\n")
        Path(temp.name).replace(folder/"trace.json")
        for arm in workers:
            results = [r for r in rows if r["arm"] == arm]
            print(f"{arm}: {sum(r['solved'] for r in results)}/{len(results)} locked solves", flush=True)
        print(pairs, flush=True)
    finally:
        for worker in workers.values():
            worker.stop()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--shared-skeleton", action="store_true", help="run Decision 024")
    group.add_argument("--bracket-ablation", action="store_true", help="run Decision 025")
    group.add_argument("--adaptive-brackets", action="store_true", help="run Decision 026")
    args = parser.parse_args()
    run(shared_skeleton=args.shared_skeleton, bracket_ablation=args.bracket_ablation,
        adaptive=args.adaptive_brackets)
