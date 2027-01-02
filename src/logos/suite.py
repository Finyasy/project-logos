"""Public numerical fixtures. Keep all assessment samples outside the proposer."""

import math
import random
from .benchmark import Tutorial
from .contracts import DevelopmentTask, Sample

FAMILIES = ("affine", "quadratic", "periodic", "mixed", "offgrid", "rational", "outside")


def fixture(family: str, seed: int = 42) -> Tutorial:
    functions = {
        "affine": lambda x: 1.25*x - 0.5,
        "quadratic": lambda x: 2.75*x*x + 0.2*x - 1.1,
        "periodic": lambda x: 1.4*math.cos(2*x),
        "mixed": lambda x: 2*math.sin(3*x) + x*x,
        "offgrid": lambda x: 1.7*math.sin(2.63*x) + 0.65*x*x,
        "rational": lambda x: 2/(1 + x*x),
        "outside": lambda x: abs(x),
    }
    fn = functions[family]
    rng = random.Random(seed)
    xs = rng.sample(range(-2000, 2001), 128)
    samples = tuple(Sample(i/1000, fn(i/1000)) for i in xs)
    outer = rng.sample(range(2100, 4001), 32)
    ood = tuple(Sample(x, fn(x)) for i, v in enumerate(outer)
                for x in [(-1 if i % 2 else 1)*v/1000])
    return Tutorial(DevelopmentTask("public-" + family, samples[:64], samples[64:96]),
                    samples[96:], ood, seed)


def read_samples(path) -> tuple[Sample, ...]:
    """Read one univariate partition without any expression or target metadata."""
    import csv

    rows = []
    seen = set()
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        if next(reader, None) != ["x", "y"]:
            raise ValueError("CSV header must be x,y")
        for fields in reader:
            if len(fields) != 2 or len(rows) >= 10000:
                raise ValueError("expected at most 10000 pairs per file")
            point = Sample(*map(float, fields))
            if point.x in seen or max(abs(point.x), abs(point.y)) > 1e12:
                raise ValueError("duplicate input or out-of-range sample")
            seen.add(point.x)
            rows.append(point)
    if not rows:
        raise ValueError("empty CSV partition")
    return tuple(rows)
