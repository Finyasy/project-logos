"""Freeze, acquire and grade one local benchmark. See Decision 006."""

from dataclasses import asdict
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

from logos.contracts import DevelopmentTask, QualityGate, Sample
from logos.dsl import parse
from logos.evaluation import rmse
from logos.fitting import FitStats, fit_template, solve
from logos.skills import skill_templates
from logos.symbolic import search
from logos.transfer import ARMS, BUDGET, SOURCE_BUDGET, acquire, data, summarize

ROOT = Path(__file__).resolve().parents[1]
FAMILIES = ("offset", "composition", "scaling", "product")
GATES = {"clean": 1e-8, "noisy": 0.12}
NOISE = 0.06
SWEEP_NOISE = {"clean": 0.0, "0.02": 0.02, "0.06": 0.06, "0.12": 0.12, "0.24": 0.24}
SWEEP_GATES = {condition: 2*sigma if sigma else 1e-8
               for condition, sigma in SWEEP_NOISE.items()}
SWEEP_FAMILIES = ("offset", "composition", "cubic_factor", "phase_shift", "rational_quartic")
FROZEN_THRESHOLD = 0.070
STRESS_MULTIPLIER = 2.0
STRESS_NOISE = {"clean": 0.0, **{
    f"{regime}_{sigma:.2f}": sigma
    for regime in ("outliers", "heavy_tails", "x_dependent")
    for sigma in (0.06, 0.24)
}}
AFFINE_OFFSETS = (0.76, 0.88, 1.12, 1.24)
STRESS_GATES = {name: 2*sigma if sigma else 1e-8 for name, sigma in STRESS_NOISE.items()}


def generate(seed, draws=12):
    rng = random.Random(seed)
    development, assessment = [], {}
    for pair in range(draws):
        for family in FAMILIES:
            c = rng.uniform(2, 3.5)
            a = rng.uniform(0.75, 1.5) if family == "product" else rng.uniform(1.5, 3)
            k = rng.randint(2, 4)
            functions = {
                "offset": lambda x: x*x+c,
                "composition": lambda x: (2*x+1)**2+c,
                "scaling": lambda x: a*(x*x+1),
                "product": lambda x: a*x*x*math.sin(k*x),
            }
            xs = [i/1000 for i in rng.sample(range(-2000, 2001), 128)]
            xs += [i/1000*(-1 if j % 2 else 1)
                   for j, i in enumerate(rng.sample(range(2100, 4001), 32))]
            rows = [[x, functions[family](x)] for x in xs]
            for condition in GATES:
                task_id = f"task-{len(development):03d}"
                points = [p[:] for p in rows[:96]]
                if condition == "noisy":
                    for point in points:
                        point[1] += rng.gauss(0, NOISE)
                development.append(dict(task_id=task_id, train=points[:64], dev=points[64:],
                                        max_rmse=GATES[condition]))
                assessment[task_id] = dict(family=family, seed=pair, condition=condition,
                                           interpolation=rows[96:128], extrapolation=rows[128:])
    return development, assessment


def observation_error(rng, condition, sigma, x):
    if not sigma:
        return 0.0
    if condition.startswith("outliers_"):
        scale = math.sqrt(15.25) if rng.random() < 0.05 else 0.5
        return rng.gauss(0, sigma*scale)
    if condition.startswith("heavy_tails_"):
        numerator = rng.gauss(0, 1)
        chi_square = sum(rng.gauss(0, 1)**2 for _ in range(3))
        return sigma*numerator/math.sqrt(chi_square)
    if condition.startswith("x_dependent_"):
        return rng.gauss(0, sigma*(0.4+0.6*abs(x))/math.sqrt(1.12))
    return rng.gauss(0, sigma)


