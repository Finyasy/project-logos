"""Evaluate every bounded integer quadratic on common, independently split inputs."""

import random
import time
import numpy as np
from .benchmark import tutorial
from .search import candidates


def census(seed: int = 42) -> dict:
    start = time.monotonic()
    items = list(candidates())
    suite = tutorial(seed)
    # Independent target coefficient table, in c0, c1, c2 order.
    coeffs = np.array([(c, b, a) for c in range(-5, 6)
                       for b in range(-5, 6) for a in range(-5, 6)])
    degrees = np.where(coeffs[:, 2] != 0, 2, np.where(coeffs[:, 1] != 0, 1, 0))
    sizes = np.max(abs(coeffs), axis=1)
    train, dev = suite.development.train, suite.development.dev

    def design(samples):
        return np.vander([s.x for s in samples], N=3, increasing=True)

    def errors(samples):
        outputs = np.array([[p.evaluate(s.x) for s in samples] for p in items])
        targets = coeffs @ design(samples).T
        # Direct residuals avoid catastrophic cancellation near zero.
        return np.stack([np.sqrt(np.mean((outputs - row)**2, axis=1)) for row in targets])

    eligible = (errors(train) <= 1e-8) & (errors(dev) <= 1e-8)
    if not np.all(eligible.sum(axis=1) == 1):
        raise ValueError("expected one eligible candidate per task")
    rows = []
    for permutation_seed in (None, seed, seed+1, seed+2):
        order = list(range(len(items)))
        if permutation_seed is not None:
            random.Random(permutation_seed).shuffle(order)
        first = eligible[:, order].argmax(axis=1) + 1
        for limit in (100, 500, 1000, len(items)):
            hit = first <= limit
            rows.append({
                "shuffle_seed": permutation_seed, "limit": limit, "success": int(hit.sum()),
                "by_degree": [int(hit[degrees == d].sum()) for d in range(3)],
                "by_max_abs_coefficient": [int(hit[sizes == k].sum()) for k in range(6)],
            })
    search_seconds = time.monotonic() - start
    t0 = time.monotonic()
    matrix = design(train)
    weights, _, rank, _ = np.linalg.lstsq(matrix, matrix @ coeffs.T, rcond=None)
    if rank != 3:
        raise ValueError("rank-deficient control")
    controls = {}
    for name, fitted in [("continuous", weights), ("rounded", np.rint(weights).clip(-5, 5))]:
        metrics = {}
        for label, split in [("train", train), ("dev", dev), ("id", suite.interpolation),
                             ("ood", suite.extrapolation)]:
            residuals = design(split) @ (fitted - coeffs.T)
            metrics[label] = np.sqrt(np.mean(residuals**2, axis=0))
        controls[name] = {
            "success": int(((metrics["train"] <= 1e-8) & (metrics["dev"] <= 1e-8)).sum()),
            "max_rmse": {k: float(v.max()) for k, v in metrics.items()},
        }
    return {"tasks": len(coeffs), "seed": seed, "search": rows,
            "degree_counts": np.bincount(degrees).tolist(),
            "size_counts": np.bincount(sizes).tolist(), "known_basis": controls,
            "shared_matrix_seconds": search_seconds,
            "batched_control_seconds": time.monotonic() - t0}
