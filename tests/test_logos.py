import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from logos.benchmark import tutorial
from logos.contracts import Budget, QualityGate, DevelopmentTask
from logos.dsl import parse, loads
from logos.evaluation import rmse
from logos.registry import SkillRegistry
from logos.search import candidates, discover


class DSLTests(unittest.TestCase):
    def test_parse_evaluate_roundtrip(self):
        expression = parse({"op": "add", "args": [{"const": 5}, {"var": "x"}]})
        self.assertEqual(expression.evaluate(7), 12)
        self.assertEqual(loads(expression.canonical_bytes()), expression)

    def test_commutative_canonicalization(self):
        a = parse({"op": "add", "args": [{"const": 5}, {"var": "x"}]})
        b = parse({"op": "add", "args": [{"var": "x"}, {"const": 5}]})
        self.assertEqual(a.content_hash, b.content_hash)

    def test_reject_malformed_and_unsafe_nodes(self):
        invalid = [
            {"const": True}, {"const": 17}, {"const": 0.5}, {"var": "secret"},
            {"op": "__import__", "args": []}, {"op": "add", "args": [{"const": 1}]},
            {"op": "mul", "args": "x"}, {"var": "x", "extra": 1},
        ]
        for node in invalid:
            with self.subTest(node=node), self.assertRaises(ValueError):
                parse(node)

    def test_depth_and_node_limits(self):
        deep = {"var": "x"}
        for _ in range(10):
            deep = {"op": "square", "args": [deep]}
        with self.assertRaises(ValueError):
            parse(deep)
        wide = {"var": "x"}
        for _ in range(5):
            wide = {"op": "add", "args": [wide, wide]}
        with self.assertRaises(ValueError):
            parse(wide)

    def test_reject_bad_input_and_magnitude(self):
        expression = parse({"op": "square", "args": [{"var": "x"}]})
        for value in [True, float("nan"), float("inf"), 1e10, 10**1000]:
            with self.subTest(value=str(value)[:40]), self.assertRaises(ValueError):
                expression.evaluate(value)

    def test_size_limit(self):
        with self.assertRaises(ValueError):
            loads(b" " * 5000)


class DiscoveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.suite = tutorial()
        cls.result = discover(cls.suite.development)

    def test_sample_splits_disjoint(self):
        split_sets = [
            {s.x for s in split} for split in
            (self.suite.development.train, self.suite.development.dev,
             self.suite.interpolation, self.suite.extrapolation)
        ]
        for i, a in enumerate(split_sets):
            for b in split_sets[i+1:]:
                self.assertFalse(a & b)

    def test_task_rejects_overlap(self):
        samples = self.suite.development.train
        with self.assertRaises(ValueError):
            DevelopmentTask("bad", samples, samples)

    def test_candidates_unique(self):
        hashes = [candidate.content_hash for candidate in candidates(2)]
        self.assertEqual(len(hashes), len(set(hashes)))
        self.assertEqual(len(hashes), 125)

    def test_budget_and_abstention(self):
        result = discover(self.suite.development, Budget(max_evaluations=1))
        self.assertEqual(result.evaluated, 1)
        self.assertFalse(result.passed_gate)
        self.assertEqual(result.stop_reason, "evaluation_budget")
        with tempfile.TemporaryDirectory() as directory, self.assertRaises(ValueError):
            SkillRegistry(Path(directory)).promote("task", result, QualityGate())

    def test_hidden_from_search_samples(self):
        self.assertTrue(self.result.passed_gate)
        self.assertLessEqual(self.result.evaluated, 2000)
        expression = self.result.best.expression
        self.assertLess(rmse(expression, self.suite.interpolation), 1e-8)
        self.assertLess(rmse(expression, self.suite.extrapolation), 1e-8)
        self.assertEqual(expression.evaluate(7), 166)

    def test_registry_replay_fresh_process_and_tamper(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            registry = SkillRegistry(path)
            skill_id = registry.promote("tutorial", self.result, QualityGate())
            self.assertEqual(SkillRegistry(path).load(skill_id).evaluate(7), 166)
            result = subprocess.run(
                [sys.executable, "-m", "logos", "--store", directory,
                 "skills", "run", skill_id, "--x", "7"],
                check=True, capture_output=True, text=True,
            )
            self.assertEqual(json.loads(result.stdout)["y"], 166)
            manifest_path = path / f"{skill_id}.json"
            manifest = json.loads(manifest_path.read_text())
            manifest["expression"] = {"const": 0}
            manifest_path.write_text(json.dumps(manifest))
            with self.assertRaises(ValueError):
                registry.load(skill_id)
            with self.assertRaises(ValueError):
                registry.load("../invalid")

    def test_invalid_budgets(self):
        for limit in (0, -1, True, 100001):
            with self.assertRaises(ValueError):
                Budget(max_evaluations=limit)
        with self.assertRaises(ValueError):
            Budget(max_wall_seconds=math.inf)


if __name__ == "__main__":
    unittest.main()
