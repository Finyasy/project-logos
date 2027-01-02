"""Replay Decision 015's ten screen-rejected routes (Decision 018)."""

import argparse
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
from statistics import median
import tempfile

import numpy as np
import scipy

from logos.contracts import QualityGate, Sample
from logos.dsl import Expr, parse
from logos.evaluation import rmse
from logos.fitting import FitStats, fit_template
from logos.skills import SkillTemplate, compose

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT/"artifacts/adaptive_stress/trace.json"
CORE_FILES = ("contracts.py", "dsl.py", "evaluation.py", "fitting.py", "skills.py")


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sealed_directory(commitment):
    for candidate in Path(tempfile.gettempdir()).glob("logos-locked-*/manifest.json"):
        if digest(candidate) == commitment:
            return candidate.parent
    raise FileNotFoundError("original sealed run unavailable; pass --sealed-dir if it was moved")


def verify_inputs(report, directory):
    manifest_path = directory/"manifest.json"
    if digest(manifest_path) != report["suite_commitment"]:
        raise ValueError("manifest does not match the original commitment")
    manifest = read(manifest_path)
    for name in ("development.json", "assessment.json"):
        expected = [sha for path, sha in manifest["checksums"].items() if Path(path).name == name]
        if len(expected) != 1 or digest(directory/name) != expected[0]:
            raise ValueError(f"sealed partition failed verification: {name}")
    if digest(directory/"candidates.json") != report["candidate_sha256"]:
        raise ValueError("original candidate digest does not match")
    for name in CORE_FILES:
        if digest(ROOT/"src/logos"/name) != report["source_sha256"][name]:
            raise ValueError(f"archived implementation has changed: {name}")
    if (scipy.__version__, np.__version__) != (report["scipy"], report["numpy"]):
        raise ValueError("NumPy or SciPy differs from the archived run")


def source_program(source):
    if "expression" in source:
        return parse(source["expression"])

    def unpack(node):
        return Expr(node["op"], tuple(unpack(child) for child in node["args"]), node["value"])

    return parse(unpack(source["result"]["best"]["expression"]).to_dict())


def select_routes(report, original, assessment):
    tasks = {(row["family"], row["condition"], row["seed"]): task_id
             for task_id, row in assessment.items()}
    rows = {(row["family"], row["condition"], row["seed"], row["arm"]): row
            for row in report["runs"]}
    frozen = {(row["task_id"], row["arm"]): row for row in original["runs"]}
    programs = [source_program(row) for row in original["sources"]]
    library = {expr.content_hash: expr for expr in programs}
    routes, d_only = [], 0
    for key, d in rows.items():
        if key[-1] != "D" or not d["solved"]:
            continue
        adaptive = rows[key[:3]+("E",)]
        if adaptive["solved"]:
            continue
        d_only += 1
        task_id = tasks[key[:3]]
        winner = d["trials"][-1]
        if (winner != frozen[task_id, "D"]["trials"][-1]
                or winner["expression"] != frozen[task_id, "D"]["candidate"]):
            raise ValueError("D winner differs from the original frozen candidate")
        if winner["kind"] not in ("template", "composition"):
            raise ValueError("unexpected non-template D route")
        template = SkillTemplate(winner["pattern"], winner["sources"])
        if asdict(template) not in original["templates"]:
            raise ValueError("winner does not use an original mined template")
        inner = library[winner["skill"]] if winner["kind"] == "composition" else None
        probe_expression = template.bind(median(template.sources.values()))
        if inner is not None:
            probe_expression = compose(probe_expression, inner)
        routing = adaptive["diagnostics"]["routing"]
        if routing != frozen[task_id, "E"]["diagnostics"]["routing"]:
            raise ValueError("Adaptive E routing differs from the original frozen record")
        matches = [probe for probe in routing["probes"]
                   if probe["kind"] == winner["kind"] and probe.get("formula") == probe_expression.render()]
        if len(matches) != 1 or "centered_rmse" not in matches[0]:
            raise ValueError("D route does not map uniquely to an Adaptive E probe")
        spread = matches[0]["centered_rmse"]
        threshold = routing["noise_threshold"]
        if spread > threshold:
            routes.append((task_id, template, inner, dict(
                family=key[0], condition=key[1], draw=key[2], route=probe_expression.render(),
                original_e_stop=adaptive["stop"], original_e_accepted=adaptive["accepted"],
                original_d_rmse={name: d[name] for name in ("interpolation", "extrapolation")},
                spread=spread, screen_threshold=threshold, noise_estimate=routing["noise_estimate"],
            )))
    if (d_only, len(routes)) != (15, 10):
        raise ValueError("audit must recover exactly the original 10 screen rejections")
    return routes


