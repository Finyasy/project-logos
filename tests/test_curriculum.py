import importlib.util
import unittest

HAS_RESEARCH = all(importlib.util.find_spec(p) for p in ("numpy", "scipy"))
if HAS_RESEARCH:
    from experiments.run_curriculum import (
        CAPACITY, POLICIES, Memory, generate, grade, samples, worker,
    )
    from logos.contracts import DevelopmentTask
    from logos.search import CandidateResult, polynomial


@unittest.skipUnless(HAS_RESEARCH, "requires research extra")
class CurriculumTests(unittest.TestCase):
    def test_revisits_keep_inputs_disjoint_and_worker_metadata_minimal(self):
        streams, held = generate(22)
        self.assertEqual([len(s) for s in streams], [40, 40, 40])
        for stream in streams:
            for task in stream:
                self.assertEqual(set(task), {"id", "train", "dev"})
                metadata = held[task["id"]]
                self.assertEqual(len(set(metadata["inputs"])), 160)
                if metadata["origin"]:
                    self.assertFalse(set(metadata["inputs"]) & set(held[metadata["origin"]]["inputs"]))

    def test_memory_caps_and_mines_from_accepted_candidates(self):
        memory = Memory("templates")
        for offset in range(1, 11):
            expr = polynomial((offset, 0, 1))
            task = DevelopmentTask(str(offset), samples([(0, offset)]), samples([(1, offset+1)]))
            memory.update(CandidateResult(expr, 0, 0), task)
        self.assertEqual(len(memory.skills), CAPACITY)
        self.assertEqual(memory.insertions, 10)
        self.assertEqual(len(memory.templates), 1)
        self.assertEqual(len(memory.templates[0].sources), CAPACITY)
        self.assertGreater(memory.snapshot()["archive_bytes"], 0)

    def test_stream_starts_empty_and_assessment_is_separate(self):
        streams, held = generate(17)
        result, = worker(streams[:1])
        self.assertEqual(len(result["rows"]), 40*len(POLICIES))
        for policy in POLICIES:
            first = next(r for r in result["rows"] if r["policy"] == policy)
            self.assertEqual(first["trials"][0]["kind"], "basis")
            self.assertNotIn("solved", first)
        grade([result], held)
        self.assertEqual(len(result["snapshots"]), 15)
        self.assertTrue(all("solved" in row for row in result["rows"]))
        self.assertEqual(result["summary"]["scratch"]["replay_acc"], 0)
