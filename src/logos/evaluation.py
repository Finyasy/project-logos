"""Trusted numerical scoring (not part of the generated program)."""

import math
from .contracts import Sample
from .dsl import Expr


def rmse(expression: Expr, samples: tuple[Sample, ...]) -> float:
    if not samples:
        raise ValueError("cannot evaluate an empty sample set")
    residuals = [expression.evaluate(s.x) - s.y for s in samples]
    # hypot avoids overflow while aggregating bounded predictions.
    result = math.hypot(*residuals) / math.sqrt(len(residuals))
    if not math.isfinite(result):
        raise ValueError("non-finite metric")
    return result
