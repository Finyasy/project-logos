"""Public synthetic tutorial. It is not a secret or confirmatory benchmark."""

from dataclasses import dataclass
import random
from .contracts import DevelopmentTask, Sample


@dataclass(frozen=True)
class Tutorial:
    development: DevelopmentTask
    interpolation: tuple[Sample, ...]
    extrapolation: tuple[Sample, ...]
    seed: int


def tutorial(seed: int = 42) -> Tutorial:
    rng = random.Random(seed)

    # Known generating function remains in the fixture, not the discovery API.
    def target(x: float) -> float:
        return 3 * x * x + 2 * x + 5

    # Sampling without replacement guarantees distinct in-range x values.
    values = rng.sample(range(-200, 201), 64)
    samples = tuple(Sample(i / 100, target(i / 100)) for i in values)
    ood_values = rng.sample(list(range(-400, -209)) + list(range(210, 401)), 24)
    return Tutorial(
        DevelopmentTask("public-quadratic", samples[:24], samples[24:40]),
        samples[40:],
        tuple(Sample(i / 100, target(i / 100)) for i in ood_values),
        seed,
    )
