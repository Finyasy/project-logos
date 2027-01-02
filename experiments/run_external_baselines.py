"""Calibrate and run Decision 021 with separate fit and replay processes."""

import argparse
from dataclasses import asdict
import importlib.metadata
import json
import math
import os
from pathlib import Path
import random
import secrets
import selectors
import subprocess
import sys
import tempfile
import time

from experiments.external_replay_bundle import deployable_size, invoke, prepare
from experiments.run_locked_transfer import ROOT, acquire_affine_neighbors, digest, verify, write
from logos.skills import skill_templates
from logos.transfer import acquire

ARMS = ("adaptive", "torch", "pysr")
FAMILIES = ("quadratic", "phase", "product")
LIMITS = (1, 2, 4)
GATES = {"clean": 1e-8, "noisy": 0.12}
SOURCES = [ROOT/"docs/decisions/021-external-baseline-pilot.md",
           ROOT/"experiments/run_locked_transfer.py",
           *[ROOT/"experiments"/name for name in ("run_external_baselines.py",
              "external_baseline_worker.py", "external_replay_bundle.py", "replay_external_model.py")],
           *sorted((ROOT/"src/logos").glob("*.py"))]


def suite(seed, draws):
    rng = random.Random(seed)
    visible, hidden = [], {}
    for family in FAMILIES:
        for _ in range(draws):
            a, b, k = rng.uniform(0.75, 1.5), rng.uniform(0.3, 1.2), rng.randint(2, 4)
            def fn(x):
                if family == "quadratic":
                    return a*x*x + b*x - 0.4
                if family == "phase":
                    return a*math.sin(k*x+b)
                return a*x*x*math.sin(k*x)
            inside = rng.sample(range(-2000, 2001), 128)
            outside = rng.sample(list(range(-4000, -2099)) + list(range(2100, 4001)), 32)
            points = [(i/1000, fn(i/1000)) for i in inside+outside]
            for condition, gate in GATES.items():
                key = f"b{len(visible)+1:03d}"
                observations = [(x, y+rng.gauss(0, 0.06) if condition == "noisy" else y)
                                for x,y in points[:96]]
                visible.append(dict(id=key, train=observations[:64], dev=observations[64:],
                                    gate=gate, seed=21000+len(visible)))
                hidden[key] = dict(family=family, condition=condition, gate=gate,
                                   interpolation=points[96:128], extrapolation=points[128:])
    rng.shuffle(visible)
    return visible, hidden


class Worker:
    def __init__(self, engine, path, logs):
        self.engine, self.path, self.logs = engine, path, logs
        self.proc, self.starts = None, []
        self.buffer = b""

    def launch(self):
        start = time.monotonic()
        read_fd, write_fd = os.pipe()
        request_read, request_write = os.pipe()
        env = {**os.environ, "PYTHONPATH": os.pathsep.join((str(ROOT), str(ROOT/"src"))),
               "LOGOS_BASELINE_CHANNEL": str(write_fd), "PYTHONFAULTHANDLER": "1", "JULIA_NUM_THREADS": "1",
               "LOGOS_BASELINE_REQUEST": str(request_read),
               "JULIA_NUM_GC_THREADS": "1", "PYTHON_JULIACALL_THREADS": "1",
               "JULIA_PKG_OFFLINE": "true",
               "PYTHON_JULIAPKG_OFFLINE": "yes", "OMP_NUM_THREADS": "1",
               "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1",
               "VECLIB_MAXIMUM_THREADS": "1", "NUMEXPR_NUM_THREADS": "1"}
        with (self.logs/f"{self.engine}.log").open("ab") as log:
            try:
                self.proc = subprocess.Popen(
                    [sys.executable, "-m", "experiments.external_baseline_worker", self.engine, str(self.path)],
                    cwd=self.logs, env=env, stdin=subprocess.DEVNULL, stdout=log, stderr=log,
                    pass_fds=(write_fd, request_read),
                )
            finally:
                os.close(write_fd)
                os.close(request_read)
        self.channel = read_fd
        self.requests = os.fdopen(request_write, "wb")
        self.buffer = b""
        ready = self.reply(300)
        if not ready["ready"]:
            raise RuntimeError(f"{self.engine} worker did not report readiness")
        startup_ms = (time.monotonic()-start)*1000
        warm = dict(id="warm-affine", seed=1, gate=1e-8, seconds=120,
                    train=[(i/20, 2*i/20+1) for i in range(-20, 21)],
                    dev=[(i/40, 2*i/40+1) for i in range(-39, 40, 2)])
        warm_start = time.monotonic()
        self.send(warm)
        status = self.reply(300)
        if status["stop"] == "worker_error":
            raise RuntimeError(f"{self.engine} warmup failed: {status['failure']}")
        self.starts.append(dict(startup_ms=startup_ms,
                                warmup_ms=(time.monotonic()-warm_start)*1000,
                                versions=ready["versions"]))

    def send(self, request):
        self.requests.write(json.dumps(request, allow_nan=False).encode()+b"\n")
        self.requests.flush()

    def reply(self, seconds):
        deadline = time.monotonic()+seconds
        with selectors.DefaultSelector() as selector:
            selector.register(self.channel, selectors.EVENT_READ)
            while b"\n" not in self.buffer:
                remaining = deadline-time.monotonic()
                if remaining <= 0 or not selector.select(remaining):
                    raise TimeoutError(f"{self.engine} exceeded the wall deadline")
                chunk = os.read(self.channel, 65536)
                if not chunk:
                    try:
                        code = self.proc.wait(timeout=0.2)
                    except subprocess.TimeoutExpired:
                        code = None
                    raise EOFError(f"{self.engine} closed its report channel (exit {code}); see the worker log")
                self.buffer += chunk
                if len(self.buffer) > 2_000_000:
                    raise ValueError("fit worker exceeded the report size limit")
        line, self.buffer = self.buffer.split(b"\n", 1)
        return json.loads(line)

    def stop(self):
        if self.proc is not None:
            try:
                self.requests.close()
            except BrokenPipeError:
                pass
            try:
                self.proc.wait(timeout=2)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait()
            os.close(self.channel)
            self.proc = None

    def fit(self, task, seconds):
        if self.proc is None:
            self.launch()
        start = time.monotonic()
        try:
            self.send(dict(task, seconds=seconds))
            row = self.reply(seconds-(time.monotonic()-start))
        except TimeoutError:
            row = dict(accepted=False, stop="hard_timeout")
            self.proc.kill()
            self.stop()
        except (EOFError, OSError) as exc:
            row = dict(accepted=False, stop="worker_error", failure=str(exc))
            self.stop()
        row.update(arm=self.engine, task=task["id"],
                   elapsed_ms=min(seconds*1000, (time.monotonic()-start)*1000)
                   if row["stop"] == "hard_timeout" else (time.monotonic()-start)*1000)
        return row


