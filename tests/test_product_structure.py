import importlib.util
import unittest

HAS_RESEARCH = all(importlib.util.find_spec(p) for p in ("numpy", "scipy"))
if HAS_RESEARCH:
    from experiments.run_product_structure import generate, worker, assess


@unittest.skipUnless(HAS_RESEARCH, "requires the research extra")
class ProductStructureTests(unittest.TestCase):
    def test_paired_partitions_and_heldout_frequencies(self):
        records, held = generate(11, draws_per_frequency=1)
        self.assertEqual(len(records), 6)
        for clean, noisy in zip(records[::2], records[1::2]):
            self.assertEqual([x for x, _ in clean["train"]], [x for x, _ in noisy["train"]])
            self.assertNotEqual(clean["dev"], noisy["dev"])
            a, b = held[clean["task_id"]], held[noisy["task_id"]]
            self.assertEqual(a["extrapolation"], b["extrapolation"])
            xs = [x for x, _ in clean["train"] + clean["dev"] + a["interpolation"] + a["extrapolation"]]
            self.assertEqual(len(set(xs)), 160)

    def test_supplied_and_hidden_recover_noiseless_product(self):
        records, held = generate(11, draws_per_frequency=1)
        output = worker(records)
        assess(output, held)
        for row in output["runs"]:
            if row["condition"] != "clean":
                continue
            if row["arm"] == "O":
                self.assertTrue(row["solved"])
                self.assertEqual(len(row["trials"]), 1)
            elif row["arm"] == "H":
                self.assertTrue(row["solved"] and row["frequency_correct"])
                self.assertGreater(len(row["trials"]), 1)
            else:
                self.assertLessEqual(len(row["trials"]), 20)