def samples(rows):
    return tuple(Sample(*row) for row in rows)


def force_fit(record, template, inner, metadata):
    gate = QualityGate(record["max_rmse"])
    sigma = metadata["noise_estimate"]
    scale = max(0.005, 2.0*sigma) if sigma is not None and sigma >= 0.005 else None
    stats = FitStats()
    result = dict(**metadata, gate=gate.max_rmse, fit_scale=scale, status="fit_failure")
    try:
        train, dev = samples(record["train"]), samples(record["dev"])
        program = fit_template(template, inner, train, stats, scale=scale)
        train_error, dev_error = rmse(program, train), rmse(program, dev)
        result.update(train_rmse=train_error, dev_rmse=dev_error,
                      train_pass=train_error <= gate.max_rmse, dev_pass=dev_error <= gate.max_rmse,
                      status="development_gate_failed")
        if gate.passes(train_error, dev_error):
            result.update(candidate=program.to_dict(), status="assessment_pending")
    except (ValueError, ArithmeticError, np.linalg.LinAlgError) as exc:
        result["failure"] = str(exc)
    result["compute"] = asdict(stats)
    return result


def assess(result, hidden):
    """Assess both locked splits only for a frozen development acceptance."""
    candidate = result.pop("candidate", None)
    if candidate is None:
        return result
    program = parse(candidate)
    result["expression"] = program.render()
    for split in ("interpolation", "extrapolation"):
        try:
            error = rmse(program, samples(hidden[split]))
            result[f"{split}_rmse"] = error
            result[f"{split}_pass"] = error <= result["gate"]
        except ValueError as exc:
            result[f"{split}_pass"] = False
            result[f"{split}_failure"] = str(exc)
    result["status"] = "passed" if all(result[f"{s}_pass"] for s in
                                       ("interpolation", "extrapolation")) else "assessment_gate_failed"
    return result


def main(directory=None):
    report = read(REPORT)
    directory = directory or sealed_directory(report["suite_commitment"])
    verify_inputs(report, directory)
    original = read(directory/"candidates.json")
    assessment = read(directory/"assessment.json")
    dev = {record["task_id"]: record for record in read(directory/"development.json")["records"]}
    selected = select_routes(report, original, assessment)
    fits = {}
    for task_id, template, inner, metadata in selected:
        if dev[task_id]["max_rmse"] != report["gates"][metadata["condition"]]:
            raise ValueError("task threshold does not match the archived gate")
        fits[task_id] = force_fit(dev[task_id], template, inner, metadata)
    with tempfile.TemporaryDirectory(prefix="logos-original-route-audit-") as folder:
        frozen = Path(folder)/"forced_fits.json"
        frozen.write_text(json.dumps(fits, allow_nan=False))
        frozen_digest = digest(frozen)
        verify_inputs(report, directory)
        rows = [assess(row, assessment[task_id]) for task_id, row in read(frozen).items()]
        if digest(frozen) != frozen_digest:
            raise ValueError("forced candidate outputs changed during assessment")
    statuses = ("fit_failure", "development_gate_failed", "assessment_gate_failed", "passed")
    counts = {status: sum(r["status"] == status for r in rows) for status in statuses}
    assert sum(counts.values()) == len(rows)
    payload = dict(schema=1, public=True, kind="original_route_audit",
                   original_suite_commitment=report["suite_commitment"],
                   original_candidate_sha256=report["candidate_sha256"],
                   forced_candidate_sha256=frozen_digest, counts=counts, rows=rows,
                   source_sha256={p.name: digest(p) for p in (
                       Path(__file__), ROOT/"docs/decisions/018-original-forced-route-audit.md",
                       *[ROOT/"src/logos"/name for name in CORE_FILES])})
    output = ROOT/"artifacts/original_route_audit"
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=output, delete=False) as temp:
        json.dump(payload, temp, indent=2, allow_nan=False)
        temp.write("\n")
    Path(temp.name).replace(output/"trace.json")
    print(json.dumps(counts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sealed-dir", type=Path)
    main(parser.parse_args().sealed_dir)
