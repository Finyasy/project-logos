import importlib.util
import unittest

HAS_RESEARCH = all(importlib.util.find_spec(p) for p in ("numpy", "scipy"))
if HAS_RESEARCH:
    from experiments.audit_original_routes import assess, force_fit
    from logos.skills import skill_templates
    from logos.search import polynomial


@unittest.skipUnless(HAS_RESEARCH, "requires the research extra")
class OriginalRouteAuditTests(unittest.TestCase):
    def test_assessment_is_skipped_after_development_failure(self):
        row = dict(status="development_gate_failed", gate=1e-8)
        self.assertIs(assess(row, {}), row)
        self.assertNotIn("interpolation_rmse", row)

    def test_each_held_out_gate_is_scored(self):
        row = dict(status="assessment_pending", gate=0.1, candidate={"const": 1})
        assess(row, {"interpolation": [[0, 1]], "extrapolation": [[2, 2]]})
        self.assertTrue(row["interpolation_pass"])
        self.assertFalse(row["extrapolation_pass"])
        self.assertEqual(row["status"], "assessment_gate_failed")

    def test_forced_fit_uses_saved_noise_scale_and_existing_gate(self):
        template, = skill_templates((polynomial((1, 0, 1)), polynomial((4, 0, 1))))
        train = [[x, x*x+3] for x in range(-4, 5)]
        result = force_fit(dict(train=train, dev=[[6, 39]], max_rmse=1e-8),
                           template, None, dict(noise_estimate=0.06))
        self.assertEqual(result["fit_scale"], 0.12)
        self.assertEqual(result["status"], "assessment_pending")
        self.assertGreater(result["compute"]["robust_calls"], 0)
        assess(result, {"interpolation": [[0.1, 3.01]], "extrapolation": [[7, 52]]})
        self.assertEqual(result["status"], "passed")
