"""Development-only fitting workers for Decision 021."""

import base64
import json
import math
import os
import struct
import sys
import tempfile
import time

import numpy as np

from experiments.replay_external_model import replay
from logos.contracts import Budget, DevelopmentTask, QualityGate, Sample
from logos.dsl import parse
from logos.symbolic import search
from logos.skills import SkillTemplate

TOLERANCE = 1e-9
PY_SR_OPERATORS = (["+", "-", "*", "/"], ["sin", "cos", "exp", "log"])


def training_task(request):
    return DevelopmentTask(request["id"], tuple(Sample(*r) for r in request["train"]),
                           tuple(Sample(*r) for r in request["dev"]))


def errors(predictions, targets):
    result = np.linalg.norm(np.asarray(predictions, dtype=float)-targets)/math.sqrt(len(targets))
    if not math.isfinite(result):
        raise ValueError("nonfinite fit error")
    return float(result)


def validate_native(artifact, probe_x, native):
    predicted = replay(artifact, probe_x)
    if not np.allclose(predicted, native, rtol=0, atol=TOLERANCE):
        raise ValueError("export does not reproduce native predictions")
    return predicted


def fit_adaptive(request, task, gate, setup):
    library, templates = setup
    start = time.monotonic()
    run = search(task, budget=Budget(20, request["seconds"]), gate=gate, stop_first=True,
                 replay=library, templates=templates, compose_memory=True, selective=True, noise_multiplier=2.0,
                 memory_attempts=4, memory_gap_ratio=0.15, robust_factor=2.0,
                 robust_templates_only=True)
    fit_ms = (time.monotonic()-start)*1000
    result = run.search
    row = dict(fit_ms=fit_ms, proposals=result.evaluated, nonlinear_calls=run.diagnostics["nonlinear_calls"],
               accepted=result.passed_gate, stop=result.stop_reason, invalid=result.invalid, export_ms=0,
               attempts=run.trials, diagnostics=run.diagnostics)
    if result.best is not None:
        export_start = time.monotonic()
        best = result.best
        artifact = dict(kind="expression", expression=best.expression.to_dict())
        xs = [sample.x for sample in task.dev]
        row.update(artifact=artifact, probe_x=xs,
                   probe_y=validate_native(artifact, xs, [best.expression.evaluate(x) for x in xs]),
                   train_rmse=best.train_rmse, dev_rmse=best.dev_rmse)
        row["export_ms"] = (time.monotonic()-export_start)*1000
    return row


def fit_mlp(request, task, gate, torch):
    start = time.monotonic()
    torch.manual_seed(request["seed"])
    nn = torch.nn
    model = nn.Sequential(nn.Linear(1, 32), nn.Tanh(), nn.Linear(32, 32), nn.Tanh(),
                          nn.Linear(32, 1)).double()
    x = np.array([s.x for s in task.train])
    center, scale = float(x.mean()), max(float(x.std()), 1e-12)
    tx = torch.from_numpy((x-center)/scale).reshape(-1, 1)
    ty = torch.tensor([s.y for s in task.train], dtype=torch.float64)
    optimizer = torch.optim.Adam(model.parameters(), lr=0.01)
    for _ in range(500):
        optimizer.zero_grad()
        loss = nn.functional.mse_loss(model(tx).flatten(), ty)
        loss.backward()
        optimizer.step()
    model.eval()
    fit_ms = (time.monotonic()-start)*1000
    export_start = time.monotonic()
    weights = [float(v) for p in model.parameters() for v in p.detach().reshape(-1)]
    artifact = dict(kind="mlp", widths=[1, 32, 32, 1], activation="tanh", center=center,
                    scale=scale, weights=base64.b64encode(struct.pack("<1153d", *weights)).decode())
    xs = [s.x for s in task.dev]
    dx = torch.from_numpy((np.array(xs)-center)/scale).reshape(-1, 1)
    with torch.no_grad():
        train = errors(model(tx).flatten().numpy(), ty.numpy())
        predicted = validate_native(artifact, xs, model(dx).flatten().numpy())
    dev = errors(predicted, [s.y for s in task.dev])
    return dict(artifact=artifact, probe_x=xs, probe_y=predicted, fit_ms=fit_ms,
                export_ms=(time.monotonic()-export_start)*1000, steps=500,
                accepted=gate.passes(train, dev), train_rmse=train,
                dev_rmse=dev, stop="step_limit")


