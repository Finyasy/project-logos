"""Composition of verified unary expressions through bounded tree substitution."""

from collections import Counter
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
