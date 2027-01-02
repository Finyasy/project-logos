import importlib.util
import unittest

HAS_RESEARCH = all(importlib.util.find_spec(p) for p in ("numpy", "scipy"))
if HAS_RESEARCH:
    from experiments.run_offgrid_product import assess, generate, product_search, worker
    from logos.contracts import Budget, DevelopmentTask, QualityGate, Sample
    import math


@unittest.skipUnless(HAS_RESEARCH, "requires the research extra")
class OffgridProductTests(unittest.TestCase):
    def test_adaptive_expansion_triggers_only_from_available_evidence(self):
        xs = [i/16 for i in range(-32, 33, 2)]
        data = tuple(Sample(x, math.sin(3.24*x)*x*x) for x in xs)
        task = DevelopmentTask("adaptive-bracket", data[::2], data[1::2])
        options = dict(refine=True, bracket_limit=2, adaptive_gap=0.0)
        single = product_search(task, QualityGate(), (1, 2, 3, 4, 5), **options)
        self.assertEqual(single["expansion_reason"], "not_triggered")
        self.assertEqual(len(single["trials"]), 6)
        close = product_search(task, QualityGate(), (1, 2, 3, 4, 5),
                               **dict(options, adaptive_gap=single["normalized_grid_gap"]))
        self.assertEqual(close["expansion_reason"], "gap")
        self.assertEqual(len(close["trials"]), 7)
        rejected = product_search(task, QualityGate(), (1, 2, 3, 4, 5),
                                  refiner=lambda x, y, center, amplitude, trial: (0.0, center),
                                  expand_on_rejection=True, **options)
        self.assertEqual(rejected["expansion_reason"], "first_rejected")
        self.assertTrue(rejected["expansion_requested"])
        self.assertEqual(len(rejected["trials"]), 7)

    def test_top_two_tries_second_even_after_first_passes(self):
        xs = [i/16 for i in range(-32, 33, 2)]
        data = tuple(Sample(x, math.sin(3.24*x)*x*x) for x in xs)
        task = DevelopmentTask("two-bracket", data[::2], data[1::2])

        def refine(xs, ys, center, amplitude, trial):
            return (16.0 if trial["bracket_rank"] == 1 else 1.0), center

        single = product_search(task, QualityGate(100), (1, 2, 3, 4, 5), refine=True, refiner=refine)
        double = product_search(task, QualityGate(100), (1, 2, 3, 4, 5), refine=True,
                                refiner=refine, bracket_limit=2)
        self.assertTrue(single["accepted"])
        self.assertEqual(single["selected_bracket_rank"], 1)
        self.assertEqual(double["trials"][:6], single["trials"])
        self.assertEqual(double["selected_bracket_rank"], 2)
        self.assertNotEqual(double["trials"][-1]["center"], double["trials"][-2]["center"])

    def test_fixed_refiner_receives_shared_grid_start_and_uses_its_amplitude(self):
        def samples(xs):
            return tuple(Sample(x, 1.2*x*x*math.sin(3.24*x)) for x in xs)

        task = DevelopmentTask("fixed", samples([i/16 for i in range(-32, 33, 2)]),
                               samples([i/16 for i in range(-31, 32, 2)]))
        starts = []

        def refiner(xs, ys, center, amplitude, trial):
            starts.append((center, amplitude, len(xs), len(ys)))
            return 1.20001, 3.24

        result = product_search(task, QualityGate(1e-3), (1, 2, 3, 4, 5), refine=True, refiner=refiner)
        self.assertEqual(starts, [(3, result["trials"][2]["amplitude"], 33, 33)])
        self.assertTrue(result["accepted"])
        self.assertEqual(result["trials"][-1]["amplitude"], 1.20001)
        self.assertEqual(result["diagnostics"]["linear_solves"], 5)

    def test_grid_refinement_can_recover_offgrid_target(self):
        def samples(xs):
            return tuple(Sample(x, 1.2*x*x*math.sin(3.24*x)) for x in xs)

        task = DevelopmentTask("offgrid", samples([i/16 for i in range(-32, 33, 2)]),
                               samples([i/16 for i in range(-31, 32, 2)]))
        gate = QualityGate()
        grid = product_search(task, gate, (1, 2, 3, 4, 5))
        refined = product_search(task, gate, (1, 2, 3, 4, 5), refine=True)
        self.assertFalse(grid["accepted"])
        self.assertTrue(refined["accepted"])
        self.assertEqual(refined["bracket"], (2.5, 3.5))
        self.assertAlmostEqual(refined["selected_frequency"], 3.24, places=7)
        self.assertEqual(len(refined["trials"]), 6)
        self.assertGreater(refined["diagnostics"]["nonlinear_calls"], 0)
        capped = product_search(task, gate, (1, 2, 3, 4, 5), refine=True, budget=Budget(5))
        self.assertEqual(len(capped["trials"]), 5)
        self.assertEqual(capped["diagnostics"]["nonlinear_calls"], 0)

    def test_supplied_frequency_is_removed_from_public_results(self):
        records, held = generate(19, draws_per_bin=1)
        pair = records[:2]
        output = worker(pair)
        assess(output, {record["task_id"]: held[record["task_id"]] for record in pair})
        supplied = [row for row in output["runs"] if row["arm"] == "O"]
        self.assertTrue(all("selected_frequency" not in row and "candidate" not in row for row in supplied))
        self.assertTrue(all("frequency" not in row["trials"][0] for row in supplied))
        self.assertTrue(all(row["diagnostics"]["nonlinear_calls"] == 0 for row in supplied))