def generate_sweep(seed, draws=12, *, stress=False, ambiguous=False):
    """Draw unseen structures and paired observation conditions."""
    noise, gates = (STRESS_NOISE, STRESS_GATES) if stress else (SWEEP_NOISE, SWEEP_GATES)
    rng = random.Random(seed)
    development, assessment = [], {}
    for pair in range(draws):
        for family in SWEEP_FAMILIES:
            c = rng.uniform(2, 3.5)
            a = rng.uniform(0.75, 1.5)
            b = rng.uniform(0.5, 1.5)
            phase = rng.uniform(0.4, 1.2)
            k = rng.randint(1, 5)
            shift = rng.choice(AFFINE_OFFSETS) if ambiguous and family == "composition" else 1
            functions = {
                "offset": lambda x: x*x+c,
                "composition": lambda x: (2*x+shift)**2+c,
                "cubic_factor": lambda x: a*x*x*(x+b),
                "phase_shift": lambda x: a*math.sin(k*x+phase),
                "rational_quartic": lambda x: a*x**4/(1+x*x),
            }
            if ambiguous and family == "composition":
                probes = rng.sample(range(-125, 126), 8)
                remaining = [x for x in range(-2000, 2001) if x not in probes]
                inside = probes + rng.sample(remaining, 120)
            else:
                inside = rng.sample(range(-2000, 2001), 128)
            xs = [i/1000 for i in inside]
            xs += [i/1000*(-1 if j % 2 else 1)
                   for j, i in enumerate(rng.sample(range(2100, 4001), 32))]
            rows = [[x, functions[family](x)] for x in xs]
            for condition, sigma in noise.items():
                task_id = f"task-{len(development):03d}"
                points = [[x, y+observation_error(rng, condition, sigma, x)] for x, y in rows[:96]]
                development.append(dict(task_id=task_id, train=points[:64], dev=points[64:],
                                        max_rmse=gates[condition]))
                assessment[task_id] = dict(family=family, seed=pair, condition=condition,
                                           interpolation=rows[96:128], extrapolation=rows[128:])
    return development, assessment


def acquire_affine_neighbors():
    """Fit one intercept per clean source task with a fixed slope of two."""
    neighbors, logs = [], []
    gate = QualityGate()
    for index, offset in enumerate(AFFINE_OFFSETS):
        seed = 1100+index
        task = data(f"affine-neighbor-{index}", lambda x: 2*x+offset, seed).development
        stats = FitStats()
        start = time.monotonic()
        weights = solve(np.ones((len(task.train), 1)),
                        np.array([point.y-2*point.x for point in task.train]), stats)
        expression = parse({"op": "add", "args": [
            {"op": "mul", "args": [{"const": 2}, {"var": "x"}]}, {"fit": float(weights[0])},
        ]})
        train_error, dev_error = rmse(expression, task.train), rmse(expression, task.dev)
        accepted = gate.passes(train_error, dev_error)
        logs.append(dict(seed=seed, trials=[dict(attempt=1, train=train_error, dev=dev_error,
                                                 eligible=accepted)],
                         source="fixed_slope_affine", accepted=accepted, expression=expression.to_dict(),
                         elapsed_ms=(time.monotonic()-start)*1000, compute=asdict(stats)))
        if not accepted:
            break
        neighbors.append(expression)
    return tuple(neighbors), logs


def force_rejected_routes(task, gate, routing, library, templates):
    """Development-only isolated fits, outside the measured policy budget."""
    routes = [(template, None) for template in templates]
    routes.extend((template, skill) for template in templates for skill in library)
    out = []
    sigma = routing["noise_estimate"]
    scale = max(0.005, 2*sigma) if sigma is not None and sigma >= 0.005 else None
    for probe in routing["probes"]:
        if probe.get("eligible") is not False:
            continue
        index = probe["probe_index"]
        template, inner = routes[index-len(library)]
        stats = FitStats()
        start = time.monotonic()
        row = dict(probe_index=index, task_id=task.task_id, accepted=False)
        try:
            expression = fit_template(template, inner, task.train, stats, scale=scale)
            train, dev = rmse(expression, task.train), rmse(expression, task.dev)
            row.update(train_rmse=train, dev_rmse=dev, accepted=gate.passes(train, dev))
            if row["accepted"]:
                row["candidate"] = expression.to_dict()
        except (ValueError, ArithmeticError, np.linalg.LinAlgError) as exc:
            row["failure"] = str(exc)
        row.update(compute=asdict(stats), elapsed_ms=(time.monotonic()-start)*1000)
        out.append(row)
    return out


