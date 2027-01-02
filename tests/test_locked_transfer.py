import importlib.util
from pathlib import Path
import tempfile
import unittest

HAS_RESEARCH = all(importlib.util.find_spec(p) for p in ("numpy", "scipy"))
if HAS_RESEARCH:
    from experiments.run_locked_transfer import (
        FROZEN_THRESHOLD, STRESS_GATES, STRESS_MULTIPLIER, SWEEP_GATES,
        digest, generate, generate_sweep, grade, observation_error, verify,
    )
    from logos.transfer import ARMS


@unittest.skipUnless(HAS_RESEARCH, "requires research extra")
class LockedTransferTests(unittest.TestCase):
    def test_generator_separates_labels_and_pairs_conditions(self):
        dev, assessment = generate(1)
        self.assertEqual(len(dev), 96)
        self.assertEqual(dev[0].keys(), {"task_id", "train", "dev", "max_rmse"})
        clean, noisy = dev[:2]
        self.assertEqual([x for x, _ in clean["train"]], [x for x, _ in noisy["train"]])
        self.assertNotEqual(clean["train"], noisy["train"])
        for task in dev:
            hidden = assessment[task["task_id"]]
            xs = [x for key in ("train", "dev") for x, _ in task[key]]
            xs += [x for key in ("interpolation", "extrapolation") for x, _ in hidden[key]]
            self.assertEqual(len(set(xs)), 160)

    def test_tampering_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"frozen.json"
            path.write_text("{}")
            checksums = {str(path): digest(path)}
            verify([path], checksums)
            path.write_text("[]")
            with self.assertRaisesRegex(ValueError, "locked file changed"):
                verify([path], checksums)

    def test_grading_can_reject_dev_acceptance(self):
        output = {"runs": [dict(task_id="t", arm=a, accepted=True, candidate={"const": 0})
                           for a in ARMS]}
        grade(output, {"t": dict(seed=0, family="offset", condition="noisy",
                                 interpolation=[[0, 0]], extrapolation=[[3, 1]])})
        self.assertTrue(all(r["accepted"] and not r["solved"] for r in output["runs"]))
        self.assertTrue(all(r["extrapolation"] == 1 for r in output["runs"]))

    def test_sweep_pairs_holdouts_and_uses_fixed_gates(self):
        records, held = generate_sweep(17, draws=1)
        self.assertEqual(len(records), 25)
        self.assertEqual(FROZEN_THRESHOLD, 0.070)
        for start in range(0, len(records), 5):
            pairs = [held[r["task_id"]] for r in records[start:start+5]]
            base = pairs[0]
            for task, scored in zip(records[start:start+5], pairs):
                self.assertEqual(task["max_rmse"], SWEEP_GATES[scored["condition"]])
                self.assertEqual(scored["interpolation"], base["interpolation"])
                self.assertEqual(scored["extrapolation"], base["extrapolation"])
                self.assertEqual([x for x, y in task["train"]],
                                 [x for x, y in records[start]["train"]])

    def test_stress_pairs_reference_labels_and_preserves_settings(self):
        records, held = generate_sweep(17, draws=1, stress=True)
        self.assertEqual(len(records), 35)
        self.assertEqual(STRESS_MULTIPLIER, 2.0)
        for start in range(0, len(records), 7):
            clean = records[start]
            target = held[clean["task_id"]]
            for task in records[start:start+7]:
                scored = held[task["task_id"]]
                self.assertEqual(task["max_rmse"], STRESS_GATES[scored["condition"]])
                self.assertEqual(scored["extrapolation"], target["extrapolation"])
                self.assertEqual([x for x, _ in task["train"]], [x for x, _ in clean["train"]])
                if task is not clean:
                    self.assertNotEqual(task["train"], clean["train"])

    def test_x_dependent_error_scales_at_the_edges(self):
        import random
        center = observation_error(random.Random(8), "x_dependent_0.24", 0.24, 0.0)
        edge = observation_error(random.Random(8), "x_dependent_0.24", 0.24, -2.0)
        self.assertAlmostEqual(edge, 4*center)

    def test_ambiguous_probes_are_narrow_and_disjoint(self):
        records, held = generate_sweep(17, draws=1, stress=True, ambiguous=True)
        for record in records:
            task = held[record["task_id"]]
            if task["family"] == "composition":
                xs = [x for x, _ in record["train"]]
                self.assertTrue(all(abs(x) <= 0.125 for x in xs[:8]))
                self.assertGreater(max(map(abs, xs[8:])), 1)
                xs += [x for x, _ in record["dev"] + task["interpolation"] + task["extrapolation"]]
                self.assertEqual(len(set(xs)), 160)

    def test_verified_affine_neighbors_create_screen_ambiguity(self):
        from experiments.run_locked_transfer import acquire_affine_neighbors, samples
        from logos.routing import select
        from logos.search import polynomial
        from logos.skills import skill_templates

        neighbors, logs = acquire_affine_neighbors()
        self.assertEqual(len(neighbors), 4)
        self.assertTrue(all(row["accepted"] for row in logs))
        template, = skill_templates((polynomial((1, 0, 1)), polynomial((4, 0, 1))))
        queue = [("composition", template, skill) for skill in neighbors]
        records, labels = generate_sweep(17, draws=1, stress=True, ambiguous=True)
        item = next(r for r in records if labels[r["task_id"]]["family"] == "composition"
                    and labels[r["task_id"]]["condition"] == "clean")
        selected, routing = select(samples(item["train"]), queue, noise_multiplier=2,
                                   memory_attempts=4)
        self.assertGreater(len(selected), 1)
        self.assertEqual(routing["queue"][0]["match"], "strict")

    def test_forced_route_runs_the_fitter_after_screen_rejection(self):
        from experiments.run_locked_transfer import force_rejected_routes
        from logos.contracts import DevelopmentTask, QualityGate, Sample
        from logos.routing import select
        from logos.search import polynomial
        from logos.skills import skill_templates

        library = (polynomial((1, 0, 1)), polynomial((4, 0, 1)))
        template, = skill_templates(library)
        train = tuple(Sample(i/32, (i/32)**2+3+(1 if i == 0 else 0)) for i in range(64))
        task = DevelopmentTask("control", train, (Sample(3, 12),))
        proposals = [("replay", None, expr) for expr in library] + [("template", template, None)]
        selected, route = select(train, proposals, noise_multiplier=2, memory_attempts=4)
        self.assertFalse(selected)
        forced, = force_rejected_routes(task, QualityGate(0.2), route, library, (template,))
        self.assertTrue(forced["accepted"])
        self.assertEqual(forced["probe_index"], len(library))
        self.assertIn("candidate", forced)
