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
from .suite import FAMILIES, read_samples
from .evaluation import rmse
from .skills import compose, skill_templates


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
        "first_success": result.first_success,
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
    for command in ("discover", "compare", "census"):
        research = sub.add_parser(command)
        research.add_argument("--seed", type=int, default=42)
        research.add_argument("--report", type=Path)
        if command == "census":
            continue
        inputs = research.add_mutually_exclusive_group()
        inputs.add_argument("--family", choices=FAMILIES)
        inputs.add_argument("--data", nargs=2, type=Path, metavar=("TRAIN", "DEV"))
        research.add_argument("--max-evaluations", type=int, default=100)
        research.add_argument("--max-wall-seconds", type=float, default=30.0)
        research.add_argument("--penalty", type=int, choices=(0, 1, 3), default=1)
        research.add_argument("--skill", action="append", default=[], metavar="ID")
        research.add_argument("--template-source", action="append", default=[], metavar="ID",
                              help="mine and fit templates before basis search (2–8 IDs)")
        research.add_argument("--refine", action="store_true", help="fit a continuous frequency")
        if command == "discover":
            research.add_argument("--strategy", choices=("enumerate", "random", "residual"),
                                  default="residual")
        else:
            research.add_argument("--extra", action="append", choices=("torch", "pysr"), default=[])
    assess = sub.add_parser("assess", help="score a frozen skill on a separate x,y CSV")
    assess.add_argument("skill_id")
    assess.add_argument("holdout", type=Path)
    skills = sub.add_parser("skills")
    skills_sub = skills.add_subparsers(dest="action", required=True)
    skills_sub.add_parser("list")
    templates = skills_sub.add_parser("templates", help="find one varying numeric leaf")
    templates.add_argument("ids", nargs="+", help="two to eight saved skill IDs")
    templates.add_argument("--value", type=float, help="bind a candidate without saving it")
    run = skills_sub.add_parser("run")
    run.add_argument("skill_id")
    run.add_argument("--x", type=float, required=True)
    composition = skills_sub.add_parser("compose")
    composition.add_argument("outer")
    composition.add_argument("inner")
    composition.add_argument("--x", type=float, required=True)
    args = parser.parse_args(argv)
    try:
        registry = SkillRegistry(args.store)
        if args.command == "demo":
            return demo(args, registry)
        if args.command == "assess":
            skill = registry.load(args.skill_id)
            points = read_samples(args.holdout)
            print(json.dumps({"skill_id": args.skill_id, "samples": len(points),
                              "rmse": rmse(skill, points)}, allow_nan=False))
            return 0
        if args.command in ("discover", "compare", "census"):
            try:
                from .research import execute
            except ImportError as exc:
                parser.error(f"{exc}. Install the research extra with pip install -e '.[research]'")
            return execute(args, registry)
        if args.action == "templates":
            if not 2 <= len(args.ids) <= 8:
                parser.error("select two to eight skill IDs")
            programs = tuple(registry.load(i) for i in args.ids)
            rows = []
            for template in skill_templates(programs):
                row = {"pattern": template.pattern, "sources": template.sources}
                if args.value is not None:
                    row["candidate"] = template.bind(args.value).to_dict()
                rows.append(row)
            print(json.dumps(rows, indent=2, allow_nan=False))
            return 0
        if args.action == "compose":
            expr = compose(registry.load(args.outer), registry.load(args.inner))
            print(json.dumps({"expression": expr.render(), "x": args.x, "y": expr.evaluate(args.x)},
                             allow_nan=False))
            return 0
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