def worker(records, arms=ARMS, thresholds=None, multipliers=None, robust_factors=None, template_only_arms="",
           memory_limits=None, ambiguous=False, memory_margins=None, screen_multipliers=None,
           force_control_arm=None):
    thresholds = {} if thresholds is None else thresholds
    multipliers = {} if multipliers is None else multipliers
    robust_factors = {} if robust_factors is None else robust_factors
    memory_limits = {} if memory_limits is None else memory_limits
    memory_margins = {} if memory_margins is None else memory_margins
    screen_multipliers = {} if screen_multipliers is None else screen_multipliers
    start = time.monotonic()
    library, sources = acquire()
    if len(library) != 4:
        return dict(failure="source acquisition failed", sources=sources)
    original_library = library
    if ambiguous:
        neighbors, neighbor_logs = acquire_affine_neighbors()
        sources.extend(neighbor_logs)
        if len(neighbors) != len(AFFINE_OFFSETS):
            return dict(failure="affine neighbor acquisition failed", sources=sources)
        library += neighbors
    acquisition = (time.monotonic()-start)*1000
    start = time.monotonic()
    templates = tuple(skill_templates(original_library))
    mining = (time.monotonic()-start)*1000
    runs, forced = [], []
    for index, record in enumerate(records):
        task = DevelopmentTask(record["task_id"], samples(record["train"]), samples(record["dev"]))
        gate = QualityGate(record["max_rmse"])
        shift = index % len(arms)
        for arm in arms[shift:] + arms[:shift]:
            selective = arm in "OE" or arm in thresholds or arm in multipliers
            run = search(task, budget=BUDGET, gate=gate,
                         replay=library if arm != "A" else (),
                         templates=templates if arm in "CD" or selective else (),
                         compose_memory=arm == "D" or selective, selective=selective,
                         noise_threshold=thresholds.get(arm), noise_multiplier=multipliers.get(arm),
                         robust_factor=robust_factors.get(arm),
                         robust_templates_only=arm in template_only_arms,
                         memory_attempts=memory_limits.get(arm), memory_gap_ratio=memory_margins.get(arm),
                         soft_screen_multiplier=screen_multipliers.get(arm), stop_first=True)
            result = run.search
            run.diagnostics.pop("training_feedback", None)
            runs.append(dict(task_id=task.task_id, arm=arm, accepted=result.passed_gate,
                             elapsed_ms=result.elapsed_seconds*1000, stop=result.stop_reason,
                             trials=run.trials, diagnostics=run.diagnostics,
                             candidate=result.best.expression.to_dict() if result.passed_gate else None))
            if arm == force_control_arm:
                forced.extend(force_rejected_routes(task, gate, run.diagnostics["routing"],
                                                    library, templates))
    output = dict(acquisition_ms=acquisition, mining_ms=mining, runs=runs, sources=sources,
                  templates=[asdict(t) for t in templates])
    if force_control_arm is not None:
        output["forced_routes"] = forced
    return output


def samples(rows):
    return tuple(Sample(*row) for row in rows)


def grade(output, assessment, arms=ARMS, gates=GATES):
    expected = {(key, arm) for key in assessment for arm in arms}
    actual = {(row["task_id"], row["arm"]) for row in output["runs"]}
    if actual != expected or len(output["runs"]) != len(expected):
        raise ValueError("incomplete or duplicate candidate records")
    for row in output["runs"]:
        task = assessment[row.pop("task_id")]
        row.update({k: task[k] for k in ("family", "seed", "condition")}, solved=False)
        candidate = row.pop("candidate")
        if row["accepted"]:
            expression = parse(candidate)
            try:
                for split in ("interpolation", "extrapolation"):
                    row[split] = rmse(expression, samples(task[split]))
                row["solved"] = max(row["interpolation"], row["extrapolation"]) <= gates[task["condition"]]
            except ValueError as exc:
                row["assessment_failure"] = str(exc)


def write(path, value):
    path.write_text(json.dumps(value, allow_nan=False) + "\n")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(paths, checksums):
    for path in paths:
        if digest(path) != checksums[str(path)]:
            raise ValueError(f"locked file changed: {path.name}")


