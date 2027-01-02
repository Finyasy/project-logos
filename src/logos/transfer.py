"""CPU-only public A/B/C/D/E transfer pilot. See decisions 004 and 005."""

from dataclasses import asdict
import math
import platform
import random
from statistics import median
import time

import numpy as np
import scipy

from .benchmark import Tutorial
from .contracts import Budget, DevelopmentTask, QualityGate, Sample
from .evaluation import rmse
from .search import discover
from .skills import skill_templates
from .symbolic import search

ARMS = "ABCDE"
BUDGET = Budget(20, 5)
SOURCE_BUDGET = Budget(7000, 30)
GATE = QualityGate()


def data(name, fn, seed):
    rng = random.Random(seed)
    inside = rng.sample(range(-2000, 2001), 128)
    outside = rng.sample(range(2100, 4001), 32)
    xs = inside + [(-x if i % 2 else x) for i, x in enumerate(outside)]
    points = tuple(Sample(i/1000, fn(i/1000)) for i in xs)
    return Tutorial(DevelopmentTask(name, points[:64], points[64:96]),
                    points[96:128], points[128:], seed)


def acquire():
    programs, logs = [], []
    for i, fn in enumerate((lambda x: x*x+1, lambda x: x*x+4,
                            lambda x: x*x+9, lambda x: 2*x+1)):
        task = data(f"source-{i}", fn, 1000+i).development
        trace = []
        result = discover(task, SOURCE_BUDGET, coefficient_limit=9, trace=trace)
        logs.append(dict(seed=1000+i, trials=trace, result=asdict(result)))
        if not result.passed_gate:
            break
        programs.append(result.best.expression)
    return tuple(programs), logs


def targets(seed):
    rng = random.Random(seed)
    c = rng.choice((2, 3, 5, 6, 7, 8, 10, 11))
    k = rng.randint(1, 5)
    return {
        "recall": lambda x: x*x+4,
        "offset": lambda x: x*x+c,
        "composition": lambda x: (2*x+1)**2+c,
        "periodic": lambda x: math.sin(k*x),
        "outside": abs,
    }, c, k


def assess(run, suite):
    result = run.search
    row = dict(arm=None, family=suite.development.task_id, seed=suite.seed,
               stop=result.stop_reason, accepted=result.passed_gate, solved=False,
               elapsed_ms=result.elapsed_seconds*1000, trials=run.trials,
               diagnostics=run.diagnostics)
    if result.passed_gate:
        expr = result.best.expression
        try:
            row.update(interpolation=rmse(expr, suite.interpolation),
                       extrapolation=rmse(expr, suite.extrapolation))
            row["solved"] = max(row["interpolation"], row["extrapolation"]) <= GATE.max_rmse
        except ValueError as exc:
            row["assessment_failure"] = str(exc)
    return row


def experiment(seeds=range(42, 62)):
    seeds = list(seeds)
    report = dict(schema=2, arms=ARMS, public=True, seeds=seeds, budget=asdict(BUDGET),
                  source_budget=asdict(SOURCE_BUDGET), gate=asdict(GATE),
                  python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__,
                  runs=[])
    start = time.monotonic()
    library, report["sources"] = acquire()
    report["acquisition_ms"] = (time.monotonic()-start)*1000
    if len(library) != 4:
        report["failure"] = "source acquisition failed"
        return report
    start = time.monotonic()
    templates = tuple(skill_templates(library))
    report["mining_ms"] = (time.monotonic()-start)*1000
    report["templates"] = [asdict(t) for t in templates]
    for i, seed in enumerate(seeds):
        functions, c, k = targets(seed)
        for j, (family, fn) in enumerate(functions.items()):
            suite = data(family, fn, seed)
            shift = (i+j) % len(ARMS)
            for arm in ARMS[shift:] + ARMS[:shift]:
                run = search(suite.development, seed=seed, budget=BUDGET, gate=GATE,
                             replay=library if arm != "A" else (),
                             templates=templates if arm in "CDE" else (),
                             compose_memory=arm in "DE", selective=arm == "E", stop_first=True)
                row = assess(run, suite)
                row.update(arm=arm, offset=c, frequency=k)
                report["runs"].append(row)
    return report


def summarize(report):
    rows = report["runs"]
    def task_key(row):
        return row["seed"], row["family"], row.get("condition")

    arms = report.get("arms", "ABCD")
    reference = "A" if "A" in arms else arms[0]
    baseline = {task_key(r): r for r in rows if r["arm"] == reference}
    summary = {}
    for arm in arms:
        group = [r for r in rows if r["arm"] == arm]
        setup = report["acquisition_ms"] if arm != "A" else 0
        if arm in "CDOEFR":
            setup += report["mining_ms"]
        totals = sum(r["elapsed_ms"] for r in group)
        summary[arm] = dict(solved=sum(r["solved"] for r in group), tasks=len(group),
                            search_ms=totals, amortized_ms=(totals+setup)/len(group),
                            families={})
        for name in sorted({r["family"] for r in group}):
            subset = [r for r in group if r["family"] == name]
            solved = [r for r in subset if r["solved"]]
            ratios = []
            for row in solved:
                other = baseline[task_key(row)]
                if other["solved"] and row["elapsed_ms"] > 0:
                    ratios.append(other["elapsed_ms"]/row["elapsed_ms"])
            summary[arm]["families"][name] = dict(
                solved=len(solved), tasks=len(subset),
                median_attempt=median(len(r["trials"]) for r in solved) if solved else None,
                median_ms=median(r["elapsed_ms"] for r in subset),
                paired=len(ratios), median_ratio=median(ratios) if ratios else None)
    return summary
