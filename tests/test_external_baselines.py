import base64
import importlib.util
from pathlib import Path
import struct
import tempfile
import unittest

from experiments.external_replay_bundle import invoke, prepare
from experiments.replay_external_model import replay
from experiments.run_replay_footprint import verify_case

HAS_RESEARCH = all(importlib.util.find_spec(name) for name in ("numpy", "scipy"))
if HAS_RESEARCH:
    from experiments.run_external_baselines import assess, suite


class ExternalBaselineTests(unittest.TestCase):
    def test_replay_audit_checks_both_prediction_and_gate(self):
        row = dict(task="a", arm="adaptive", probe_y=[1.0], accepted=True)
        recorded = dict(interpolation_rmse=0, extrapolation_rmse=0, solved=True)
        held = dict(interpolation=[(2, 2)], extrapolation=[(3, 3)],
                    family="affine", condition="clean", gate=1e-8)
        result = verify_case(row, recorded, held, [[1], [2], [3]])
        self.assertEqual(result["verified_points"], 3)
        with self.assertRaisesRegex(ValueError, "native probe"):
            verify_case(row, recorded, held, [[1.1], [2], [3]])
        with self.assertRaisesRegex(ValueError, "extrapolation error"):
            verify_case(row, recorded, held, [[1], [2], [3.1]])
        with self.assertRaisesRegex(ValueError, "locked outcome"):
            verify_case(dict(row, accepted=False), recorded, held, [[1], [2], [3]])

    @unittest.skipUnless(HAS_RESEARCH, "requires the research extra")
    def test_suite_pairs_and_hides_assessment(self):
        visible, hidden = suite(26201, 1)
        self.assertEqual(len(visible), 6)
        for task in visible:
            self.assertEqual(set(task), {"id", "train", "dev", "gate", "seed"})
            test = hidden[task["id"]]
            self.assertEqual([len(task["train"]), len(task["dev"]),
                              len(test["interpolation"]), len(test["extrapolation"])],
                             [64, 32, 32, 32])
            xs = [x for split in (task["train"], task["dev"], test["interpolation"],
                                   test["extrapolation"]) for x, _ in split]
            self.assertEqual(len(xs), len(set(xs)))
            self.assertTrue(all(2 < abs(x) <= 4 for x, _ in test["extrapolation"]))
        for family in ("quadratic", "phase", "product"):
            clean, noisy = [h for h in hidden.values() if h["family"] == family]
            self.assertEqual(clean["extrapolation"], noisy["extrapolation"])

    def test_network_replay_reads_final_bias(self):
        weights = [0.0]*1152 + [1.25]
        network = dict(kind="mlp", widths=[1, 32, 32, 1], activation="tanh", center=0,
                       scale=1, weights=base64.b64encode(struct.pack("<1153d", *weights)).decode())
        self.assertEqual(replay(network, [-3, 0, 4]), [1.25]*3)
        with self.assertRaises(ValueError):
            replay(dict(network, scale=0), [1])

    @unittest.skipUnless(HAS_RESEARCH, "requires the research extra")
    def test_frozen_expression_gate_and_sizes(self):
        model = dict(kind="expression", expression={"var": "x"})
        held = {"one": dict(interpolation=[(2, 2)], extrapolation=[(4, 4)],
                            family="affine", condition="clean", gate=1e-8)}
        with tempfile.TemporaryDirectory() as directory:
            scope = prepare(Path(directory), "expression")
            rows = assess([dict(task="one", accepted=True, artifact=model, probe_x=[1], probe_y=[1]),
                           dict(task="one", accepted=False, artifact=model, probe_x=[1], probe_y=[1])],
                          held, {"expression": scope}, export=True)
            bad = invoke(scope[0], scope[1], [dict(artifact=dict(model, expression={"var": "bad"}),
                                                  points=[1])])
        self.assertIn("failure", bad["results"][0])
        self.assertEqual([r["solved"] for r in rows], [True, False])
        self.assertTrue(all(r["replay_verified"] for r in rows))
        self.assertEqual(rows[0]["model"], model)
        self.assertGreater(rows[0]["marginal_bytes"], rows[0]["artifact_bytes"])
        self.assertNotIn("probe_y", rows[0])
