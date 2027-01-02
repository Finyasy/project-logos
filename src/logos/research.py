"""Public experiments and machine-readable reports for the research CLI."""

from dataclasses import asdict
import hashlib
import json
import platform
import time

import numpy as np
import scipy

from . import __version__
from .baselines import baseline
from .census import census
from .contracts import Budget, DevelopmentTask, QualityGate
from .benchmark import Tutorial
from .skills import skill_templates
from .suite import fixture, read_samples
from .symbolic import search, STRATEGIES


def metrics(predict, samples):
    x = np.array([s.x for s in samples])
    y = np.array([s.y for s in samples])
    pred = np.asarray(predict(x))
    if pred.shape != y.shape or not np.isfinite(pred).all():
        raise ValueError("invalid prediction shape or values")
    error = float(np.linalg.norm(pred-y) / np.sqrt(len(y)))
    return {"rmse": error, "nrmse": error/max(float(y.std()), 1e-12)}


def report_model(method, suite, args, registry, *, promote=False):
    task, seed = suite.development, suite.seed
    start = time.monotonic()
    gate = QualityGate()
    row = {"method": method}
    if method in STRATEGIES:
        skills = tuple(registry.load(key) for key in args.skill)
        templates = ()
        if args.template_source:
            if not 2 <= len(set(args.template_source)) <= len(args.template_source) <= 8:
                raise ValueError("select two to eight template sources with distinct examples")
            templates = tuple(skill_templates(tuple(registry.load(k) for k in args.template_source)))
        budget = Budget(args.max_evaluations, args.max_wall_seconds)
        run = search(task, method, seed=seed, penalty=args.penalty,
                     budget=budget, skills=skills, refine=args.refine, templates=templates)
        result = run.search
        row.update(evaluated=result.evaluated, invalid=result.invalid, accepted=result.passed_gate,
                   first_success=result.first_success, stop_reason=result.stop_reason,
                   diagnostics=run.diagnostics, trials=run.trials,
                   search_seconds=result.elapsed_seconds, budget=asdict(budget),
                   injected_skills=args.skill, template_sources=args.template_source)
        if result.best is None:
            return row
        program = result.best.expression
        if promote and result.passed_gate:
            key = registry.promote(task.task_id, result, gate)
            row["skill_id"] = key
            program = registry.load(key)
        row.update(formula=program.render(), ast_nodes=program.nodes,
                   artifact_bytes=len(program.canonical_bytes()), expression=program.to_dict())

        def predict(z):
            return np.array([program.evaluate(float(x)) for x in z])
    else:
        predict, info = baseline(method, task.train, seed)
        row.update(info)
    row["fit_and_setup_seconds"] = time.monotonic() - start
    row["train"] = metrics(predict, task.train)
    row["dev"] = metrics(predict, task.dev)
    row.setdefault("accepted", gate.passes(row["train"]["rmse"], row["dev"]["rmse"]))
    # Score the frozen candidate even on abstention for error analysis.
    for split in ("interpolation", "extrapolation"):
        if getattr(suite, split):
            try:
                row[split] = metrics(predict, getattr(suite, split))
            except (ValueError, ArithmeticError) as exc:
                row[split] = {"failure": str(exc)}
    return row


def execute(args, registry):
    report = {"version": __version__, "python": platform.python_version(),
              "numpy": np.__version__, "scipy": scipy.__version__, "seed": args.seed}
    status = 0
    if args.command == "census":
        report.update(census(args.seed))
    else:
        if args.data:
            task = DevelopmentTask("csv", *map(read_samples, args.data))
            suite = Tutorial(task, (), (), args.seed)
        else:
            suite = fixture(args.family or "mixed", args.seed)
        raw = json.dumps(asdict(suite), sort_keys=True, allow_nan=False).encode()
        report.update(task=suite.development.task_id, data_sha256=hashlib.sha256(raw).hexdigest())
        if args.command == "discover":
            methods = [args.strategy]
        else:
            methods = ["mean", "linear", "quadratic", *STRATEGIES, *args.extra]
        rows = []
        for name in methods:
            try:
                row = report_model(name, suite, args, registry, promote=args.command == "discover")
            except (ImportError, RuntimeError, ValueError, ArithmeticError, np.linalg.LinAlgError) as exc:
                row = {"method": name, "failure": str(exc), "accepted": False}
                status = 2
            rows.append(row)
        report["results"] = rows
        if args.command == "discover" and not rows[0]["accepted"]:
            status = 2
    if args.report:
        if getattr(args, "data", None) and args.report.resolve() in {
            path.resolve() for path in args.data
        }:
            raise ValueError("report would overwrite an input file")
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, allow_nan=False, indent=2)+"\n", encoding="utf-8")
    for row in report.get("results", []):
        row.pop("trials", None)
        if "diagnostics" in row:
            row["diagnostics"].pop("basis", None)
            row["diagnostics"].pop("compute", None)
    print(json.dumps(report, allow_nan=False, indent=2))
    return status
