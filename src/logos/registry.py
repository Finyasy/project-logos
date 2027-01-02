"""Local content-addressed skill registry (not a trust boundary)."""

import json
import os
from pathlib import Path
import re
import tempfile

from .contracts import QualityGate
from .dsl import Expr, parse
from .search import SearchResult

MAX_MANIFEST_BYTES = 16_384
SKILL_ID = re.compile(r"[a-f0-9]{64}")


class SkillRegistry:
    def __init__(self, root: Path):
        self.root = root

    def _path(self, skill_id: str) -> Path:
        if not SKILL_ID.fullmatch(skill_id):
            raise ValueError("skill_id must be a complete lowercase SHA-256 hash")
        return self.root / f"{skill_id}.json"

    def promote(self, task_id: str, result: SearchResult, gate: QualityGate) -> str:
        if (
            not result.passed_gate or result.best is None
            or not gate.passes(result.best.train_rmse, result.best.dev_rmse)
        ):
            raise ValueError("cannot promote a result that failed the quality gate")
        best = result.best
        expression = parse(best.expression.to_dict())
        skill_id = expression.content_hash
        path = self._path(skill_id)
        self.root.mkdir(parents=True, exist_ok=True)
        if path.exists():
            self.load(skill_id)
            return skill_id
        manifest = {
            "schema_version": 1,
            "skill_id": skill_id,
            "representation": "restricted_json_ast",
            "task_id": task_id,
            "expression": expression.to_dict(),
            "formula": expression.render(),
            "status": "accepted_development",
            "nodes": expression.nodes,
            "artifact_bytes": len(expression.canonical_bytes()),
            "train_rmse": best.train_rmse,
            "dev_rmse": best.dev_rmse,
            "gate_max_rmse": gate.max_rmse,
            "generator": result.strategy,
            "first_success": result.first_success,
            "evaluated": result.evaluated,
            "invalid": result.invalid,
        }
        payload = json.dumps(manifest, indent=2, sort_keys=True, allow_nan=False) + "\n"
        if len(payload.encode("utf-8")) > MAX_MANIFEST_BYTES:
            raise ValueError("manifest too large")
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=self.root, delete=False) as f:
            f.write(payload)
            temp = Path(f.name)
        try:
            os.replace(temp, path)
        finally:
            temp.unlink(missing_ok=True)
        return skill_id

    def manifest(self, skill_id: str) -> dict:
        path = self._path(skill_id)
        with path.open("rb") as f:
            data = f.read(MAX_MANIFEST_BYTES + 1)
        if len(data) > MAX_MANIFEST_BYTES:
            raise ValueError("manifest too large")
        try:
            manifest = json.loads(data)
            if (
                type(manifest) is not dict
                or manifest.get("schema_version") != 1
                or manifest.get("skill_id") != skill_id
                or manifest.get("status") != "accepted_development"
                or manifest.get("representation") != "restricted_json_ast"
            ):
                raise ValueError("invalid manifest identity/status")
            expression = parse(manifest["expression"])
            if expression.content_hash != skill_id:
                raise ValueError("expression hash mismatch")
        except (KeyError, json.JSONDecodeError, UnicodeError, RecursionError) as exc:
            raise ValueError("invalid skill manifest") from exc
        return manifest

    def load(self, skill_id: str) -> Expr:
        return parse(self.manifest(skill_id)["expression"])

    def list_ids(self) -> list[str]:
        if not self.root.exists():
            return []
        return sorted(path.stem for path in self.root.glob("*.json") if SKILL_ID.fullmatch(path.stem))
