"""Decision 016 online-memory pilot with a sealed, separate assessment."""

from dataclasses import asdict, replace
import hashlib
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

from logos.contracts import DevelopmentTask, Sample
from logos.dsl import parse
from logos.evaluation import rmse
from logos.search import CandidateResult
from logos.skills import skill_templates
from logos.symbolic import search
from logos.transfer import BUDGET, GATE

ROOT = Path(__file__).resolve().parents[1]
POLICIES = ("scratch", "replay", "templates")
STAGES = ("Affine", "Quadratic", "Periodic", "Composition", "Revisit")
STAGE_SIZE = 8
STREAMS = 3
CAPACITY = 8
MINE_EVERY = 5
TEMPLATE_CAP = 4


def samples(rows):
    return tuple(Sample(*row) for row in rows)


def target(spec, x):
    kind, a, b = spec
    if kind == "affine":
        return a*x+b
    if kind == "quadratic":
        return x*x+b
    if kind == "periodic":
        return math.sin(a*x)
    if kind == "periodic_square":
        return math.sin(a*x)**2+b
    return (2*x+1)**2+b


def generate(seed):
    rng = random.Random(seed)
    streams, keys = [], {}
    for stream in range(STREAMS):
        first = [
            [("affine", a, b) for a, b in ((2, 1), (-1, 2), (3, -1), (1, 4))]*2,
            [("quadratic", 0, c) for c in (1, 4, 9, 7)]*2,
            [("periodic", k, 0) for k in (1, 2, 3, 4)]*2,
            [("periodic_square", k, c) for k in (3, 4) for c in (2, 3)]
            + [("affine_square", 0, c) for c in (2, 3, 5, 6)],
        ]
        records, revisits = [], []
        for stage, specs in enumerate(first + [revisits]):
            if stage == 4:
                scheduled = list(specs)
            else:
                scheduled = [(spec, None) for spec in specs]
            rng.shuffle(scheduled)
            pick = set(rng.sample(range(STAGE_SIZE), 2)) if stage < 4 else set()
            for index, (spec, origin) in enumerate(scheduled):
                task_id = f"s{stream+1}-{len(records)+1:02d}"
                used = set()
                if origin:
                    used.update(keys[origin]["inputs"])
                inside = rng.sample([i for i in range(-2000, 2001) if i not in used], 128)
                outside = rng.sample([i for i in range(-4000, 4001)
                                      if abs(i) >= 2100 and i not in used], 32)
                inputs = inside + outside
                points = [(i/1000, target(spec, i/1000)) for i in inputs]
                records.append(dict(id=task_id, train=points[:64], dev=points[64:96]))
                keys[task_id] = dict(stage=stage, origin=origin, inputs=inputs,
                                     dev=points[64:96], interpolation=points[96:128],
                                     extrapolation=points[128:])
                if index in pick:
                    revisits.append((spec, task_id))
        streams.append(records)
    return streams, keys


def rounded_tree(node):
    if "fit" in node:
        return {"fit": round(node["fit"], 10)}
    if "args" in node:
        return {"op": node["op"], "args": [rounded_tree(c) for c in node["args"]]}
    return node


def stable_candidate(best, task):
    """Quantize for structural matching only after a fresh gate check."""
    expression = parse(rounded_tree(best.expression.to_dict()))
    try:
        train, dev = rmse(expression, task.train), rmse(expression, task.dev)
    except ValueError:
        return best
    return CandidateResult(expression, train, dev) if GATE.passes(train, dev) else best