def tune():
    development, assessment = generate(74019, draws=6)
    grid = dict(zip("1234", (0.045, 0.070, 0.095, 0.120)))
    arms = "".join(grid)
    output = worker(development, arms, grid)
    if "failure" in output:
        raise RuntimeError(output["failure"])
    grade(output, assessment, arms)
    scores = []
    for arm, threshold in grid.items():
        rows = [r for r in output["runs"] if r["arm"] == arm]
        scores.append(dict(threshold=threshold, solved=sum(r["solved"] for r in rows),
                           tasks=len(rows), proposals=sum(len(r["trials"]) for r in rows),
                           nonlinear_calls=sum(r["diagnostics"]["nonlinear_calls"] for r in rows),
                           elapsed_ms=sum(r["elapsed_ms"] for r in rows)))
    choice = min(scores, key=lambda r: (-r["solved"], r["nonlinear_calls"],
                                        r["proposals"], r["threshold"]))
    return dict(seed=74019, selected=choice["threshold"], scores=scores), output


def tune_estimator():
    development, assessment = generate_sweep(92143, draws=6)
    grid = dict(zip("1234", (1.00, 1.25, 1.50, 2.00)))
    arms = "".join(grid)
    output = worker(development, arms, multipliers=grid)
    if "failure" in output:
        raise RuntimeError(output["failure"])
    grade(output, assessment, arms, SWEEP_GATES)
    scores = []
    for arm, multiplier in grid.items():
        rows = [r for r in output["runs"] if r["arm"] == arm]
        scores.append(dict(multiplier=multiplier, solved=sum(r["solved"] for r in rows),
                           tasks=len(rows), proposals=sum(len(r["trials"]) for r in rows),
                           nonlinear_calls=sum(r["diagnostics"]["nonlinear_calls"] for r in rows),
                           elapsed_ms=sum(r["elapsed_ms"] for r in rows)))
    choice = min(scores, key=lambda r: (-r["solved"], r["nonlinear_calls"],
                                        r["proposals"], r["multiplier"]))
    return dict(seed=92143, multiplier=choice["multiplier"], scores=scores), output


def tune_robust(template_only=False):
    development_seed = 64193 if template_only else 38127
    development, assessment = generate_sweep(development_seed, draws=6, stress=True)
    grid = dict(zip("123", (0.5, 1.0, 2.0)))
    arms = "".join(grid)
    output = worker(development, arms, multipliers=dict.fromkeys(arms, STRESS_MULTIPLIER),
                    robust_factors=grid, template_only_arms=arms if template_only else "")
    if "failure" in output:
        raise RuntimeError(output["failure"])
    grade(output, assessment, arms, STRESS_GATES)
    scores = []
    for arm, factor in grid.items():
        rows = [r for r in output["runs"] if r["arm"] == arm]
        scores.append(dict(factor=factor, solved=sum(r["solved"] for r in rows),
                           tasks=len(rows), proposals=sum(len(r["trials"]) for r in rows),
                           nonlinear_calls=sum(r["diagnostics"]["nonlinear_calls"] for r in rows),
                           elapsed_ms=sum(r["elapsed_ms"] for r in rows)))
    choice = min(scores, key=lambda r: (-r["solved"], r["nonlinear_calls"],
                                        r["proposals"], r["factor"]))
    return dict(seed=development_seed, robust_factor=choice["factor"], scores=scores), output


def tune_memory_limits(ambiguous=False):
    development_seed = 85623 if ambiguous else 75291
    development, assessment = generate_sweep(development_seed, draws=6, stress=True,
                                              ambiguous=ambiguous)
    grid = dict(zip("1234", (1, 2, 3, 4)))
    arms = "".join(grid)
    output = worker(development, arms, multipliers=dict.fromkeys(arms, STRESS_MULTIPLIER),
                    robust_factors=dict.fromkeys(arms, 2.0), template_only_arms=arms,
                    memory_limits=grid, ambiguous=ambiguous)
    if "failure" in output:
        raise RuntimeError(output["failure"])
    grade(output, assessment, arms, STRESS_GATES)
    scores = []
    for arm, limit in grid.items():
        rows = [r for r in output["runs"] if r["arm"] == arm]
        multiple_eligible = sum(r["diagnostics"]["routing"]["eligible_routes"] > 1 for r in rows)
        multiple_tried = sum(sum(t["kind"] != "basis" for t in r["trials"]) > 1 for r in rows)
        later_solved = sum(r["solved"] and r["trials"][-1]["kind"] != "basis"
                           and r["trials"][-1]["attempt"] > 1 for r in rows)
        scores.append(dict(memory_limit=limit, later_solved=later_solved, solved=sum(r["solved"] for r in rows),
                           tasks=len(rows), proposals=sum(len(r["trials"]) for r in rows),
                           nonlinear_calls=sum(r["diagnostics"]["nonlinear_calls"] for r in rows),
                           multiple_eligible=multiple_eligible, multiple_tried=multiple_tried,
                           elapsed_ms=sum(r["elapsed_ms"] for r in rows)))
    choice = min(scores, key=lambda r: (-r["solved"], r["nonlinear_calls"],
                                        r["proposals"], r["memory_limit"]))
    return dict(seed=development_seed, memory_limit=choice["memory_limit"], scores=scores), output


