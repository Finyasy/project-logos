"""Bounded search over sparse sums of scalar basis functions."""

from dataclasses import asdict, dataclass
import math
from itertools import combinations
from collections import deque
import random
import time

import numpy as np

from .contracts import Budget, DevelopmentTask, QualityGate
from .diagnostics import feedback, fingerprint
from .dsl import Expr, parse
from .evaluation import rmse
from .fitting import fit, fit_template, FitStats
from .routing import select
from .search import CandidateResult, SearchResult
from .skills import complexity, compose, SkillTemplate

STRATEGIES = ("enumerate", "random", "residual")


def basis(skills: tuple[Expr, ...] = ()) -> tuple[Expr, ...]:
    x, one = {"var": "x"}, {"const": 1}
    square = {"op": "square", "args": [x]}
    positive = {"op": "add", "args": [one, square]}
    terms = [one, x, square, {"op": "mul", "args": [x, square]},
             {"op": "div", "args": [one, positive]},
             {"op": "exp", "args": [x]}, {"op": "log", "args": [positive]}]
    for k in range(1, 6):
        argument = {"op": "mul", "args": [{"const": k}, x]}
        terms.extend({"op": op, "args": [argument]} for op in ("sin", "cos"))
    bank = [parse(t) for t in terms]
    if len(skills) > 8:
        raise ValueError("at most eight injected skills")
    for skill in skills:
        bank.append(compose(skill, parse(x)))
    return tuple(dict.fromkeys(bank))


@dataclass
class Run:
    search: SearchResult
    trials: list[dict]
    diagnostics: dict


def rank_by_residual(matrix, y, pending, incumbent):
    """Propose a one-term extension using normalized correlation with train errors."""
    prefix, residual = incumbent
    denom = np.linalg.norm(matrix, axis=0)
    scores = np.abs(matrix.T @ residual) / np.maximum(denom, 1e-15)
    for i in np.argsort(-scores, kind="stable"):
        proposed = tuple(sorted((*prefix, int(i))))
        if proposed in pending:
            return proposed
    # Fallback preserves coverage if all extensions have already been tried.
    return next(iter(pending))


