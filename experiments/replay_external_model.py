"""Trusted standard-library replay for Decision 021 model artifacts."""

import json
import math
from pathlib import Path
import sys
import time


def prepare(artifact):
    if artifact["kind"] == "expression":
        package_root = str(Path(__file__).resolve().parent)
        if package_root not in sys.path:
            sys.path.insert(0, package_root)
        from logos.dsl import parse
        return parse(artifact["expression"]).evaluate
    if (artifact["kind"] != "mlp" or artifact["widths"] != [1, 32, 32, 1]
            or artifact["activation"] != "tanh" or artifact["scale"] <= 0):
        raise ValueError("invalid network configuration")
    import base64
    import struct

    weights = struct.unpack("<1153d", base64.b64decode(artifact["weights"], validate=True))
    center, scale = artifact["center"], artifact["scale"]
    layers = []
    position = 0
    for inputs, outputs in zip(artifact["widths"], artifact["widths"][1:]):
        end = position + inputs*outputs
        matrix = [weights[i:i+inputs] for i in range(position, end, inputs)]
        layers.append((matrix, weights[end:end+outputs]))
        position = end + outputs

    def predict(x):
        vector = [(x-center)/scale]
        for index, (matrix, bias) in enumerate(layers):
            vector = [math.fsum(a*b for a, b in zip(row, vector))+offset
                      for row, offset in zip(matrix, bias)]
            if index < 2:
                vector = [math.tanh(value) for value in vector]
        return vector[0]

    return predict


def replay(artifact, points):
    predict = prepare(artifact)
    output = [float(predict(float(x))) for x in points]
    if not all(math.isfinite(value) for value in output):
        raise ValueError("nonfinite replay prediction")
    return output


def main():
    request = json.load(sys.stdin)
    results = []
    for job in request["jobs"]:
        try:
            start = time.perf_counter_ns()
            predictions = replay(job["artifact"], job["points"])
            results.append({"predictions": predictions})
            if not request.get("inventory"):
                results[-1]["replay_ms"] = (time.perf_counter_ns()-start)/1e6
        except (ValueError, ArithmeticError) as exc:
            results.append({"failure": str(exc)})
    payload = {"results": results}
    if request.get("inventory"):
        payload["modules"] = sorted({str(Path(m.__file__).resolve())
                                     for m in tuple(sys.modules.values())
                                     if isinstance(getattr(m, "__file__", None), str)})
        payload["prefix"] = sys.base_prefix
    json.dump(payload, sys.stdout, allow_nan=False)


if __name__ == "__main__":
    main()