def tune_adaptive_cap():
    development, assessment = generate_sweep(93267, draws=6, stress=True, ambiguous=True)
    grid = dict(zip("1234", (0.05, 0.15, 0.35, 0.75)))
    arms = "".join(grid) + "R"
    output = worker(development, arms, multipliers=dict.fromkeys(arms, STRESS_MULTIPLIER),
                    robust_factors=dict.fromkeys(arms, 2.0), template_only_arms=arms,
                    memory_limits={**dict.fromkeys(grid, 4), "R": 2}, ambiguous=True,
                    memory_margins=grid)
    if "failure" in output:
        raise RuntimeError(output["failure"])
    grade(output, assessment, arms, STRESS_GATES)
    scores = []
    for arm in arms:
        rows = [r for r in output["runs"] if r["arm"] == arm]
        routes = [r["diagnostics"]["routing"] for r in rows]
        scores.append(dict(
            policy="adaptive" if arm in grid else "fixed cap two",
            gap_ratio=grid.get(arm), solved=sum(r["solved"] for r in rows), tasks=len(rows),
            proposals=sum(len(r["trials"]) for r in rows),
            nonlinear_calls=sum(r["diagnostics"]["nonlinear_calls"] for r in rows),
            queued=sum(len(route["queue"]) for route in routes),
            shorter=sum(len(route["queue"]) < min(2, route["eligible_routes"]) for route in routes),
            longer=sum(len(route["queue"]) > min(2, route["eligible_routes"]) for route in routes),
            later_solved=sum(r["solved"] and r["trials"][-1]["kind"] != "basis"
                             and r["trials"][-1]["attempt"] > 1 for r in rows),
            elapsed_ms=sum(r["elapsed_ms"] for r in rows),
        ))
    choice = min(scores[:-1], key=lambda r: (-r["solved"], r["nonlinear_calls"],
                                             r["proposals"], r["gap_ratio"]))
    return dict(seed=93267, gap_ratio=choice["gap_ratio"], scores=scores), output


def tune_soft_screen():
    development, assessment = generate_sweep(108271, draws=6, stress=True, ambiguous=True)
    grid = dict(zip("1234", (0.60, 0.75, 0.90, 1.05)))
    arms = "".join(grid) + "R"
    output = worker(development, arms, multipliers=dict.fromkeys(arms, STRESS_MULTIPLIER),
                    robust_factors=dict.fromkeys(arms, 2.0), template_only_arms=arms,
                    memory_limits=dict.fromkeys(arms, 4), ambiguous=True,
                    memory_margins=dict.fromkeys(arms, 0.15), screen_multipliers=grid,
                    force_control_arm="R")
    if "failure" in output:
        raise RuntimeError(output["failure"])
    forced = output["forced_routes"]
    good = set()
    for row in forced:
        candidate = row.pop("candidate", None)
        row["solved"] = False
        if candidate is not None:
            task = assessment[row["task_id"]]
            program = parse(candidate)
            try:
                errors = {split: rmse(program, samples(task[split]))
                          for split in ("interpolation", "extrapolation")}
                row.update(errors, solved=max(errors.values()) <= STRESS_GATES[task["condition"]])
            except ValueError as exc:
                row["assessment_failure"] = str(exc)
        if row["solved"]:
            good.add((row["task_id"], row["probe_index"]))
    scores = []
    for arm in arms:
        rows = [r for r in output["runs"] if r["arm"] == arm]
        recovered = {(r["task_id"], p["probe_index"]) for r in rows
                     for p in r["diagnostics"]["routing"]["probes"] if p.get("eligible")} & good
        scores.append(dict(
            policy="Soft L1" if arm in grid else "current screen",
            screen_multiplier=grid.get(arm), solved=0, tasks=len(rows),
            eligible=sum(r["diagnostics"]["routing"]["eligible_routes"] for r in rows),
            proposals=sum(len(r["trials"]) for r in rows),
            nonlinear_calls=sum(r["diagnostics"]["nonlinear_calls"] for r in rows),
            useful_routes_admitted=len(recovered),
            useful_tasks_admitted=len({key for key, _ in recovered}),
        ))
    grade(output, assessment, arms, STRESS_GATES)
    for arm, row in zip(arms, scores):
        row["solved"] = sum(r["solved"] for r in output["runs"] if r["arm"] == arm)
    baseline = scores[-1]["eligible"]
    for row in scores:
        row["volume_difference"] = row["eligible"]-baseline
    comparable = [r for r in scores[:-1] if abs(r["volume_difference"]) <= baseline*0.10]
    choice = min(comparable or scores[:-1], key=lambda r: (
        0 if comparable else abs(r["volume_difference"]), -r["solved"],
        r["nonlinear_calls"], r["proposals"], r["screen_multiplier"]))
    control = dict(forced_routes=len(forced), passed_development=sum(r["accepted"] for r in forced),
                   useful_routes=len(good), useful_tasks=len({key for key, _ in good}),
                   nonlinear_calls=sum(r["compute"]["nonlinear_calls"] for r in forced),
                   elapsed_ms=sum(r["elapsed_ms"] for r in forced))
    return dict(seed=108271, screen_multiplier=choice["screen_multiplier"],
                volume_fallback=not comparable, scores=scores, forced_control=control), output


