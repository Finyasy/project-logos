"""Composition of verified unary expressions through bounded tree substitution."""

from collections import Counter
from dataclasses import dataclass
import json

from .dsl import Expr, MAX_NODES, parse


def walk(tree: Expr):
    yield tree
    for child in tree.args:
        yield from walk(child)


def complexity(tree: Expr, penalty: int = 1) -> int:
    """Each fitted occurrence is independent in the current tree grammar."""
    if penalty not in (0, 1, 3):
        raise ValueError("penalty must be 0, 1 or 3")
    return tree.nodes + penalty * sum(n.op == "fit" for n in walk(tree))


def compose(outer: Expr, inner: Expr) -> Expr:
    """Inline a call and revalidate the full expansion, including depth."""
    occurrences = sum(n.op == "var" for n in walk(outer))
    if not occurrences:
        raise ValueError("outer skill ignores its argument")
    if outer.nodes + occurrences * (inner.nodes - 1) > MAX_NODES:
        raise ValueError("expanded expression too large")

    def expand(node):
        if node.op == "var":
            return inner.to_dict()
        if not node.args:
            return node.to_dict()
        return {"op": node.op, "args": [expand(c) for c in node.args]}

    return parse(expand(outer))


def shared_subtrees(programs: list[Expr]) -> list[Expr]:
    """Mine exact unary subtrees recurring across distinct selected programs."""
    counts = Counter()
    for tree in set(programs):
        counts.update({node for node in walk(tree) if node.args
                       and any(part.op == "var" for part in walk(node))})
    return sorted((node for node, count in counts.items() if count >= 2),
                  key=lambda node: (-counts[node], node.nodes, node.content_hash))


@dataclass(frozen=True)
class SkillTemplate:
    pattern: dict
    sources: dict[str, int | float]

    def bind(self, value: float) -> Expr:
        """Replace the descriptive marker before validating the entire tree."""
        def substitute(node):
            if node == {"parameter": "c"}:
                return {"fit": value}
            if "args" not in node:
                return node
            return {"op": node["op"], "args": [substitute(c) for c in node["args"]]}

        return parse(substitute(self.pattern))


def _patterns(tree: Expr):
    """Yield one masked tree per numeric leaf, preserving all other constants."""
    if tree.op in ("fit", "const"):
        yield {"parameter": "c"}, tree.value
    for index, child in enumerate(tree.args):
        for pattern, value in _patterns(child):
            args = [c.to_dict() for c in tree.args]
            args[index] = pattern
            # Masking can change the canonical position of a commutative child.
            if tree.op in ("add", "mul"):
                args.sort(key=lambda a: json.dumps(a, sort_keys=True))
            yield {"op": tree.op, "args": args}, value


def skill_templates(programs: tuple[Expr, ...]) -> list[SkillTemplate]:
    """Group selected whole programs by structure with one free number."""
    if not 2 <= len(programs) <= 8:
        raise ValueError("select two to eight skills")
    groups: dict[str, dict[str, int | float]] = {}
    for tree in programs:
        if not any(node.op == "var" for node in walk(tree)):
            continue
        source = tree.content_hash
        for pattern, value in _patterns(tree):
            key = json.dumps(pattern, sort_keys=True)
            groups.setdefault(key, {})[source] = value
    return [SkillTemplate(json.loads(key), dict(sorted(sources.items())))
            for key, sources in sorted(groups.items()) if len(set(sources.values())) >= 2]