def assess(rows, hidden, bundles, *, export=False):
    groups = {}
    for row in rows:
        row.update(solved=False, replay_verified=False)
        if "artifact" not in row:
            continue
        kind = row["artifact"]["kind"]
        for split in ("probe", "interpolation", "extrapolation"):
            xs = row["probe_x"] if split == "probe" else [x for x, _ in hidden[row["task"]][split]]
            groups.setdefault(kind, []).append((row, split, dict(artifact=row["artifact"], points=xs)))
    for kind, tasks in groups.items():
        exe, entry, footprint = bundles[kind]
        answers = invoke(exe, entry, [job for _, _, job in tasks])["results"]
        for (row, split, _), answer in zip(tasks, answers, strict=True):
            if "failure" in answer:
                row[f"{split}_failure"] = answer["failure"]
                continue
            ys = answer["predictions"]
            if split == "probe":
                row["replay_verified"] = all(abs(a-b) <= 1e-9
                                             for a,b in zip(ys, row["probe_y"], strict=True))
            else:
                row[f"{split}_replay_ms"] = answer["replay_ms"]
                labels = [y for _, y in hidden[row["task"]][split]]
                row[f"{split}_rmse"] = math.sqrt(
                    math.fsum((a-b)**2 for a,b in zip(ys, labels, strict=True))/len(labels))
    for row in rows:
        task = hidden[row["task"]]
        row.update(family=task["family"], condition=task["condition"], gate=task["gate"])
        if row["accepted"] and row["replay_verified"]:
            row["solved"] = all(row.get(f"{s}_rmse", math.inf) <= task["gate"]
                                for s in ("interpolation", "extrapolation"))
        row.pop("probe_x", None)
        row.pop("probe_y", None)
        row.pop("attempts", None)
        row.pop("diagnostics", None)
        if "artifact" in row:
            artifact = row.pop("artifact")
            if row["replay_verified"]:
                row["artifact_bytes"] = deployable_size(artifact)
                scope = bundles[artifact["kind"]][2]
                row["marginal_bytes"] = row["artifact_bytes"]+scope["marginal_code_bytes"]
                if scope["staged_bytes"] is not None:
                    row["deployment_bytes"] = row["artifact_bytes"]+scope["staged_bytes"]
                if export:
                    row["model"] = artifact
    return rows


def run_pairs(workers, tasks, seconds):
    rows = []
    for index, task in enumerate(tasks):
        shift = index % len(ARMS)
        for arm in ARMS[shift:] + ARMS[:shift]:
            rows.append(workers[arm].fit(task, seconds))
    return rows


