"""Regression tests for the public symbolic research pilot."""

import importlib.util
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from logos.contracts import Budget, DevelopmentTask, Sample, QualityGate
from logos.diagnostics import feedback, fingerprint
from logos.dsl import parse, loads
from logos.registry import SkillRegistry
from logos.skills import complexity, compose, shared_subtrees
from logos.suite import fixture

HAS_RESEARCH = all(importlib.util.find_spec(name) for name in ("numpy", "scipy"))
if HAS_RESEARCH:
    from logos.baselines import baseline
    from logos.census import census
    from logos.symbolic import search, STRATEGIES

X = {"var": "x"}
SQ = {"op": "square", "args": [X]}


class ExpressionTests(unittest.TestCase):
    def test_domains_and_roundtrip(self):
        for name in ("log", "exp", "sin", "cos"):
            expr = parse({"op": name, "args": [X]})
            self.assertEqual(loads(expr.canonical_bytes()).evaluate(1.5), getattr(math, name)(1.5))
        for expr, value in [
            ({"op": "log", "args": [X]}, 0),
            ({"op": "exp", "args": [X]}, 1000),
            ({"op": "div", "args": [X, X]}, 1e-16),
        ]:
            with self.assertRaises(ValueError):
                parse(expr).evaluate(value)
        for v in (math.inf, math.nan, True, 16.01, [], "x"):
            with self.assertRaises(ValueError):
                parse({"fit": v})

    def test_penalty_tracks_origin(self):
        self.assertEqual(complexity(parse({"const": 2}), 3), 1)
        self.assertEqual(complexity(parse({"fit": 2}), 3), 4)
        with self.assertRaises(ValueError):
            complexity(parse(X), -1)

    def test_feedback_does_not_serialize_dev(self):
        train = tuple(Sample(i, i*i) for i in range(5))
        a = DevelopmentTask("a", train, (Sample(99, 1234),))
        b = DevelopmentTask("b", train, (Sample(99, -4567),))
        result = feedback(a, parse(X))
        self.assertEqual(result, feedback(b, parse(X)))
        self.assertEqual([e["residual"] for e in result["largest_errors"]], [12, 6, 2])

    def test_probe_collisions_and_domain_masks(self):
        self.assertEqual(fingerprint(parse(X), (0, 1)), fingerprint(parse(SQ), (0, 1)))
        self.assertNotEqual(parse(X).content_hash, parse(SQ).content_hash)
        self.assertEqual(fingerprint(parse({"op": "log", "args": [X]}), (-1, 1)), (None, 0))

    def test_composition_and_mining(self):
        first, second = [parse({"op": "add", "args": [SQ, {"const": i}]}) for i in (1, 2)]
        self.assertEqual(shared_subtrees([first, second]), [parse(SQ)])
        self.assertEqual(shared_subtrees([first, first]), [])
        self.assertEqual(compose(first, second).evaluate(2), 37)
        deep = parse(SQ)
        for _ in range(5):
            deep = compose(parse(SQ), deep)
        with self.assertRaises(ValueError):
            compose(deep, deep)


@unittest.skipUnless(HAS_RESEARCH, "requires research extra")
class ResearchTests(unittest.TestCase):
    def test_mixed_and_log_counts(self):
        task = fixture("mixed").development
        for mode in STRATEGIES:
            run = search(task, mode)
            self.assertEqual(len(run.trials), run.search.evaluated)
            self.assertEqual(len({tuple(t["terms"]) for t in run.trials}), 100)
            self.assertTrue(run.search.passed_gate)
            self.assertEqual(run.search.first_success,
                             next(t["attempt"] for t in run.trials if t.get("eligible")))
        self.assertEqual(search(task, budget=Budget(2)).search.first_success, 2)

    def test_refinement_and_abstention(self):
        task = fixture("offgrid").development
        self.assertFalse(search(task, budget=Budget(4)).search.passed_gate)
        run = search(task, budget=Budget(4), refine=True)
        self.assertTrue(run.search.passed_gate)
        self.assertGreater(run.diagnostics["nonlinear_calls"], 0)
        self.assertLess(run.search.best.dev_rmse, 1e-8)
        self.assertFalse(search(fixture("outside").development).search.passed_gate)

    def test_repeatability_and_budget(self):
        task = fixture("quadratic").development
        runs = [search(task, "random", seed=11, budget=Budget(3)) for _ in range(2)]
        self.assertEqual(runs[0].trials, runs[1].trials)
        self.assertEqual(runs[0].search.evaluated, 3)
        self.assertEqual(runs[0].search.stop_reason, "evaluation_budget")
        self.assertTrue(search(task).search.passed_gate)

    def test_registry_and_injection(self):
        task = fixture("mixed").development
        with tempfile.TemporaryDirectory() as tmp:
            store = SkillRegistry(Path(tmp))
            key = store.promote(task.task_id, search(task, budget=Budget(2)).search, QualityGate())
            self.assertEqual(store.manifest(key)["generator"], "sparse_residual")
            skill = store.load(key)
            reuse = search(task, skills=(skill,), budget=Budget(1))
            self.assertTrue(reuse.search.passed_gate)
            proc = subprocess.run([sys.executable, "-m", "logos", "--store", tmp, "skills",
                                   "run", key, "--x", "3"], capture_output=True,
                                  text=True, check=True)
            self.assertAlmostEqual(json.loads(proc.stdout)["y"], 9 + 2*math.sin(9))

    def test_census(self):
        report = census()
        self.assertEqual(report["tasks"], 1331)
        for row in report["search"]:
            self.assertEqual(row["success"], row["limit"])
            self.assertEqual(sum(row["by_degree"]), row["success"])
        self.assertEqual(report["known_basis"]["rounded"]["success"], 1331)

    def test_baselines(self):
        import numpy as np
        task = fixture("quadratic").development
        for name in ("linear", "mean", "quadratic"):
            predict, info = baseline(name, task.train, 42)
            result = predict(np.array([2.0]))
            self.assertTrue(np.isfinite(result).all())
            self.assertGreater(info["parameter_bytes"], 0)
            if name == "quadratic":
                self.assertAlmostEqual(result[0], 10.3)

    def test_assess_separate_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, values in [("train", range(-4, 4)), ("dev", range(4, 8)),
                                 ("holdout", range(8, 13))]:
                (root/name).write_text("x,y\n" + "".join(f"{x},{x*1.625}\n" for x in values))
            cmd = [sys.executable, "-m", "logos", "--store", tmp]
            fit = subprocess.run(cmd + ["discover", "--data", root/"train", root/"dev",
                                        "--max-evaluations", "3"], capture_output=True,
                                 text=True, check=True)
            result = json.loads(fit.stdout)["results"][0]
            self.assertNotIn("extrapolation", result)
            check = subprocess.run(cmd + ["assess", result["skill_id"], root/"holdout"],
                                   text=True, capture_output=True, check=True)
            self.assertLess(json.loads(check.stdout)["rmse"], 1e-8)

    def test_cli_report_and_abstention(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"report.json"
            proc = subprocess.run([sys.executable, "-m", "logos", "--store", tmp, "discover",
                                   "--family", "outside", "--max-evaluations", "5",
                                   "--report", str(path)], capture_output=True, text=True)
            self.assertEqual(proc.returncode, 2)
            row = json.loads(path.read_text())["results"][0]
            self.assertEqual(len(row["trials"]), 5)
            self.assertNotIn("skill_id", row)
            self.assertEqual(SkillRegistry(Path(tmp)).list_ids(), [])


if __name__ == "__main__":
    unittest.main()
