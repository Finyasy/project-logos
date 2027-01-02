import importlib.util
import unittest

from logos.contracts import Budget, DevelopmentTask, Sample
from logos.search import polynomial
from logos.skills import skill_templates
from logos.suite import fixture

HAS_RESEARCH = all(importlib.util.find_spec(name) for name in ("numpy", "scipy"))
if HAS_RESEARCH:
    from logos.symbolic import search
    from logos.transfer import experiment


@unittest.skipUnless(HAS_RESEARCH, "requires research extra")
class TransferTests(unittest.TestCase):
    def setUp(self):
        self.source = (polynomial((1, 0, 1)), polynomial((4, 0, 1)))
        self.templates = tuple(skill_templates(self.source))

    def test_fit_without_dev_leakage(self):
        points = tuple(Sample(x, x*x+7) for x in range(6))
        def run(dev):
            return search(DevelopmentTask("test", points[:4], dev),
                          templates=self.templates, budget=Budget(1))
        good = run(points[4:])
        bad = run((Sample(4, 0),))
        self.assertTrue(good.search.passed_gate)
        self.assertFalse(bad.search.passed_gate)
        self.assertEqual(good.search.best.expression, bad.search.best.expression)
        self.assertAlmostEqual(good.search.best.expression.evaluate(0), 7)
        self.assertGreater(good.diagnostics["nonlinear_calls"], 0)

    def test_replay_charged_and_fallback(self):
        task = fixture("mixed").development
        run = search(task, replay=self.source, budget=Budget(2))
        self.assertFalse(run.search.passed_gate)
        self.assertIsNone(run.diagnostics["first_success_ms"])
        self.assertEqual(run.diagnostics["ranking_calls"], 0)
        run = search(task, replay=self.source, stop_first=True)
        self.assertEqual(run.search.first_success, 4)
        self.assertEqual(run.search.evaluated, 4)
        self.assertLessEqual(run.diagnostics["first_success_ms"], run.search.elapsed_seconds*1000)
        self.assertEqual(len(run.diagnostics["compute"]), 4)

    def test_selective_routes(self):
        library = self.source + (polynomial((1, 2)),)
        for name, fn in [("replay", lambda x: x*x+4), ("template", lambda x: x*x+7),
                         ("composition", lambda x: (2*x+1)**2+7), ("basis", abs)]:
            points = tuple(Sample(i/5, fn(i/5)) for i in range(-6, 6))
            task = DevelopmentTask("same-id", points[:9], points[9:])
            run = search(task, templates=self.templates, replay=library, compose_memory=True,
                         selective=True, budget=Budget(1))
            route = run.diagnostics["routing"]
            self.assertEqual(route["selected"], name)
            self.assertEqual(run.trials[0]["kind"], name)
            self.assertEqual(route["predictions"], 8*len(route["probes"]))
            self.assertLessEqual(route["elapsed_ms"], run.diagnostics["elapsed_ms"])

    def test_false_probe_match_costs_one_proposal(self):
        train = tuple(Sample(i, i*i+1) for i in range(8)) + (Sample(8, 0),)
        task = DevelopmentTask("misleading", train, (Sample(9, 0),))
        run = search(task, replay=self.source, selective=True, budget=Budget(2))
        self.assertEqual([t["kind"] for t in run.trials], ["replay", "basis"])
        self.assertFalse(run.search.passed_gate)

    def test_stream(self):
        report = experiment(range(42, 43))
        self.assertEqual(len(report["runs"]), 25)
        for row in report["runs"]:
            self.assertLessEqual(len(row["trials"]), 20)
            if row["family"] == "outside":
                self.assertFalse(row["solved"])
            if row["family"] == "composition" and row["arm"] in "DE":
                self.assertTrue(row["solved"])
                self.assertEqual(row["trials"][-1]["kind"], "composition")

    def test_cli_fits_registry_sources(self):
        from contextlib import redirect_stdout
        import io
        import json
        from pathlib import Path
        import tempfile
        from logos.cli import main
        from logos.contracts import QualityGate
        from logos.registry import SkillRegistry
        from logos.search import discover

        with tempfile.TemporaryDirectory() as directory, redirect_stdout(io.StringIO()):
            root = Path(directory)
            registry = SkillRegistry(root)
            args = ["--store", directory, "discover", "--max-evaluations", "1"]
            for c in (1, 4):
                samples = tuple(Sample(x, x*x+c) for x in range(6))
                task = DevelopmentTask(str(c), samples[:4], samples[4:])
                key = registry.promote(str(c), discover(task), QualityGate())
                args.extend(["--template-source", key])
            train, dev, report = root/"train.csv", root/"dev.csv", root/"fit.json"
            train.write_text("x,y\n0,7\n1,8\n2,11\n")
            dev.write_text("x,y\n3,16\n")
            self.assertEqual(main(args+["--data", str(train), str(dev), "--report", str(report)]), 0)
            row = json.loads(report.read_text())["results"][0]
            self.assertEqual(row["trials"][0]["kind"], "template")
            self.assertAlmostEqual(registry.load(row["skill_id"]).evaluate(4), 23)
            self.assertEqual(len(row["diagnostics"]["compute"]), 1)
