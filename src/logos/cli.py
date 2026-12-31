"""CLI for the offline discovery and replay tutorial."""

import argparse
import json
from pathlib import Path
import sys

from .benchmark import tutorial
from .contracts import Budget, QualityGate
from .evaluation import rmse
from .registry import SkillRegistry
from .search import discover


def demo(args: argparse.Namespace, registry: SkillRegistry) -> int:
    suite = tutorial(args.seed)
    budget = Budget(args.max_evaluations, args.max_wall_seconds)
    gate = QualityGate()
    # Only the development object is given to the search engine.
    result = discover(suite.development, budget, gate)
    report = {
        "task": suite.development.task_id,
        "seed": args.seed,
        "strategy": "bounded_integer_polynomial_enumerator_v1",
        "evaluated": result.evaluated,
        "invalid": result.invalid,
        "elapsed_seconds": result.elapsed_seconds,
        "stop_reason": result.stop_reason,
        "accepted": result.passed_gate,
        "benchmark": "public_synthetic_tutorial",
        "max_evaluations": budget.max_evaluations,
        "max_wall_seconds": budget.max_wall_seconds,
    }
    if result.best is not None:
        report.update(
            formula=result.best.expression.render(),
            train_rmse=result.best.train_rmse,
            dev_rmse=result.best.dev_rmse,
            ast_nodes=result.best.expression.nodes,
            artifact_bytes=len(result.best.expression.canonical_bytes()),
        )
    if result.passed_gate:
        skill_id = registry.promote(suite.development.task_id, result, gate)
        skill = registry.load(skill_id)
        report.update(
            skill_id=skill_id,
            interpolation_rmse=rmse(skill, suite.interpolation),
            extrapolation_rmse=rmse(skill, suite.extrapolation),
        )
    encoded = json.dumps(report, indent=2, allow_nan=False)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(encoded + "\n", encoding="utf-8")
    print(encoded)
    return 0 if result.passed_gate else 2


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="logos")
    parser.add_argument("--store", type=Path, default=Path("artifacts/skills"))
    sub = parser.add_subparsers(dest="command", required=True)
    demo_parser = sub.add_parser("demo", help="run the public offline discovery tutorial")
    demo_parser.add_argument("--seed", type=int, default=42)
    demo_parser.add_argument("--max-evaluations", type=int, default=2000)
    demo_parser.add_argument("--max-wall-seconds", type=float, default=30.0)
    demo_parser.add_argument("--report", type=Path)
    skills = sub.add_parser("skills")
    skills_sub = skills.add_subparsers(dest="action", required=True)
    skills_sub.add_parser("list")
    run = skills_sub.add_parser("run")
    run.add_argument("skill_id")
    run.add_argument("--x", type=float, required=True)
    args = parser.parse_args(argv)
    try:
        registry = SkillRegistry(args.store)
        if args.command == "demo":
            return demo(args, registry)
        if args.action == "list":
            for skill_id in registry.list_ids():
                expression = registry.load(skill_id)
                print(skill_id, expression.render())
            return 0
        print(json.dumps({"skill_id": args.skill_id, "x": args.x,
                          "y": registry.load(args.skill_id).evaluate(args.x)},
                         allow_nan=False))
        return 0
    except (ValueError, OSError) as exc:
        print(f"logos: {exc}", file=sys.stderr)
        return 2
