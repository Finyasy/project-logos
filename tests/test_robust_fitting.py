import importlib.util
import unittest

from logos.contracts import Budget, DevelopmentTask, Sample
from logos.search import polynomial
from logos.skills import skill_templates

HAS_RESEARCH = all(importlib.util.find_spec(p) for p in ("numpy", "scipy"))
if HAS_RESEARCH:
    import numpy as np
    from logos.fitting import FitStats, fit, fit_template
    from logos.symbolic import search


@unittest.skipUnless(HAS_RESEARCH, "requires research extra")
class RobustFittingTests(unittest.TestCase):
    def test_outlier_in_template_has_less_influence(self):
        template, = skill_templates((polynomial((1, 0, 1)), polynomial((4, 0, 1))))
        train = tuple(Sample(x, x*x+3+(8 if x == 5 else 0)) for x in range(-5, 6))
        stats = FitStats()
        ordinary = fit_template(template, None, train, FitStats())
        robust = fit_template(template, None, train, stats, scale=0.1)
        self.assertLess(abs(robust.evaluate(0)-3), abs(ordinary.evaluate(0)-3))
        self.assertLess(abs(robust.evaluate(0)-3), 0.02)
        self.assertGreater(stats.robust_calls, 0)

    def test_outlier_in_basis_has_less_influence(self):
        xs = np.arange(-5., 6.)
        matrix = np.column_stack((np.ones(len(xs)), xs))
        targets = 2*xs+3
        targets[-1] += 8
        terms = (polynomial((1,)), polynomial((0, 1)))
        stats = FitStats()
        ordinary = fit(terms, matrix, xs, targets, FitStats(), False)
        robust = fit(terms, matrix, xs, targets, stats, False, scale=0.1)
        self.assertLess(abs(robust.evaluate(3)-9), abs(ordinary.evaluate(3)-9))
        self.assertGreater(stats.robust_calls, 0)

    def test_search_uses_unchanged_gate_and_records_scale(self):
        library = (polynomial((1, 0, 1)), polynomial((4, 0, 1)))
        train = tuple(Sample(i/16, (i/16)**2+3+(-1)**i*0.1) for i in range(-32, 32))
        task = DevelopmentTask("noisy", train, (Sample(3, 12),))
        run = search(task, replay=library, templates=tuple(skill_templates(library)),
                     noise_multiplier=2, robust_factor=1, budget=Budget(1))
        self.assertEqual(run.trials[0]["kind"], "template")
        self.assertFalse(run.search.passed_gate)
        self.assertGreater(run.diagnostics["robust_fitting"]["scale"], 0)
        self.assertGreater(run.diagnostics["robust_calls"], 0)


    def test_template_only_fallback_matches_least_squares_basis(self):
        library = (polynomial((1, 0, 1)), polynomial((4, 0, 1)))
        train = tuple(Sample(i/16, (i/16)**2+3+(-1)**i*0.1) for i in range(-32, 32))
        task = DevelopmentTask("noisy", train, (Sample(3, 12),))
        options = dict(replay=library, templates=tuple(skill_templates(library)),
                       noise_multiplier=2, budget=Budget(4))
        current = search(task, **options)
        robust = search(task, robust_factor=1, robust_templates_only=True, **options)
        self.assertEqual(robust.trials[0]["kind"], "template")
        self.assertEqual(robust.trials[1:], current.trials[1:])
        self.assertTrue(all(trial["kind"] == "basis" for trial in robust.trials[1:]))
        calls = [row["robust_calls"] for row in robust.diagnostics["compute"]]
        self.assertGreater(calls[0], 0)
        self.assertEqual(calls, [calls[0]] * len(calls))

    def test_two_memory_failures_leave_one_basis_attempt(self):
        library = (polynomial((1, 0, 1)), polynomial((4, 0, 1)))
        template, = skill_templates(library)
        train = tuple(Sample(i/8, (i/8)**2+1) for i in range(-16, 16))
        task = DevelopmentTask("gate-failure", train, (Sample(3, 0),))
        run = search(task, replay=library, templates=(template,), noise_multiplier=2,
                     memory_attempts=2, robust_factor=2, robust_templates_only=True,
                     budget=Budget(3))
        self.assertEqual([row["kind"] for row in run.trials], ["replay", "template", "basis"])
        self.assertEqual(run.search.stop_reason, "evaluation_budget")