def sympy_tree(node, sympy):
    if isinstance(node, sympy.Symbol) and str(node) == "x0":
        return {"var": "x"}
    if node.is_number and not node.free_symbols and node.is_real:
        return {"fit": float(node)}
    if node.func in (sympy.Add, sympy.Mul):
        op = "add" if node.func == sympy.Add else "mul"
        children = iter(sympy_tree(child, sympy) for child in node.args)
        value = next(children)
        for child in children:
            value = {"op": op, "args": [value, child]}
        return value
    if node.func == sympy.Pow and node.args[1].is_Integer:
        power = int(node.args[1])
        if not 1 <= abs(power) <= 6:
            raise ValueError("unsupported exported power")
        base = sympy_tree(node.args[0], sympy)
        value = base
        for _ in range(abs(power)-1):
            value = {"op": "mul", "args": [value, base]}
        return value if power > 0 else {"op": "div", "args": [{"const": 1}, value]}
    ops = {sympy.sin: "sin", sympy.cos: "cos", sympy.exp: "exp", sympy.log: "log"}
    if node.func in ops and len(node.args) == 1:
        return {"op": ops[node.func], "args": [sympy_tree(node.args[0], sympy)]}
    raise ValueError("unsupported symbolic operator")


def fit_product(request, task, gate, setup):
    from experiments.run_offgrid_product import GRID, expression_for, product_search
    from logos.evaluation import rmse

    def refine_native(xs, ys, center, amplitude, trial):
        dx = np.asarray([point.x for point in task.dev])
        a, frequency, calls, native = setup(xs, ys, dx, amplitude, center)
        a, frequency = float(a), float(frequency)
        trial["native_evaluations"] = float(calls)
        artifact = dict(kind="expression", expression=expression_for(a, frequency).to_dict())
        validate_native(artifact, dx, native)
        return a, frequency

    row = product_search(task, gate, GRID, refine=True, budget=Budget(20, request["seconds"]),
                         refiner=refine_native if setup is not None else None,
                         bracket_limit=request.get("bracket_limit", 1),
                         adaptive_gap=request.get("adaptive_gap"),
                         expand_on_rejection=request.get("expand_on_rejection", False))
    start = time.monotonic()
    candidate = row.pop("candidate")
    if candidate is None:
        scored = [attempt for attempt in row["trials"] if "dev_rmse" in attempt]
        if scored:
            best = min(scored, key=lambda attempt: (attempt["dev_rmse"], attempt["attempt"]))
            candidate = expression_for(best["amplitude"], best["frequency"]).to_dict()
    row.update(fit_ms=row.pop("elapsed_ms"), attempts=row.pop("trials"))
    if candidate is not None:
        expression = parse(candidate)
        artifact = dict(kind="expression", expression=candidate)
        xs = [sample.x for sample in task.dev]
        row.update(artifact=artifact, probe_x=xs,
                   probe_y=validate_native(artifact, xs, [expression.evaluate(x) for x in xs]),
                   train_rmse=rmse(expression, task.train), dev_rmse=rmse(expression, task.dev))
    row["export_ms"] = (time.monotonic()-start)*1000
    return row


