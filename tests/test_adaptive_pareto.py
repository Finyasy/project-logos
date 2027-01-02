import importlib.util
import unittest

HAS_PLOTLY = importlib.util.find_spec("plotly") is not None
if HAS_PLOTLY:
    from experiments.plot_adaptive_pareto import build_figure


@unittest.skipUnless(HAS_PLOTLY, "requires the plots extra")
class AdaptiveParetoTests(unittest.TestCase):
    def test_time_modes_preserve_exact_counts_and_add_shared_setup(self):
        report = dict(adaptive_stress=True, arms="DR", acquisition_ms=5500, mining_ms=250,
                      runs=[dict(arm="D", elapsed_ms=1000, solved=True,
                                 diagnostics={"nonlinear_calls": 3},
                                 trials=[{"kind": "template"}, {"kind": "basis"}]),
                            dict(arm="R", elapsed_ms=100, solved=False,
                                 diagnostics={"nonlinear_calls": 1}, trials=[{"kind": "basis"}])])
        fig = build_figure(report)
        self.assertEqual(list(fig.data[0].x), [0.1, 1.0])
        self.assertEqual(list(fig.data[1].x), [5.85, 6.75])
        self.assertEqual(list(fig.data[0].y), [0, 1])
        self.assertEqual(list(fig.data[0].customdata[1][:3]), [2, 1, 3])
        self.assertTrue(fig.data[0].visible)
        self.assertFalse(fig.data[1].visible)
