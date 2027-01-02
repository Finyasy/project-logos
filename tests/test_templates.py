import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from logos.cli import main
from logos.contracts import QualityGate
from logos.dsl import parse
from logos.registry import SkillRegistry
from logos.search import CandidateResult, SearchResult, polynomial
from logos.skills import skill_templates


class TemplateTests(unittest.TestCase):
    def test_generalize_and_bind(self):
        programs = [polynomial((c, 0, 1)) for c in (1, 4, 9)]
        template, = skill_templates(tuple(programs))
        self.assertEqual(template, skill_templates(tuple(reversed(programs)))[0])
        self.assertEqual(template.bind(7).evaluate(3), 16)
        with self.assertRaises(ValueError):
            parse(template.pattern)
        for value in (True, float("nan"), 17):
            with self.assertRaises(ValueError):
                template.bind(value)

    def test_reject_spurious_support(self):
        p = polynomial((1, 2))
        for other in (p, polynomial((4, 3)), polynomial((1, 0, 2))):
            self.assertEqual(skill_templates((p, other)), [])
        self.assertEqual(skill_templates((parse({"const": 1}), parse({"const": 2}))), [])
        with self.assertRaises(ValueError):
            skill_templates((p,) * 9)

    def test_nested_fitted_parameter(self):
        def wave(k):
            return parse({"op": "sin", "args": [{"op": "mul", "args": [
                {"var": "x"}, {"fit": k}]}]})
        template, = skill_templates((wave(1.5), wave(2.5)))
        self.assertEqual(template.bind(3.5), wave(3.5))

    def test_cli_read_only(self):
        with tempfile.TemporaryDirectory() as root:
            registry = SkillRegistry(Path(root))
            for c in (1, 4, 9):
                best = CandidateResult(polynomial((c, 0, 1)), 0, 0)
                result = SearchResult(best, 1, 0, 0, "search_exhausted", True)
                registry.promote(str(c), result, QualityGate())
            ids = registry.list_ids()
            with redirect_stdout(io.StringIO()) as out:
                self.assertEqual(main(["--store", root, "skills", "templates",
                                       *ids, "--value", "7"]), 0)
            row, = json.loads(out.getvalue())
            self.assertEqual(sorted(row["sources"]), ids)
            self.assertEqual(parse(row["candidate"]).evaluate(2), 11)
            self.assertEqual(registry.list_ids(), ids)