def main(noise_aware=False, noise_sweep=False, estimated_noise=False, noise_stress=False, robust_stress=False, template_stress=False, ranked_stress=False, ambiguous_stress=False, adaptive_stress=False, soft_screen_stress=False):
    adaptive_stress = adaptive_stress or soft_screen_stress
    ambiguous_stress = ambiguous_stress or adaptive_stress
    ranked_stress = ranked_stress or ambiguous_stress
    private = Path(tempfile.mkdtemp(prefix="logos-locked-"))
    tuning = None
    arms, draws = ARMS, 12
    if noise_aware:
        tuning, tuning_trace = tune()
        write(private/"tuning.json", tuning_trace)
        arms, draws = "ABCDOE", 16
    gates, noise = GATES, NOISE
    thresholds = {"E": tuning["selected"]} if tuning else {}
    if noise_sweep:
        arms = "ABCDOE"
        gates, noise = SWEEP_GATES, SWEEP_NOISE
        thresholds = {"E": FROZEN_THRESHOLD}
    multipliers = {}
    if estimated_noise:
        tuning, tuning_trace = tune_estimator()
        write(private/"tuning.json", tuning_trace)
        arms, draws = "DFE", 16
        gates, noise = SWEEP_GATES, SWEEP_NOISE
        thresholds = {"F": FROZEN_THRESHOLD}
        multipliers = {"E": tuning["multiplier"]}
    if noise_stress:
        arms, draws = "DFE", 16
        gates, noise = STRESS_GATES, STRESS_NOISE
        thresholds = {"F": FROZEN_THRESHOLD}
        multipliers = {"E": STRESS_MULTIPLIER}
    robust_factors = {}
    template_only_arms = ""
    stress = noise_stress or robust_stress or template_stress or ranked_stress
    memory_limits = {}
    memory_margins = {}
    screen_multipliers = {}
    if robust_stress or template_stress:
        tuning, tuning_trace = tune_robust(template_only=template_stress)
        write(private/"tuning.json", tuning_trace)
        arms, draws = "DFE", 16
        gates, noise = STRESS_GATES, STRESS_NOISE
        multipliers = dict.fromkeys("FE", STRESS_MULTIPLIER)
        robust_factors = {"E": tuning["robust_factor"]}
        if template_stress:
            arms = "DFRE"
            multipliers["R"] = STRESS_MULTIPLIER
            robust_factors["R"] = 1.0
            template_only_arms = "E"
    if ranked_stress:
        if soft_screen_stress:
            tuning, tuning_trace = tune_soft_screen()
        elif adaptive_stress:
            tuning, tuning_trace = tune_adaptive_cap()
        else:
            tuning, tuning_trace = tune_memory_limits(ambiguous=ambiguous_stress)
        write(private/"tuning.json", tuning_trace)
        arms, draws = "DFE", 16
        gates, noise = STRESS_GATES, STRESS_NOISE
        multipliers = dict.fromkeys("FE", STRESS_MULTIPLIER)
        robust_factors = {"E": 2.0}
        template_only_arms = "E"
        if soft_screen_stress:
            arms = "RE"
            multipliers = dict.fromkeys(arms, STRESS_MULTIPLIER)
            robust_factors = dict.fromkeys(arms, 2.0)
            template_only_arms = arms
            memory_limits = dict.fromkeys(arms, 4)
            memory_margins = dict.fromkeys(arms, 0.15)
            screen_multipliers = {"E": tuning["screen_multiplier"]}
        elif adaptive_stress:
            arms = "DFRE"
            multipliers["R"] = STRESS_MULTIPLIER
            robust_factors["R"] = 2.0
            template_only_arms = "RE"
            memory_limits = {"E": 4, "R": 2}
            memory_margins = {"E": tuning["gap_ratio"]}
        else:
            memory_limits = {"E": tuning["memory_limit"]}
    seed = secrets.randbits(128)
    if noise_sweep or estimated_noise or stress:
        development, assessment = generate_sweep(seed, draws, stress=stress, ambiguous=ambiguous_stress)
    else:
        development, assessment = generate(seed, draws)
    dev_file, test_file = private/"development.json", private/"assessment.json"
    config = dict(records=development, arms=arms,
                  thresholds=thresholds, multipliers=multipliers, robust_factors=robust_factors,
                  template_only_arms=template_only_arms, memory_limits=memory_limits,
                  ambiguous=ambiguous_stress, memory_margins=memory_margins,
                  screen_multipliers=screen_multipliers)
    write(dev_file, config)
    write(test_file, assessment)
    del development, assessment
    source = [*sorted((ROOT/"src/logos").glob("*.py")), Path(__file__).resolve(),
              ROOT/"docs/decisions/006-locked-transfer.md"]
    if tuning or noise_sweep or stress:
        source.append(ROOT/"docs/decisions/007-noise-aware-routing.md")
    if noise_sweep or estimated_noise or stress:
        source.append(ROOT/"docs/decisions/008-noise-sweep.md")
    if estimated_noise or stress:
        source.append(ROOT/"docs/decisions/009-estimated-noise-routing.md")
    if stress:
        source.append(ROOT/"docs/decisions/010-noise-stress.md")
    if robust_stress or template_stress or ranked_stress:
        source.append(ROOT/"docs/decisions/011-robust-fitting.md")
    if template_stress or ranked_stress:
        source.append(ROOT/"docs/decisions/012-template-only-robustness.md")
    if ranked_stress:
        source.append(ROOT/"docs/decisions/013-ranked-memory-budget.md")
    if ambiguous_stress:
        source.append(ROOT/"docs/decisions/014-ambiguous-memory.md")
    if adaptive_stress:
        source.append(ROOT/"docs/decisions/015-adaptive-memory-cap.md")
    if soft_screen_stress:
        source.append(ROOT/"docs/decisions/017-soft-l1-screen.md")
    paths = [dev_file, test_file, *source]
    checksums = {str(path): digest(path) for path in paths}
    commit = subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip()
    manifest = dict(checksums=checksums, seed=seed, base_commit=commit,
                    gates=gates, budget=asdict(BUDGET), noise=noise, arms=arms, tuning=tuning,
                    thresholds=thresholds, multipliers=multipliers, robust_factors=robust_factors,
                    template_only_arms=template_only_arms, memory_limits=memory_limits,
                    ambiguous=ambiguous_stress, memory_margins=memory_margins,
                    screen_multipliers=screen_multipliers)
    manifest_file = private/"manifest.json"
    write(manifest_file, manifest)
    seal = digest(manifest_file)
    verify(paths, checksums)
    frozen = private/"candidates.json"
    with dev_file.open("rb") as inputs, frozen.open("xb") as results, (private/"worker.log").open("xb") as errors:
        subprocess.run([sys.executable, str(Path(__file__).resolve()), "--worker"],
                       cwd="/private/tmp" if Path("/private/tmp").exists() else tempfile.gettempdir(),
                       env={**os.environ, "PYTHONPATH": str(ROOT/"src")},
                       stdin=inputs, stdout=results, stderr=errors, check=True)
    candidate_digest = digest(frozen)
    verify(paths, checksums)
    output = json.loads(frozen.read_text())
    if "failure" in output:
        raise RuntimeError(output["failure"])
    grade(output, json.loads(test_file.read_text()), arms, gates)
    if digest(frozen) != candidate_digest or digest(manifest_file) != seal:
        raise ValueError("candidate or manifest changed during grading")
    output.update(schema=3, public=True, locked=True, arms=arms, seeds=list(range(draws)),
                  budget=asdict(BUDGET), source_budget=asdict(SOURCE_BUDGET), gates=gates,
                  noise=noise, suite_commitment=seal, candidate_sha256=candidate_digest,
                  base_commit=commit, source_sha256={p.name: checksums[str(p)] for p in source},
                  python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__)
    if tuning:
        output["tuning"] = tuning
    if noise_sweep or estimated_noise or stress:
        output["frozen_threshold"] = FROZEN_THRESHOLD
    if stress:
        output.update(stress=True, frozen_multiplier=STRESS_MULTIPLIER)
    if robust_stress or template_stress or ranked_stress:
        output["robust_stress"] = True
    if template_stress:
        output.update(template_stress=True, all_fit_factor=robust_factors["R"])
    if ranked_stress:
        output.update(ranked_stress=True, template_scale_factor=robust_factors["E"])
    if ambiguous_stress:
        output["ambiguous_stress"] = True
    if adaptive_stress:
        output["adaptive_stress"] = True
    if soft_screen_stress:
        output["soft_screen_stress"] = True
    output["summary"] = summarize(output)
    name = "noise_aware_transfer" if tuning else "locked_transfer"
    if noise_sweep:
        name = "noise_sweep"
    if estimated_noise:
        name = "estimated_noise_transfer"
    if noise_stress:
        name = "noise_stress"
    if robust_stress:
        name = "robust_stress"
    if template_stress:
        name = "template_stress"
    if ranked_stress:
        name = "ranked_stress"
    if ambiguous_stress:
        name = "ambiguous_stress"
    if adaptive_stress:
        name = "adaptive_stress"
    if soft_screen_stress:
        name = "soft_screen_stress"
    folder = ROOT/"artifacts"/name
    folder.mkdir(parents=True, exist_ok=True)
    for name, content in (("trace.json", output), ("summary.json", output["summary"])):
        with tempfile.NamedTemporaryFile(dir=folder, mode="w", delete=False) as temp:
            json.dump(content, temp, allow_nan=False)
            temp.write("\n")
        Path(temp.name).replace(folder/name)
    print(f"Private evaluation files retained in {private}")
    for arm, row in output["summary"].items():
        print(arm, row["solved"], row["tasks"], round(row["search_ms"], 2))