class Memory:
    def __init__(self, policy):
        self.policy = policy
        self.skills = {}
        self.templates = ()
        self.insertions = 0
        self.archive = {}

    def update(self, candidate, task):
        """Use development acceptance and preserve emission/eviction events."""
        events = []
        mining_ms = 0.0
        if self.policy == "scratch" or candidate is None:
            return events, mining_ms
        best = stable_candidate(candidate, task)
        expression = best.expression
        key = expression.content_hash
        if key in self.skills:
            return [dict(kind="duplicate", skill=key)], mining_ms
        if len(self.skills) == CAPACITY:
            victim = next(iter(self.skills))
            del self.skills[victim]
            events.append(dict(kind="evict", skill=victim))
        self.skills[key] = expression
        self.insertions += 1
        self.archive.setdefault(key, expression)
        events.append(dict(kind="promote", skill=key, original=candidate.expression.content_hash,
                           train_rmse=best.train_rmse, dev_rmse=best.dev_rmse))
        if self.policy == "templates" and self.insertions % MINE_EVERY == 0:
            start = time.perf_counter()
            self.templates = tuple(skill_templates(tuple(self.skills.values()))[:TEMPLATE_CAP])
            events.append(dict(kind="mine", template_sources=[t.sources for t in self.templates]))
            mining_ms = (time.perf_counter()-start)*1000
        return events, mining_ms

    def snapshot(self):
        payload = dict(skills=[expr.to_dict() for expr in self.skills.values()],
                       templates=[asdict(t) for t in self.templates])
        json_bytes = lambda value: len(json.dumps(value, separators=(",", ":"), allow_nan=False).encode())
        return dict(**payload, snapshot_bytes=json_bytes(payload),
                    archive_bytes=json_bytes([expr.to_dict() for expr in self.archive.values()]))


def worker(streams):
    result = []
    for stream, tasks in enumerate(streams, 1):
        memories = {p: Memory(p) for p in POLICIES}
        rows, snapshots = [], []
        for index, values in enumerate(tasks, 1):
            task = DevelopmentTask(values["id"], samples(values["train"]), samples(values["dev"]))
            shift = (index+stream) % len(POLICIES)
            for policy in POLICIES[shift:] + POLICIES[:shift]:
                memory = memories[policy]
                start = time.perf_counter()
                template_policy = policy == "templates"
                replay = tuple(memory.skills.values())
                options = (dict(noise_multiplier=2.0, memory_attempts=4, memory_gap_ratio=0.15)
                           if template_policy else dict(selective=bool(replay)))
                run = search(task, budget=BUDGET, gate=GATE, stop_first=True, replay=replay,
                             templates=memory.templates, compose_memory=template_policy, **options)
                search_end = time.perf_counter()
                best = run.search.best if run.search.passed_gate else None
                events, mining_ms = memory.update(best, task)
                if index % STAGE_SIZE == 0:
                    snapshots.append(dict(policy=policy, index=index, **memory.snapshot()))
                elapsed = (time.perf_counter()-start)*1000
                run.diagnostics.pop("training_feedback", None)
                rows.append(dict(policy=policy, index=index, task=task.task_id,
                                 candidate=best.expression.to_dict() if best else None,
                                 accepted=bool(best), stop=run.search.stop_reason,
                                 trials=run.trials, diagnostics=run.diagnostics,
                                 cost_ms=elapsed, search_ms=(search_end-start)*1000,
                                 mining_ms=mining_ms, events=events))
        result.append(dict(stream=stream, rows=rows, snapshots=snapshots))
    return result


def score(expression, task):
    try:
        errors = {split: rmse(expression, samples(task[split]))
                  for split in ("interpolation", "extrapolation")}
        return dict(**errors, solved=max(errors.values()) <= GATE.max_rmse)
    except ValueError as exc:
        return dict(solved=False, assessment_failure=str(exc))


def replay_score(snapshot, archive):
    programs = [parse(tree) for tree in snapshot["skills"]]
    scores = []
    for task in archive:
        dev = samples(task["dev"])
        passed = False
        for program in programs:
            try:
                eligible = rmse(program, dev) <= GATE.max_rmse
            except ValueError:
                continue
            if eligible:
                passed = score(program, task)["solved"]
                break
        scores.append(passed)
    return sum(scores)/len(scores)