def main(options):
    private = Path(tempfile.mkdtemp(prefix="logos-external-"))
    print(f"Private logs and sealed files: {private}", flush=True)
    start = time.monotonic()
    skills, source_trials = acquire()
    neighbors, adjacent = acquire_affine_neighbors()
    if len(skills) != 4 or len(neighbors) != 4:
        raise RuntimeError("frozen source acquisition failed")
    templates = skill_templates(skills)
    library = private/"library.json"
    write(library, dict(skills=[e.to_dict() for e in skills+neighbors],
                        templates=[asdict(t) for t in templates]))
    write(private/"source_attempts.json", source_trials+adjacent)
    memory_setup_ms = (time.monotonic()-start)*1000
    bundles = {kind: prepare(private/"runtime", kind) for kind in ("expression", "mlp")}
    workers = {arm: Worker(arm, library, private) for arm in ARMS}
    try:
        for arm in ARMS:
            workers[arm].launch()
            print(f"{arm}: ready and warm", flush=True)
        development, dev_assessment = suite(26201, draws=1)
        calibration, chosen = [], None
        for seconds in LIMITS:
            rows = run_pairs(workers, development, seconds)
            counts = {engine: sum(r["arm"] == engine and r["stop"] not in ("hard_timeout", "worker_error")
                                  for r in rows) for engine in ARMS}
            write(private/f"development_attempts_{seconds}s.json", rows)
            assess(rows, dev_assessment, bundles)
            calibration.append(dict(seconds=seconds, completed=counts, rows=rows))
            print(f"Development {seconds}s: {counts}", flush=True)
            if chosen is None and all(n == len(development) for n in counts.values()):
                chosen = seconds
        write(private/"calibration.json", calibration)
        if chosen is None:
            raise RuntimeError("no common configured deadline completed the development suite")
        print(f"Frozen common deadline: {chosen}s", flush=True)
        if options.calibrate_only:
            return
        seed = secrets.randbits(128)
        tasks, assessment = suite(seed, draws=3)
        dev_path, held_path = private/"development.json", private/"assessment.json"
        write(dev_path, tasks)
        write(held_path, assessment)
        del tasks, assessment
        env_paths = [Path(os.environ["PYTHON_JULIAPKG_PROJECT"])/name for name in
                     ("Project.toml", "Manifest.toml")]
        paths = [dev_path, held_path, library, *env_paths, *SOURCES]
        hashes = {str(p):digest(p) for p in paths}
        versions = {name: importlib.metadata.version(name) for name in
                    ("pysr", "juliacall", "juliapkg", "numpy", "scipy", "torch", "sympy")}
        versions.update(workers["pysr"].starts[-1]["versions"])
        manifest = private/"manifest.json"
        base = subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip()
        write(manifest, dict(seed=seed, hashes=hashes, seconds=chosen, base_commit=base,
                             versions=versions, gates=GATES, calibration_sha256=digest(private/"calibration.json")))
        commitment = digest(manifest)
        verify(paths, hashes)
        rows = run_pairs(workers, json.loads(dev_path.read_text()), chosen)
        frozen = private/"candidates.json"
        write(frozen, rows)
        frozen_hash = digest(frozen)
        verify(paths, hashes)
        if digest(manifest) != commitment:
            raise ValueError("sealed manifest changed during fitting")
        start = time.monotonic()
        rows = assess(json.loads(frozen.read_text()), json.loads(held_path.read_text()), bundles, export=True)
        assessment_ms = (time.monotonic()-start)*1000
        if digest(frozen) != frozen_hash or digest(manifest) != commitment:
            raise ValueError("frozen files changed after grading")
        output = dict(schema=1, kind="external_baselines", public=True, locked=True,
                      rows=rows, seconds=chosen, calibration=calibration,
                      memory_setup_ms=memory_setup_ms, assessment_ms=assessment_ms,
                      startups={arm: workers[arm].starts for arm in ARMS},
                      deployment={k:v[2] for k,v in bundles.items()}, versions=versions,
                      julia_project_hashes={p.name: hashes[str(p)] for p in env_paths},
                      suite_commitment=commitment, candidate_sha256=frozen_hash,
                      base_commit=base, python=sys.version.split()[0])
        folder = ROOT/"artifacts/external_baselines"
        folder.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(mode="w", dir=folder, delete=False) as temp:
            json.dump(output, temp, allow_nan=False)
            temp.write("\n")
        Path(temp.name).replace(folder/"trace.json")
        for arm in ARMS:
            group = [r for r in rows if r["arm"] == arm]
            print(arm, sum(r["solved"] for r in group), "/", len(group), flush=True)
    finally:
        for worker in workers.values():
            worker.stop()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--calibrate-only", action="store_true")
    main(parser.parse_args())