def search(task: DevelopmentTask, strategy="residual", *, seed=42, penalty=1,
           budget=Budget(100, 30), gate=QualityGate(), skills=(), refine=False,
           templates: tuple[SkillTemplate, ...] = (), replay: tuple[Expr, ...] = (),
           compose_memory=False, stop_first=False, selective=False, noise_threshold: float | None = None,
           noise_multiplier: float | None = None, robust_factor: float | None = None,
           robust_templates_only: bool = False, memory_attempts: int | None = None,
           memory_gap_ratio: float | None = None,
           soft_screen_multiplier: float | None = None) -> Run:
    if strategy not in STRATEGIES or penalty not in (0, 1, 3):
        raise ValueError("invalid strategy or penalty")
    if robust_factor is not None and (
        noise_multiplier is None or not math.isfinite(robust_factor) or robust_factor <= 0
    ):
        raise ValueError("robust fitting requires noise estimation and a positive factor")
    start = time.monotonic()
    if len(replay) > 8 or len(templates) > 128:
        raise ValueError("memory limit exceeded")
    queue = deque(("template", t, None) for t in templates)
    if compose_memory:
        queue.extend(("composition", t, skill) for t in templates for skill in replay)
    exact = [("replay", None, skill) for skill in replay]
    routing = None
    if (selective or noise_threshold is not None or noise_multiplier is not None
            or memory_attempts is not None or memory_gap_ratio is not None
            or soft_screen_multiplier is not None):
        selected, routing = select(task.train, exact + list(queue),
                                   noise_threshold=noise_threshold, noise_multiplier=noise_multiplier,
                                   memory_attempts=memory_attempts, memory_gap_ratio=memory_gap_ratio,
                                   soft_screen_multiplier=soft_screen_multiplier)
        queue = deque(selected)
    else:
        queue.extend(exact)
    scale = None
    if robust_factor is not None:
        sigma = routing["noise_estimate"]
        if sigma is not None and sigma >= 0.005:
            scale = max(0.005, sigma*robust_factor)
    basis_scale = None if robust_templates_only else scale
    bank = basis(skills)
    x = np.array([s.x for s in task.train], dtype=float)
    y = np.array([s.y for s in task.train], dtype=float)
    columns = []
    rejected = []
    for term in bank:
        try:
            columns.append([term.evaluate(v.x) for v in task.train])
        except ValueError as exc:
            rejected.append({"term": term.render(), "reason": str(exc)})
            columns.append(None)
    usable = [i for i, col in enumerate(columns) if col is not None]
    matrix = np.column_stack([np.zeros(len(x)) if c is None else c for c in columns])
    # At most three terms. Only identical normalized ASTs are deduplicated.
    order = [ids for k in (1, 2, 3) for ids in combinations(usable, k)]
    sizes = [term.nodes for term in bank]
    order.sort(key=lambda ids: sum(sizes[i] for i in ids) + len(ids) - 1)
    if strategy == "random":
        random.Random(seed).shuffle(order)
    pending = dict.fromkeys(order)
    incumbent = ((), y)
    lowest_train = float("inf")
    winner = best_rank = first = None
    trials, stats, signatures = [], FitStats(), {}
    invalid = collisions = 0
    stop = "search_exhausted"
    compute = []
    first_ms = None
    while queue or pending:
        if len(trials) >= budget.max_evaluations:
            stop = "evaluation_budget"
            break
        if time.monotonic() - start >= budget.max_wall_seconds:
            stop = "wall_budget"
            break
        row = {"attempt": len(trials) + 1}
        trials.append(row)
        try:
            if queue:
                kind, template, skill = queue.popleft()
                row["kind"] = kind
                if skill is not None:
                    row["skill"] = skill.content_hash
                if template is not None:
                    row.update(pattern=template.pattern, sources=template.sources)
                    expr = fit_template(template, skill, task.train, stats, scale=scale)
                else:
                    expr = skill
            else:
                stats.ranking_calls += int(strategy == "residual")
                ids = (rank_by_residual(matrix, y, pending, incumbent)
                       if strategy == "residual" else next(iter(pending)))
                del pending[ids]
                row.update(kind="basis", terms=list(ids))
                expr = fit(tuple(bank[i] for i in ids), matrix[:, ids], x, y, stats, refine, scale=basis_scale)
            train, dev = rmse(expr, task.train), rmse(expr, task.dev)
            signature = fingerprint(expr, tuple(s.x for s in task.train[:10]))
            if signature in signatures:
                collisions += 1
                row["same_probe_as"] = signatures[signature]
            signatures.setdefault(signature, len(trials))
            cost = complexity(expr, penalty)
            ok = gate.passes(train, dev)
            row.update(train_rmse=train, dev_rmse=dev, nodes=expr.nodes, cost=cost,
                       fitted=complexity(expr, 1)-expr.nodes, eligible=ok,
                       expression=expr.to_dict())
            if row["kind"] == "basis" and train < lowest_train:
                lowest_train = train
                incumbent = (ids, y - np.array([expr.evaluate(s.x) for s in task.train]))
            if ok and first is None:
                first = len(trials)
                first_ms = (time.monotonic() - start) * 1000
            # Among acceptable fits prefer simplicity. Otherwise show the lowest dev loss.
            rank = (not ok, cost if ok else dev, dev, cost, expr.content_hash)
            if best_rank is None or rank < best_rank:
                winner = CandidateResult(expr, train, dev)
                best_rank = rank
        except (ValueError, FloatingPointError, np.linalg.LinAlgError) as exc:
            row["failure"] = str(exc)
            invalid += 1
        compute.append(dict(asdict(stats), elapsed_ms=(time.monotonic() - start) * 1000))
        if stop_first and first is not None:
            stop = "quality_gate"
            break
    result = SearchResult(winner, len(trials), invalid, time.monotonic()-start, stop,
                          first is not None, first, "sparse_" + strategy)
    diagnostics = dict(asdict(stats), compute=compute, first_success_ms=first_ms,
                       elapsed_ms=result.elapsed_seconds * 1000, probe_matches=collisions, excluded_terms=rejected,
                       basis=[e.render() for e in bank], penalty=penalty, refine=refine,
                       training_feedback=feedback(task, winner.expression) if winner else None)
    if robust_factor is not None:
        diagnostics["robust_fitting"] = dict(factor=robust_factor, scale=scale,
                                             scope="templates" if robust_templates_only else "all")
    if routing is not None:
        diagnostics["routing"] = routing
    return Run(result, trials, diagnostics)
