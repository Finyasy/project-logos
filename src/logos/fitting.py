"""Linear least squares with optional bounded frequency refinement."""

from dataclasses import dataclass
from functools import reduce
from inspect import signature
import numpy as np
from scipy.optimize import least_squares, lsq_linear
from .dsl import Expr, MAX_CONST, parse
from .skills import SkillTemplate, compose

HAS_CALLBACK = "callback" in signature(least_squares).parameters


@dataclass
class FitStats:
    linear_solves: int = 0
    nonlinear_calls: int = 0
    jacobian_calls: int = 0
    unfinished: int = 0
    bounded_linear_steps: int = 0
    optimizer_steps: int | None = 0 if HAS_CALLBACK else None
    ranking_calls: int = 0
    robust_calls: int = 0


def _optimize(residual, start, bounds, stats, *, scale=None, jacobian=None):
    def count_step(x):
        stats.optimizer_steps += 1

    options = {"callback": count_step} if HAS_CALLBACK else {}
    if scale is not None:
        options.update(loss="soft_l1", f_scale=scale)
    if jacobian is not None:
        options["jac"] = jacobian
    result = least_squares(residual, np.atleast_1d(start), bounds=bounds, max_nfev=20,
                           ftol=1e-12, gtol=1e-12, xtol=1e-12, **options)
    stats.jacobian_calls += result.njev or 0
    stats.unfinished += int(not result.success)
    return result.x


def fit_template(template: SkillTemplate, inner: Expr | None, train, stats: FitStats, *, scale=None) -> Expr:
    """One bounded local fit from the median observed source value."""
    def build(value):
        bound = template.bind(value)
        return compose(bound, inner) if inner is not None else bound

    def residual(params):
        stats.nonlinear_calls += 1
        stats.robust_calls += int(scale is not None)
        expr = build(float(params[0]))
        return np.array([expr.evaluate(s.x) - s.y for s in train])

    start = float(np.median(list(template.sources.values())))
    result = _optimize(residual, start, (-MAX_CONST, MAX_CONST), stats, scale=scale)
    return build(float(result[0]))


def solve(matrix, target, stats):
    stats.linear_solves += 1
    weights, _, rank, _ = np.linalg.lstsq(matrix, target, rcond=None)
    if rank != matrix.shape[1]:
        raise ValueError("rank deficient basis")
    if np.max(np.abs(weights)) > MAX_CONST:
        result = lsq_linear(matrix, target, bounds=(-MAX_CONST, MAX_CONST), max_iter=50)
        stats.bounded_linear_steps += result.nit
        if not result.success:
            raise ValueError("bounded linear fit failed")
        weights = result.x
    return weights


def fit(terms: tuple[Expr, ...], matrix, x, y, stats: FitStats, refine: bool, *, scale=None) -> Expr:
    weights = solve(matrix, y, stats)
    terms = list(terms)
    # Only refine the single generated frequency in a one-harmonic structure.
    harmonics = [i for i, t in enumerate(terms) if t.op in ("sin", "cos")
                 and t.args[0].op == "mul"
                 and {child.op for child in t.args[0].args} == {"const", "var"}]
    if refine and len(harmonics) == 1 and np.linalg.norm(matrix @ weights - y) > 1e-10:
        i = harmonics[0]
        trig = np.sin if terms[i].op == "sin" else np.cos
        initial = next(n.value for n in terms[i].args[0].args if n.op == "const")

        def residual(params):
            stats.nonlinear_calls += 1
            trial = matrix.copy()
            trial[:, i] = trig(params[0] * x)
            return trial @ solve(trial, y, stats) - y

        # One scalar frequency, with all linear coefficients profiled out.
        omega = float(_optimize(residual, initial, (initial - 0.5, initial + 0.5), stats)[0])
        matrix = matrix.copy()
        matrix[:, i] = trig(omega * x)
        weights = solve(matrix, y, stats)
        terms[i] = parse({"op": terms[i].op, "args": [
            {"op": "mul", "args": [{"var": "x"}, {"fit": omega}]}]})

    if scale is not None:
        def weighted_residual(parameters):
            stats.nonlinear_calls += 1
            stats.robust_calls += 1
            return matrix @ parameters - y

        def jacobian(_parameters):
            # SciPy may rescale the returned Jacobian in place.
            return matrix.copy()

        weights = _optimize(weighted_residual, weights, (-MAX_CONST, MAX_CONST),
                            stats, scale=scale, jacobian=jacobian)

    def scaled(t, weight):
        scalar = {"fit": float(weight)}
        if t.op == "const" and t.value == 1:
            return scalar
        return {"op": "mul", "args": [scalar, t.to_dict()]}

    pieces = [scaled(t, w) for t, w in zip(terms, weights)]
    return parse(reduce(lambda a, b: {"op": "add", "args": [a, b]}, pieces))
