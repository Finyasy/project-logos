"""Advisory numerical signatures and training-only feedback for proposal search."""

from .contracts import DevelopmentTask
from .dsl import Expr


def fingerprint(expr: Expr, probes: tuple[float, ...]) -> tuple:
    """Only a grouping hint. Two distinct programs may agree on every probe."""
    out = []
    for x in probes:
        try:
            out.append(expr.evaluate(x))
        except ValueError:
            out.append(None)
    return tuple(out)


def feedback(task: DevelopmentTask, expr: Expr) -> dict:
    errors = []
    for i, s in enumerate(task.train):
        y_hat = expr.evaluate(s.x)
        errors.append({"sample": i, "x": s.x, "prediction": y_hat, "residual": s.y - y_hat})
    errors.sort(key=lambda row: (-abs(row["residual"]), row["sample"]))
    return {"split": "train", "residual_definition": "target - prediction",
            "largest_errors": errors[:3]}