def fit_pysr(request, task, gate, setup):
    pysr, sympy = setup
    start = time.monotonic()
    train_x = np.array([s.x for s in task.train])
    dev_x = np.array([s.x for s in task.dev])
    train_y = np.array([s.y for s in task.train])
    dev_y = np.array([s.y for s in task.dev])
    with tempfile.TemporaryDirectory(prefix="logos-pysr-") as directory:
        model = pysr.PySRRegressor(
            niterations=10, populations=4, population_size=24, maxsize=20,
            binary_operators=PY_SR_OPERATORS[0], unary_operators=PY_SR_OPERATORS[1],
            deterministic=True, parallelism="serial", random_state=request["seed"], precision=64,
            timeout_in_seconds=None if request.get("parent_deadline_only") else max(0.05, request["seconds"]*0.70),
            progress=False, verbosity=0,
            input_stream="devnull", output_directory=directory,
        )
        model.fit(train_x[:, None], train_y)
        fit_ms = (time.monotonic()-start)*1000
        start = time.monotonic()
        best, attempts = None, []
        for index in range(len(model.equations_)):
            try:
                expression = parse(sympy_tree(model.sympy(index=index), sympy))
                artifact = dict(kind="expression", expression=expression.to_dict())
                train = errors(replay(artifact, train_x), train_y)
                predictions = validate_native(artifact, dev_x, model.predict(dev_x[:, None], index=index))
                dev = errors(predictions, dev_y)
                eligible = gate.passes(train, dev)
                rank = (not eligible, dev, expression.nodes, index)
                attempts.append(dict(candidate=index, train_rmse=train, dev_rmse=dev, accepted=eligible))
                if best is None or rank < best[0]:
                    best = (rank, dict(artifact=artifact, probe_x=dev_x.tolist(), probe_y=predictions,
                                       train_rmse=train, dev_rmse=dev, accepted=eligible))
            except (ValueError, ArithmeticError, TypeError, RuntimeError) as exc:
                attempts.append(dict(candidate=index, failure=str(exc)))
        row = dict(fit_ms=fit_ms, export_ms=(time.monotonic()-start)*1000,
                   candidates=len(model.equations_), attempts=attempts,
                   unsupported_exports=sum("failure" in attempt for attempt in attempts),
                   accepted=False, configured_iterations=10, stop="pysr_returned")
        if best is not None:
            row.update(best[1])
        return row


def main():
    engine = sys.argv[1]
    channel = os.fdopen(int(os.environ["LOGOS_BASELINE_CHANNEL"]), "w", buffering=1)
    requests = os.fdopen(int(os.environ["LOGOS_BASELINE_REQUEST"]))
    start = time.monotonic()
    if engine == "adaptive":
        with open(sys.argv[2]) as source:
            payload = json.load(source)
        setup = (tuple(parse(v) for v in payload["skills"]),
                 tuple(SkillTemplate(**v) for v in payload["templates"]))
        fitter, version = fit_adaptive, {}
    elif engine == "torch":
        import torch
        torch.set_num_threads(1)
        torch.set_num_interop_threads(1)
        fitter, setup, version = fit_mlp, torch, {"torch": str(torch.__version__)}
    elif engine == "logos_product":
        fitter, setup, version = fit_product, None, {}
    elif engine in ("pysr", "pysr_fixed"):
        import pysr
        import sympy
        if pysr.jl.seval("Threads.nthreads()") != 1:
            raise RuntimeError("External baselines require a single Julia computation thread")
        if engine == "pysr_fixed":
            from pathlib import Path
            pysr.jl.include(str(Path(__file__).with_name("shared_product_optimizer.jl")))
            fitter, setup = fit_product, pysr.jl.SharedProductOptimizer.refine
        else:
            fitter, setup = fit_pysr, (pysr, sympy)
        version = {
            "pysr": str(pysr.__version__), "julia": str(pysr.jl.seval("VERSION")),
            "symbolic_regression": str(pysr.jl.seval("Base.pkgversion(SymbolicRegression)")),
        }
    else:
        raise ValueError("unknown baseline")
    print(json.dumps(dict(ready=True, import_ms=(time.monotonic()-start)*1000, versions=version)),
          file=channel, flush=True)
    for line in requests:
        request = json.loads(line)
        cpu_start = time.process_time()
        try:
            row = fitter(request, training_task(request), QualityGate(request["gate"]), setup)
        except Exception as exc:
            row = dict(accepted=False, stop="worker_error", failure=f"{type(exc).__name__}: {exc}")
        row["cpu_ms"] = (time.process_time()-cpu_start)*1000
        print(json.dumps(row, allow_nan=False), file=channel, flush=True)


if __name__ == "__main__":
    main()
