"""A minimal scalar arithmetic DSL; no eval, exec, imports or arbitrary code."""

from __future__ import annotations

from dataclasses import dataclass
import json
import math
from typing import Any

UNARY = {"sin": math.sin, "cos": math.cos, "exp": math.exp, "log": math.log}
MAX_NODES = 32
MAX_DEPTH = 8
MAX_CONST = 16
MAX_MAGNITUDE = 1e12
MAX_ARTIFACT_BYTES = 4096
ARITIES = {"add": 2, "sub": 2, "mul": 2, "square": 1,
           "div": 2, "sin": 1, "cos": 1, "exp": 1, "log": 1}


@dataclass(frozen=True)
class Expr:
    op: str
    args: tuple[Expr, ...] = ()
    value: int | float | None = None

    @property
    def nodes(self) -> int:
        return 1 + sum(child.nodes for child in self.args)

    def to_dict(self) -> dict[str, Any]:
        if self.op == "fit":
            return {"fit": self.value}
        if self.op == "const":
            return {"const": self.value}
        if self.op == "var":
            return {"var": "x"}
        return {"op": self.op, "args": [child.to_dict() for child in self.args]}

    def canonical_bytes(self) -> bytes:
        return json.dumps(
            self.to_dict(), sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode("utf-8")

    @property
    def content_hash(self) -> str:
        import hashlib

        return hashlib.sha256(self.canonical_bytes()).hexdigest()

    def render(self) -> str:
        if self.op in ("const", "fit"):
            return str(self.value)
        if self.op == "var":
            return "x"
        if self.op == "square":
            return f"({self.args[0].render()})^2"
        if self.op in ("sin", "cos", "exp", "log"):
            return f"{self.op}({self.args[0].render()})"
        symbols = {"add": "+", "sub": "-", "mul": "*", "div": "/"}
        return f"({self.args[0].render()} {symbols[self.op]} {self.args[1].render()})"

    def evaluate(self, x: float) -> float:
        """Evaluate an already validated expression on one bounded finite scalar."""
        if type(x) not in (float, int) or not -MAX_MAGNITUDE <= x <= MAX_MAGNITUDE:
            raise ValueError("input must be a finite bounded scalar")

        def visit(expr: Expr) -> float:
            if expr.op in ("const", "fit"):
                result = float(expr.value)  # validated by parse()
            elif expr.op == "var":
                result = float(x)
            elif expr.op in ("square", "sin", "cos", "exp", "log"):
                a = visit(expr.args[0])
                if expr.op == "log" and a <= 0:
                    raise ValueError("log domain")
                if expr.op == "exp" and a > math.log(MAX_MAGNITUDE):
                    raise ValueError("exp magnitude limit")
                result = a * a if expr.op == "square" else UNARY[expr.op](a)
            else:
                a, b = (visit(child) for child in expr.args)
                if expr.op == "add":
                    result = a + b
                elif expr.op == "sub":
                    result = a - b
                elif expr.op == "div":
                    if abs(b) < 1e-12:
                        raise ValueError("near-zero denominator")
                    result = a / b
                elif expr.op == "mul":
                    result = a * b
                else:
                    raise ValueError("unknown operator")
            if not math.isfinite(result) or abs(result) > MAX_MAGNITUDE:
                raise ValueError("numeric magnitude limit exceeded")
            return result

        return visit(self)


def parse(value: Any) -> Expr:
    """Validate exact JSON shapes, bounded integers, arity, node count and depth."""
    count = 0

    def visit(node: Any, depth: int) -> Expr:
        nonlocal count
        count += 1
        if count > MAX_NODES or depth > MAX_DEPTH:
            raise ValueError("expression complexity limit exceeded")
        if type(node) is not dict:
            raise ValueError("each expression node must be an object")
        keys = set(node)
        if keys == {"fit"}:
            value = node["fit"]
            if type(value) not in (int, float) or not -MAX_CONST <= value <= MAX_CONST:
                raise ValueError("fitted constant outside bounds")
            return Expr("fit", value=float(value))
        if keys == {"const"}:
            constant = node["const"]
            if type(constant) is not int or abs(constant) > MAX_CONST:
                raise ValueError("constant must be a bounded integer")
            return Expr("const", value=constant)
        if keys == {"var"}:
            if node["var"] != "x":
                raise ValueError("unknown variable")
            return Expr("var")
        if keys != {"op", "args"}:
            raise ValueError("unknown expression shape")
        op, args = node["op"], node["args"]
        if type(op) is not str or op not in ARITIES:
            raise ValueError("unknown operator")
        if type(args) is not list or len(args) != ARITIES[op]:
            raise ValueError("invalid operator arity")
        children = tuple(visit(child, depth + 1) for child in args)
        if op in ("add", "mul"):
            children = tuple(sorted(children, key=lambda e: e.canonical_bytes()))
        return Expr(op, children)

    result = visit(value, 1)
    if len(result.canonical_bytes()) > MAX_ARTIFACT_BYTES:
        raise ValueError("expression artifact too large")
    return result


def loads(raw: bytes) -> Expr:
    if len(raw) > MAX_ARTIFACT_BYTES:
        raise ValueError("expression artifact too large")
    try:
        return parse(json.loads(raw))
    except (UnicodeError, json.JSONDecodeError, RecursionError) as exc:
        raise ValueError("invalid expression JSON") from exc
