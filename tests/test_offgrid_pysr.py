import importlib.util
import unittest

HAS_RESEARCH = all(importlib.util.find_spec(name) for name in ("numpy", "scipy"))
if HAS_RESEARCH:
    from experiments.run_offgrid_pysr import ARMS, solve_difference, suite


@unittest.skipUnless(HAS_RESEARCH, "requires the research extra")
class OffgridPySRTests(unittest.TestCase):
    def test_fit_requests_hide_frequency_and_keep_paired_partitions(self):
        tasks, held = suite(26203, draws=2)
        self.assertEqual(len(tasks), 20)
        pairs = {}
        for task in tasks:
            self.assertEqual(set(task), {"id", "train", "dev", "gate", "seed"})
            metadata = held[task["id"]]
            frequency = metadata["frequency"]
            self.assertGreaterEqual(abs(frequency-round(frequency)), 0.05)
            pairs.setdefault(metadata["seed"], []).append(metadata)
        self.assertEqual(len(pairs), 10)
        for first, second in pairs.values():
            self.assertEqual(first["bin"], second["bin"])
            self.assertNotEqual(first["condition"], second["condition"])
            self.assertEqual(first["extrapolation"], second["extrapolation"])

    def test_bootstrap_resamples_the_two_conditions_together(self):
        rows = []
        for condition in ("clean", "noisy"):
            for draw in (1, 2):
                for arm in ARMS:
                    rows.append(dict(frequency_bin=0, draw=draw, condition=condition, arm=arm,
                                     solved=arm == ARMS[0 if condition == "clean" else 1]))
        result = solve_difference(rows, "all", resamples=100)
        self.assertEqual((result["logos_only"], result["pysr_only"], result["ties"]), (2, 2, 0))
        self.assertEqual(result["interval_pp"], [0, 0])
        self.assertEqual(solve_difference(rows, "noisy", resamples=100)["difference_pp"], -100)