if __name__ == "__main__":
    if sys.argv[1:] == ["--worker"]:
        json.dump(worker(**json.load(sys.stdin)), sys.stdout, allow_nan=False)
    elif sys.argv[1:] in ([], ["--noise-aware"], ["--noise-sweep"], ["--estimated-noise"], ["--noise-stress"], ["--robust-stress"], ["--template-stress"], ["--ranked-stress"], ["--ambiguous-stress"], ["--adaptive-stress"], ["--soft-screen-stress"]):
        main(noise_aware=sys.argv[1:] == ["--noise-aware"],
             noise_sweep=sys.argv[1:] == ["--noise-sweep"],
             estimated_noise=sys.argv[1:] == ["--estimated-noise"],
             noise_stress=sys.argv[1:] == ["--noise-stress"],
             robust_stress=sys.argv[1:] == ["--robust-stress"],
             template_stress=sys.argv[1:] == ["--template-stress"],
             ranked_stress=sys.argv[1:] == ["--ranked-stress"],
             ambiguous_stress=sys.argv[1:] == ["--ambiguous-stress"],
             adaptive_stress=sys.argv[1:] == ["--adaptive-stress"],
             soft_screen_stress=sys.argv[1:] == ["--soft-screen-stress"])
    else:
        raise SystemExit("Usage: run_locked_transfer.py [--noise-aware | --noise-sweep | --estimated-noise | --noise-stress | --robust-stress | --template-stress | --ranked-stress | --ambiguous-stress | --adaptive-stress | --soft-screen-stress]")
