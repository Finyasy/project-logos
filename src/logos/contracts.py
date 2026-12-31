"""Typed contracts separating discovery inputs from independent assessment."""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class Sample:
    x: float
    y: float

    def __post_init__(self) -> None:
        for value in (self.x, self.y):
            if type(value) not in (int, float) or not math.isfinite(value):
                raise ValueError("samples must contain finite numbers")


@dataclass(frozen=True)
class DevelopmentTask:
    task_id: str
    train: tuple[Sample, ...]
    dev: tuple[Sample, ...]

    def __post_init__(self) -> None:
        if not self.task_id or not self.train or not self.dev:
            raise ValueError("task requires an ID and nonempty train/dev samples")
        if {s.x for s in self.train} & {s.x for s in self.dev}:
            raise ValueError("train and dev inputs must not overlap")


@dataclass(frozen=True)
class Budget:
    max_evaluations: int = 2000
    max_wall_seconds: float = 30.0

    def __post_init__(self) -> None:
        if type(self.max_evaluations) is not int or not 1 <= self.max_evaluations <= 100_000:
            raise ValueError("max_evaluations must be in [1, 100000]")
        if (
            type(self.max_wall_seconds) not in (int, float)
            or not math.isfinite(self.max_wall_seconds)
            or not 0 < self.max_wall_seconds <= 3600
        ):
            raise ValueError("max_wall_seconds must be finite and in (0, 3600]")


@dataclass(frozen=True)
class QualityGate:
    max_rmse: float = 1e-8

    def __post_init__(self) -> None:
        if (
            type(self.max_rmse) not in (int, float)
            or not math.isfinite(self.max_rmse)
            or self.max_rmse < 0
        ):
            raise ValueError("max_rmse must be a finite nonnegative number")

    def passes(self, train_rmse: float, dev_rmse: float) -> bool:
        return (
            math.isfinite(train_rmse)
            and math.isfinite(dev_rmse)
            and 0 <= train_rmse <= self.max_rmse
            and 0 <= dev_rmse <= self.max_rmse
        )
