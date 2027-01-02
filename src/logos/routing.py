"""A bounded training-only screen for replay and additive offsets."""

import math
from statistics import median, pstdev
import time

from .contracts import Sample
from .dsl import Expr
from .skills import SkillTemplate, compose

Proposal = tuple[str, SkillTemplate | None, Expr | None]


def estimate_noise(train: tuple[Sample, ...]) -> tuple[float | None, int]:
    """Estimate noise from unit-norm contrasts that cancel quadratic signal."""
    points = sorted(train[:64], key=lambda point: point.x)
    contrasts = []
    for start in range(0, len(points)-3, 4):
        group = points[start:start+4]
        width = group[-1].x-group[0].x
        if not math.isfinite(width) or width <= 0:
            continue
        xs = [(point.x-group[0].x)/width for point in group]
        if min(b-a for a, b in zip(xs, xs[1:])) < 1e-6:
            continue
        weights = [1/math.prod(x-y for j, y in enumerate(xs) if j != i)
                   for i, x in enumerate(xs)]
        norm = math.hypot(*weights)
        contrast = math.fsum(point.y*(weight/norm) for point, weight in zip(group, weights))
        contrasts.append(abs(contrast))
    count = len(contrasts)
    if count < 4:
        return None, count
    return median(contrasts)/0.67448975, count


def soft_l1_spread(residuals: list[float], scale: float) -> float:
    """Median-centered root mean Soft L1 loss in target units."""
    center = median(residuals)
    offsets = [abs(value-center) for value in residuals]
    # Rationalize sqrt(1 + z²) - 1 to preserve precision at small residuals.
    losses = [2*scale*offset*(offset/(math.hypot(scale, offset)+scale))
              for offset in offsets]
    return math.sqrt(math.fsum(losses)/len(losses))


def select(train: tuple[Sample, ...], proposals: list[Proposal], *,
           noise_threshold: float | None = None,
           noise_multiplier: float | None = None,
           memory_attempts: int | None = None,
           memory_gap_ratio: float | None = None,
           soft_screen_multiplier: float | None = None) -> tuple[list[Proposal], dict]:
    if noise_threshold is not None and (
        not math.isfinite(noise_threshold) or noise_threshold <= 0
    ):
        raise ValueError("noise threshold must be finite and positive")
    if memory_attempts is not None and (
        type(memory_attempts) is not int or not 1 <= memory_attempts <= 4
        or noise_multiplier is None
    ):
        raise ValueError("ranked memory requires a budget of one to four and noise estimation")
    if memory_gap_ratio is not None and (
        memory_attempts is None or not math.isfinite(memory_gap_ratio)
        or not 0 <= memory_gap_ratio <= 1
    ):
        raise ValueError("adaptive memory requires a ranked budget and a gap ratio in [0, 1]")
    if soft_screen_multiplier is not None and (
        memory_attempts is None or not math.isfinite(soft_screen_multiplier)
        or soft_screen_multiplier <= 0
    ):
        raise ValueError("Soft L1 eligibility requires ranked memory and a positive multiplier")
    start = time.monotonic()
    points = train[:8]
    log = dict(probes=[], predictions=0, selected="basis", failures=0)
    if noise_multiplier is not None:
        if noise_threshold is not None or not math.isfinite(noise_multiplier) or noise_multiplier <= 0:
            raise ValueError("estimated-noise routing requires a positive multiplier and no fixed threshold")
        estimator_start = time.monotonic()
        sigma, contrast_count = estimate_noise(train)
        noise_threshold = max(0.070, min(0.36, noise_multiplier*sigma)) if sigma is not None else 0.070
        log.update(noise_estimate=sigma, noise_multiplier=noise_multiplier,
                   contrast_count=contrast_count,
                   estimator_ms=(time.monotonic()-estimator_start)*1000)
    selected = []
    ranked = []
    best_route = None
    best_spread = math.inf
    if noise_threshold is not None:
        log.update(noise_threshold=noise_threshold, decision="scratch")
    if soft_screen_multiplier is not None:
        sigma = log["noise_estimate"]
        soft_scale = max(0.005, 2*sigma) if sigma is not None else 0.070
        soft_threshold = soft_screen_multiplier*noise_threshold
        log.update(soft_screen_scale=soft_scale, soft_screen_threshold=soft_threshold,
                   soft_screen_multiplier=soft_screen_multiplier)
    for index, proposal in enumerate(proposals):
        kind, template, skill = proposal
        if len(points) < 3:
            break
        entry = dict(kind=kind, probe_index=index)
        log["probes"].append(entry)
        try:
            expr = skill
            if template is not None:
                expr = template.bind(median(template.sources.values()))
                if skill is not None:
                    expr = compose(expr, skill)
            entry["formula"] = expr.render()
            errors = []
            for sample in points:
                log["predictions"] += 1
                errors.append(sample.y - expr.evaluate(sample.x))
            discrepancy = (max(map(abs, errors)) if template is None
                           else max(errors) - min(errors))
            entry["discrepancy"] = discrepancy
            if discrepancy <= 1e-8:
                if memory_attempts is not None:
                    ranked.append(((0, 0.0), proposal, entry))
                    entry["eligible"] = True
                    continue
                selected.append(proposal)
                log["selected"] = kind
                if noise_threshold is not None:
                    log["decision"] = "strict"
                break
            if noise_threshold is not None and template is not None:
                spread = pstdev(errors)
                entry["centered_rmse"] = spread
                if memory_attempts is not None:
                    eligible = spread <= noise_threshold
                    if soft_screen_multiplier is not None:
                        soft_spread = soft_l1_spread(errors, soft_scale)
                        entry["soft_l1_spread"] = soft_spread
                        eligible = soft_spread <= soft_threshold
                    entry["eligible"] = eligible
                    if eligible:
                        ranked.append(((1, spread), proposal, entry))
                if spread < best_spread:
                    best_spread, best_route = spread, proposal
        except ValueError as exc:
            entry["failure"] = str(exc)
            log["failures"] += 1
    if memory_attempts is not None:
        ranked.sort(key=lambda row: row[0])
        chosen = ranked[:memory_attempts]
        best_score = ranked[0][0][1] if ranked else None
        if memory_gap_ratio is not None:
            allowed_gap = memory_gap_ratio * noise_threshold
            if best_score is not None:
                chosen = [row for row in chosen if row[0][1] - best_score <= allowed_gap]
            log.update(memory_gap_ratio=memory_gap_ratio, allowed_gap=allowed_gap,
                       best_rank_score=best_score)
        selected = [proposal for _, proposal, _ in chosen]
        log.update(memory_attempts=memory_attempts, eligible_routes=len(ranked),
                   queue=[dict(probe, rank=i, match="strict" if score[0] == 0 else "noise_aware",
                               gap_from_best=score[1]-best_score)
                          for i, (score, _, probe) in enumerate(chosen, 1)])
        if chosen:
            log.update(selected=chosen[0][1][0], decision=log["queue"][0]["match"])
    elif not selected and best_route is not None and best_spread <= noise_threshold:
        selected.append(best_route)
        log.update(selected=best_route[0], decision="noise_aware",
                   selected_centered_rmse=best_spread)
    log["elapsed_ms"] = (time.monotonic() - start)*1000
    return selected, log