def grade(streams, keys):
    for stream in streams:
        tasks = {row["task"] for row in stream["rows"]}
        expected = {(task, policy) for task in tasks for policy in POLICIES}
        if len(expected) != len(stream["rows"]) or expected != {
            (row["task"], row["policy"]) for row in stream["rows"]
        }:
            raise ValueError("candidate records are incomplete")
        for row in stream["rows"]:
            task = keys[row["task"]]
            row.update(stage=STAGES[task["stage"]], origin=task["origin"], solved=False)
            candidate = row.pop("candidate")
            if candidate is not None:
                row.update(score(parse(candidate), task))
        stream["summary"] = {}
        for policy in POLICIES:
            snapshots = [s for s in stream["snapshots"] if s["policy"] == policy]
            cohorts = [[keys[key] for key in sorted(tasks) if keys[key]["stage"] == j]
                       for j in range(4)]
            for step, snapshot in enumerate(snapshots):
                snapshot["replay_scores"] = [replay_score(snapshot, cohort)
                                             for cohort in cohorts[:step+1]]
            final = snapshots[-1]["replay_scores"]
            rows = [row for row in stream["rows"] if row["policy"] == policy]
            stream["summary"][policy] = dict(
                solved=sum(row["solved"] for row in rows), cost_ms=sum(row["cost_ms"] for row in rows),
                search_ms=sum(row["search_ms"] for row in rows),
                mining_ms=sum(row["mining_ms"] for row in rows),
                revisit=sum(row["solved"] and row["stage"] == "Revisit" for row in rows),
                replay_acc=sum(final)/4,
                replay_bwt=sum(final[j]-snapshots[j]["replay_scores"][j] for j in range(3))/3,
            )
    return streams


def write(path, payload):
    path.write_text(json.dumps(payload, allow_nan=False)+"\n")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    actual_seed = secrets.randbits(128)
    private = Path(tempfile.mkdtemp(prefix="logos-curriculum-"))
    streams, keys = generate(actual_seed)
    dev, hidden, frozen = (private/name for name in ("development.json", "assessment.json", "frozen.json"))
    write(dev, streams)
    write(hidden, keys)
    del streams, keys
    source = [Path(__file__), ROOT/"docs/decisions/016-online-memory-pilot.md",
              *sorted((ROOT/"src/logos").glob("*.py"))]
    digests = {path: digest(path) for path in [dev, hidden, *source]}
    base = subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip()
    config = dict(seed=actual_seed, base_commit=base, digests={str(k): v for k, v in digests.items()},
                  budget=asdict(BUDGET), gate=asdict(GATE), policies=POLICIES,
                  skill_capacity=CAPACITY, template_capacity=TEMPLATE_CAP, mine_every=MINE_EVERY)
    manifest = private/"manifest.json"
    write(manifest, config)
    commitment = digest(manifest)
    with dev.open() as inputs, frozen.open("x") as outputs, (private/"worker.log").open("x") as errors:
        subprocess.run([sys.executable, str(Path(__file__).resolve()), "--worker"],
                       cwd=tempfile.gettempdir(), env={**os.environ, "PYTHONPATH": str(ROOT/"src")},
                       stdin=inputs, stdout=outputs, stderr=errors, check=True)
    frozen_digest = digest(frozen)
    if any(digest(p) != sha for p, sha in digests.items()) or digest(manifest) != commitment:
        raise ValueError("sealed inputs changed during search")
    graded = grade(json.loads(frozen.read_text()), json.loads(hidden.read_text()))
    if digest(frozen) != frozen_digest:
        raise ValueError("frozen candidates changed during grading")
    report = dict(schema=1, kind="curriculum", public=True, locked=True, streams=graded,
                  stages=STAGES, stage_size=STAGE_SIZE, policies=POLICIES,
                  budget=asdict(BUDGET), gate=asdict(GATE), base_commit=base,
                  suite_commitment=commitment, candidate_sha256=frozen_digest,
                  source_sha256={p.name: digests[p] for p in source},
                  python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__)
    folder = ROOT/"artifacts/curriculum"
    folder.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=folder, mode="w", delete=False) as out:
        json.dump(report, out, allow_nan=False)
        out.write("\n")
    Path(out.name).replace(folder/"trace.json")
    for stream in graded:
        print(stream["stream"], json.dumps(stream["summary"]))
    print(f"Private evaluation files retained in {private}")


if __name__ == "__main__":
    if sys.argv[1:] == ["--worker"]:
        json.dump(worker(json.load(sys.stdin)), sys.stdout, allow_nan=False)
    else:
        main()
