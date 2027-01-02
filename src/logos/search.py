"""Finite, cost-bounded discovery over low-degree integer polynomials."""

from dataclasses import dataclass
from itertools import product
import time
from typing import Iterator

from .contracts import Budget, DevelopmentTask, QualityGate
from .dsl import Expr, MAX_CONST, parse
from .evaluation import rmse


@dataclass(frozen=True)
class CandidateResult:
    expression: Expr
    train_rmse: float
    dev_rmse: float


@dataclass(frozen=True)
class SearchResult:
    best: CandidateResult | None
    evaluated: int
    invalid: int
    elapsed_seconds: float
    stop_reason: str
    passed_gate: bool
    first_success: int | None = None
    strategy: str = "bounded_integer_polynomial_enumerator_v1"


def polynomial(coefficients: tuple[int, ...]) -> Expr:
    """Represent c0+c1*x+c2*x² using only the trusted grammar."""
    terms = []
    for degree, coefficient in enumerate(coefficients):
        if coefficient == 0:
            continue
        if degree == 0:
            terms.append({"const": coefficient})
            continue
        base = {"var": "x"}
        if degree == 2:
            base = {"op": "square", "args": [base]}
        terms.append(
            base if coefficient == 1 else
            {"op": "mul", "args": [{"const": coefficient}, base]}
        )
    if not terms:
        return parse({"const": 0})
    expression = terms[0]
    for term in terms[1:]:
        expression = {"op": "add", "args": [expression, term]}
    return parse(expression)


def candidates(coefficient_limit: int = 5, max_degree: int = 2) -> Iterator[Expr]:
    if type(max_degree) is not int or not 0 <= max_degree <= 2:
        raise ValueError("max_degree must be in [0, 2]")
    if type(coefficient_limit) is not int or not 1 <= coefficient_limit <= MAX_CONST:
        raise ValueError("invalid coefficient_limit")
    values = sorted(range(-coefficient_limit, coefficient_limit + 1), key=lambda v: (abs(v), v))
    for degree in range(max_degree + 1):
        for coefficients in product(values, repeat=degree + 1):
            if degree and coefficients[-1] == 0:
                continue
            yield polynomial(coefficients)


def discover(
    task: DevelopmentTask,
    budget: Budget = Budget(),
    gate: QualityGate = QualityGate(),
    *,
    coefficient_limit: int = 5,
    max_degree: int = 2,
    trace: list[dict] | None = None,
) -> SearchResult:
    """Find an eligible program using only task.train and task.dev.

    A wall-clock bound is cooperative between candidates. Each candidate is a
    bounded AST, not autonomous Python code. Locked test cases are not accepted
    by this API.
    """
    start = time.monotonic()
    evaluated = invalid = 0
    first_success = None
    best = None
    best_rank = None
    stop_reason = "search_exhausted"
    for expression in candidates(coefficient_limit, max_degree):
        if evaluated >= budget.max_evaluations:
            stop_reason = "evaluation_budget"
            break
        if time.monotonic() - start >= budget.max_wall_seconds:
            stop_reason = "wall_budget"
            break
        evaluated += 1
        try:
            train_error = rmse(expression, task.train)
            dev_error = rmse(expression, task.dev)
        except ValueError as exc:
            if trace is not None:
                trace.append({"attempt": evaluated, "failure": str(exc)})
            invalid += 1
            continue
        eligible = gate.passes(train_error, dev_error)
        if trace is not None:
            trace.append({"attempt": evaluated, "train": train_error, "dev": dev_error,
                          "eligible": eligible})
        if eligible and first_success is None:
            first_success = evaluated
        rank = (not eligible, dev_error, expression.nodes, train_error, expression.content_hash)
        if best_rank is None or rank < best_rank:
            best_rank = rank
            best = CandidateResult(expression, train_error, dev_error)

    passed = best is not None and gate.passes(best.train_rmse, best.dev_rmse)
    return SearchResult(best, evaluated, invalid, time.monotonic() - start, stop_reason, passed, first_success)
