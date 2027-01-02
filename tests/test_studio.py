"""Optional integration smoke test against the saved public pilot."""

import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(all(importlib.util.find_spec(p) for p in ("streamlit", "plotly"))
                     and (ROOT/"artifacts/transfer_e/trace.json").exists(),
                     "requires studio extra and local five-arm run")
class StudioTests(unittest.TestCase):
    @unittest.skipUnless((ROOT/"artifacts/adaptive_product_brackets/trace.json").exists(),
                         "requires the saved Decision 026 comparison")
    def test_adaptive_bracket_view(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(ROOT/"studio/app.py"), default_timeout=20).run()
        app.selectbox[0].select("Adaptive product brackets · Decision 026").run()
        app.selectbox[1].select("Noisy").run()
        self.assertFalse(app.exception)
        self.assertEqual(list(app.dataframe[0].value["Tasks"]), [40]*6)
        self.assertIn("Development tuning", [tab.label for tab in app.tabs])
        self.assertEqual(sum(app.dataframe[-1].value["Selected"]), 2)

    @unittest.skipUnless((ROOT/"artifacts/product_bracket_ablation/trace.json").exists(),
                         "requires the saved Decision 025 comparison")
    def test_product_bracket_ablation_view(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(ROOT/"studio/app.py"), default_timeout=20).run()
        app.selectbox[0].select("Top-two product brackets · Decision 025").run()
        app.selectbox[1].select("Noisy").run()
        self.assertFalse(app.exception)
        self.assertEqual(list(app.dataframe[0].value["Tasks"]), [40]*4)
        self.assertEqual(len(app.metric), 2)

    @unittest.skipUnless((ROOT/"artifacts/shared_product_pysr/trace.json").exists(),
                         "requires the saved Decision 024 comparison")
    def test_shared_product_pysr_view(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(ROOT/"studio/app.py"), default_timeout=20).run()
        app.selectbox[0].select("Shared product skeleton · Decision 024").run()
        app.selectbox[1].select("Noisy").run()
        self.assertFalse(app.exception)
        self.assertTrue(all(s.endswith("/40") for s in app.dataframe[0].value["Locked solves"]))
        self.assertTrue(any("same product skeleton" in el.value for el in app.caption))

    @unittest.skipUnless((ROOT/"artifacts/offgrid_pysr/trace.json").exists(),
                         "requires the saved Decision 023 comparison")
    def test_offgrid_pysr_view(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(ROOT/"studio/app.py"), default_timeout=20).run()
        app.selectbox[0].select("Off-grid product vs PySR · Decision 023").run()
        self.assertFalse(app.exception)
        app.selectbox[1].select("Noisy").run()
        self.assertFalse(app.exception)
        self.assertTrue(all(s.endswith("/40") for s in app.dataframe[0].value["Locked solves"]))

    @unittest.skipUnless((ROOT/"artifacts/replay_footprint/trace.json").exists(),
                         "requires the saved replay footprint audit")
    def test_replay_footprint_view(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(ROOT/"studio/app.py"), default_timeout=20).run()
        app.selectbox[0].select("Replay footprint · Decision 022").run()
        self.assertFalse(app.exception)
        self.assertEqual([tab.label for tab in app.tabs], ["Deployment size", "Replay verification"])
        table = app.dataframe[0].value.set_index("Replay path")
        label = "Staged bytes (median)"
        self.assertLess(table.loc["Adaptive E · slim", label], table.loc["Adaptive E · original", label])
        self.assertIn("PyTorch MLP", table.index)

    @unittest.skipUnless((ROOT/"artifacts/external_baselines/trace.json").exists(),
                         "requires the saved external-baseline comparison")
    def test_external_baseline_view(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(ROOT/"studio/app.py"), default_timeout=20).run()
        app.selectbox[0].select("External baselines · Locked OOD and size").run()
        self.assertFalse(app.exception)
        self.assertEqual([t.label for t in app.tabs],
                         ["Locked quality", "Deployment size", "CPU calibration"])
        app.selectbox[1].select("Noisy").run()
        self.assertFalse(app.exception)
        self.assertTrue(all(s.endswith("/9") for s in app.dataframe[0].value["Locked solves"]))

    def test_filters_and_accounting(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(ROOT/"studio/app.py"), default_timeout=20).run()
        self.assertFalse(app.exception)
        app.selectbox[0].select("A–E · Selective retrieval").run()
        app.selectbox[1].select("periodic")
        app.radio[0].set_value("Time").run()
        self.assertFalse(app.exception)
        self.assertFalse(app.toggle[0].disabled)
        app.toggle[0].set_value(True).run()
        self.assertFalse(app.exception)
        self.assertTrue(any("E selected basis" in el.value for el in app.markdown))


    @unittest.skipUnless((ROOT/"artifacts/locked_transfer/trace.json").exists(),
                         "requires a saved locked benchmark")
    def test_locked_condition_filter(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(ROOT/"studio/app.py"), default_timeout=20).run()
        self.assertFalse(app.exception)
        app.selectbox[0].select("A–E · Locked noise benchmark").run()
        app.radio[0].set_value("noisy").run()
        self.assertFalse(app.exception)
        self.assertTrue(any("240 searches" in el.value for el in app.caption))
        app.selectbox[1].select("scaling").run()
        self.assertFalse(app.exception)
        self.assertTrue(any("60 searches" in el.value for el in app.caption))


    @unittest.skipUnless((ROOT/"artifacts/noise_aware_transfer/trace.json").exists(),
                         "requires a saved noise-aware benchmark")
    def test_noise_aware_comparison(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(ROOT/"studio/app.py"), default_timeout=20).run()
        self.assertFalse(app.exception)
        app.selectbox[0].select("A–E and original E · Noise-aware benchmark").run()
        app.radio[0].set_value("noisy").run()
        self.assertFalse(app.exception)
        self.assertTrue(any("384 searches" in el.value for el in app.caption))
        self.assertIn("Original E", app.selectbox[2].options)

    @unittest.skipUnless((ROOT/"artifacts/noise_sweep/trace.json").exists(),
                         "requires a saved frozen noise sweep")
    def test_frozen_noise_sweep_filters(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(ROOT/"studio/app.py"), default_timeout=20).run()
        app.selectbox[0].select("Frozen policies · Noise sweep").run()
        self.assertFalse(app.exception)
        self.assertTrue(any("1800 searches" in el.value for el in app.caption))
        app.radio[0].set_value("0.24").run()
        app.selectbox[1].select("phase_shift").run()
        self.assertFalse(app.exception)
        self.assertTrue(any("72 searches" in el.value for el in app.caption))

    @unittest.skipUnless((ROOT/"artifacts/estimated_noise_transfer/trace.json").exists(),
                         "requires a saved estimated-noise comparison")
    def test_estimated_noise_comparison(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(ROOT/"studio/app.py"), default_timeout=20).run()
        app.selectbox[0].select("Estimated-noise E · Locked comparison").run()
        self.assertFalse(app.exception)
        self.assertTrue(any("1200 searches" in el.value for el in app.caption))
        self.assertIn("Frozen E", app.selectbox[2].options)
        self.assertTrue(any("Estimated σ" in el.value for el in app.caption))

    @unittest.skipUnless((ROOT/"artifacts/noise_stress/trace.json").exists(),
                         "requires a saved stress comparison")
    def test_noise_stress_filter(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(ROOT/"studio/app.py"), default_timeout=20).run()
        app.selectbox[0].select("Frozen policies · Noise stress test").run()
        self.assertFalse(app.exception)
        self.assertTrue(any("1680 searches" in item.value for item in app.caption))
        app.radio[0].set_value("heavy_tails_0.24").run()
        app.radio[1].set_value("Dev accepted").run()
        self.assertFalse(app.exception)
        self.assertTrue(any("240 searches" in item.value for item in app.caption))

    @unittest.skipUnless((ROOT/"artifacts/robust_stress/trace.json").exists(),
                         "requires a saved robust fitting comparison")
    def test_robust_stress_view(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(ROOT/"studio/app.py"), default_timeout=20).run()
        app.selectbox[0].select("Robust fitting · Locked stress comparison").run()
        self.assertFalse(app.exception)
        self.assertTrue(any("1680 searches" in item.value for item in app.caption))
        self.assertIn("Current E", app.selectbox[2].options)
        app.radio[0].set_value("outliers_0.24").run()
        self.assertFalse(app.exception)
        self.assertTrue(any("Soft L1 scale" in item.value for item in app.caption))

    @unittest.skipUnless((ROOT/"artifacts/template_stress/trace.json").exists(),
                         "requires a saved template-only comparison")
    def test_template_robust_view(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(ROOT/"studio/app.py"), default_timeout=20).run()
        app.selectbox[0].select("Template-only robustness · Locked comparison").run()
        self.assertFalse(app.exception)
        self.assertTrue(any("2240 searches" in item.value for item in app.caption))
        self.assertIn("All-fit robust E", app.selectbox[2].options)
        app.radio[0].set_value("outliers_0.24").run()
        self.assertFalse(app.exception)
        self.assertTrue(any("templates only" in item.value for item in app.caption))

    @unittest.skipUnless((ROOT/"artifacts/ranked_stress/trace.json").exists(),
                         "requires a saved ranked-memory comparison")
    def test_ranked_stress_view(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(ROOT/"studio/app.py"), default_timeout=20).run()
        app.selectbox[0].select("Ranked memory · Locked comparison").run()
        self.assertFalse(app.exception)
        self.assertTrue(any("1680 searches" in item.value for item in app.caption))
        self.assertIn("E · Ranked memory E", app.selectbox[2].options)
        self.assertTrue(any("Selected memory proposal cap" in item.value for item in app.markdown))
        self.assertTrue(any("queued" in item.value for item in app.caption))

    @unittest.skipUnless((ROOT/"artifacts/ambiguous_stress/trace.json").exists(),
                         "requires a saved ambiguous-memory comparison")
    def test_ambiguous_stress_view(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(ROOT/"studio/app.py"), default_timeout=20).run()
        app.selectbox[0].select("Ambiguous memory · Locked stress test").run()
        self.assertFalse(app.exception)
        self.assertTrue(any("1680 searches" in item.value for item in app.caption))
        app.selectbox[1].select("composition").run()
        self.assertFalse(app.exception)
        self.assertTrue(any("336 searches" in item.value for item in app.caption))
        self.assertTrue(any("Nearby affine skills" in item.value for item in app.markdown))

    @unittest.skipUnless((ROOT/"artifacts/adaptive_stress/trace.json").exists(),
                         "requires a saved adaptive-cap comparison")
    def test_adaptive_cap_view(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(ROOT/"studio/app.py"), default_timeout=20).run()
        app.selectbox[0].select("Adaptive memory cap · Locked comparison").run()
        self.assertFalse(app.exception)
        self.assertTrue(any("2240 searches" in item.value for item in app.caption))
        self.assertIn("Fixed cap-two E", app.selectbox[2].options)
        self.assertTrue(any("Selected adaptive gap ratio" in item.value for item in app.markdown))
        self.assertTrue(any("allowed score gap" in item.value for item in app.caption))

    @unittest.skipUnless((ROOT/"artifacts/curriculum/trace.json").exists(),
                         "requires a saved online-memory pilot")
    def test_curriculum_view(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(ROOT/"studio/app.py"), default_timeout=20).run()
        app.selectbox[0].select("Online memory · Paired curriculum").run()
        self.assertFalse(app.exception)
        self.assertTrue(any("3 streams" in item.value for item in app.caption))
        self.assertTrue(any(t.label == "Cumulative results" for t in app.tabs))
        app.selectbox[1].select("2").run()
        self.assertFalse(app.exception)
        self.assertTrue(any("1 stream ·" in item.value for item in app.caption))

    @unittest.skipUnless((ROOT/"artifacts/soft_screen_stress/trace.json").exists(),
                         "requires a saved Soft L1 screen comparison")
    def test_soft_screen_view(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(ROOT/"studio/app.py"), default_timeout=20).run()
        app.selectbox[0].select("Soft L1 screen · Locked comparison").run()
        self.assertFalse(app.exception)
        self.assertTrue(any("1120 searches" in item.value for item in app.caption))
        self.assertIn("Current RMSE screen", app.selectbox[2].options)
        self.assertTrue(any("Development-only forced-route control" in item.value for item in app.caption))

    @unittest.skipUnless((ROOT/"artifacts/original_route_audit/trace.json").exists(),
                         "requires the saved original forced-route audit")
    def test_original_route_audit_view(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(ROOT/"studio/app.py"), default_timeout=20).run()
        app.selectbox[0].select("Original routes · Forced-fit audit").run()
        self.assertFalse(app.exception)
        metrics = {item.label: item.value for item in app.metric}
        self.assertEqual(metrics["Routes forced"], "10")
        self.assertEqual(metrics["Passed both held-out splits"], "10")
        self.assertTrue(any("Soft L1 scale" in item.value for item in app.caption))

    @unittest.skipUnless((ROOT/"artifacts/product_structure/trace.json").exists(),
                         "requires the saved product comparison")
    def test_product_structure_view(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(ROOT/"studio/app.py"), default_timeout=20).run()
        app.selectbox[0].select("Product structure · Locked comparison").run()
        self.assertFalse(app.exception)
        self.assertTrue(any("216 searches" in item.value for item in app.caption))
        app.selectbox[1].select("Noisy").run()
        self.assertFalse(app.exception)
        self.assertTrue(any("108 searches" in item.value for item in app.caption))
        self.assertTrue(any("selected the true frequency" in item.value for item in app.caption))

    @unittest.skipUnless((ROOT/"artifacts/offgrid_product/trace.json").exists(),
                         "requires the saved off-grid comparison")
    def test_offgrid_product_view(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(ROOT/"studio/app.py"), default_timeout=20).run()
        app.selectbox[0].select("Off-grid product · Locked comparison").run()
        self.assertFalse(app.exception)
        self.assertTrue(any("320 searches" in item.value for item in app.caption))
        self.assertTrue(any("selected brackets" in item.value for item in app.caption))
