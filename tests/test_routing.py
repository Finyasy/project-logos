import random
import unittest

from logos.contracts import Sample
from logos.routing import estimate_noise, select, soft_l1_spread
from logos.search import polynomial
from logos.skills import skill_templates


class NoiseAwareRoutingTests(unittest.TestCase):
    def setUp(self):
        self.library = (polynomial((1, 0, 1)), polynomial((4, 0, 1)))
        self.template, = skill_templates(self.library)
        self.affine = polynomial((1, 2))
        self.queue = [
            ("replay", None, self.library[0]),
            ("template", self.template, None),
            ("composition", self.template, self.affine),
        ]

    def test_noise_aware_selects_composition(self):
        train = tuple(Sample(i/4, (2*i/4+1)**2+3+(-1)**i*0.06) for i in range(-4, 4))
        self.assertEqual(select(train, self.queue)[0], [])
        selected, log = select(train, self.queue, noise_threshold=0.07)
        self.assertEqual(selected, [self.queue[-1]])
        self.assertEqual(log["decision"], "noise_aware")
        self.assertAlmostEqual(log["selected_centered_rmse"], 0.06)

    def test_replay_never_gets_relaxed(self):
        train = tuple(Sample(i, i*i+1+(-1)**i*0.01) for i in range(8))
        selected, _ = select(train, self.queue[:1], noise_threshold=0.07)
        self.assertEqual(selected, [])

    def test_strict_candidate_takes_precedence(self):
        train = tuple(Sample(i/100, (2*i/100+1)**2+3) for i in range(8))
        selected, log = select(train, self.queue, noise_threshold=1)
        self.assertEqual(selected, [self.queue[-1]])
        self.assertEqual(log["decision"], "strict")

    def test_estimator_cancels_quadratic_and_tracks_scale(self):
        rng = random.Random(29)
        xs = sorted(rng.uniform(-2, 2) for _ in range(64))
        errors = [rng.gauss(0, 0.1) for _ in xs]
        noisy = tuple(Sample(x, error) for x, error in zip(xs, errors))
        quadratic = tuple(Sample(x, 3*x*x+2*x+5+error) for x, error in zip(xs, errors))
        sigma, count = estimate_noise(noisy)
        self.assertEqual(count, 16)
        self.assertAlmostEqual(sigma, estimate_noise(quadratic)[0], places=12)
        self.assertAlmostEqual(2*sigma, estimate_noise(tuple(Sample(s.x, 2*s.y) for s in noisy))[0])
        self.assertGreater(sigma, 0.03)
        self.assertLess(sigma, 0.2)

    def test_insufficient_contrasts_preserve_frozen_threshold(self):
        train = tuple(Sample(i, i*i+7) for i in range(10))
        fixed, _ = select(train, self.queue, noise_threshold=0.07)
        estimated, log = select(train, self.queue, noise_multiplier=1.25)
        self.assertEqual(estimated, fixed)
        self.assertIsNone(log["noise_estimate"])
        self.assertEqual(log["noise_threshold"], 0.07)

    def test_ranked_memory_keeps_strict_order_and_cap(self):
        train = tuple(Sample(i/10, (i/10)**2+1) for i in range(-8, 8))
        first, second = self.queue[:2]
        selected, log = select(train, [second, first], noise_multiplier=2, memory_attempts=2)
        self.assertEqual(selected, [second, first])
        self.assertEqual(log["eligible_routes"], 2)
        self.assertEqual([row["match"] for row in log["queue"]], ["strict", "strict"])
        self.assertEqual([row["rank"] for row in log["queue"]], [1, 2])
        capped, _ = select(train, [second, first], noise_multiplier=2, memory_attempts=1)
        self.assertEqual(capped, [second])

    def test_ranked_memory_sorts_soft_routes_by_spread(self):
        other, = skill_templates((polynomial((1, 1, 1)), polynomial((4, 1, 1))))
        route = ("template", other, None)
        train = tuple(Sample(i/1000, (i/1000)**2+3+(-1)**i*0.02) for i in range(-8, 8))
        selected, log = select(train, [route, self.queue[1]], noise_multiplier=2,
                               memory_attempts=2)
        self.assertEqual(selected, [self.queue[1], route])
        self.assertLess(log["queue"][0]["centered_rmse"], log["queue"][1]["centered_rmse"])

    def test_adaptive_gap_can_trim_an_eligible_route(self):
        other, = skill_templates((polynomial((1, 1, 1)), polynomial((4, 1, 1))))
        rival = ("template", other, None)
        train = tuple(Sample(i/1000, (i/1000)**2+3+(-1)**i*0.02) for i in range(-8, 8))
        options = dict(noise_multiplier=2, memory_attempts=4)
        selection, tight = select(train, [rival, self.queue[1]], memory_gap_ratio=0, **options)
        broad, wide = select(train, [rival, self.queue[1]], memory_gap_ratio=1, **options)
        self.assertEqual(tight["eligible_routes"], 2)
        self.assertEqual(selection, [self.queue[1]])
        self.assertEqual(broad, [self.queue[1], rival])
        self.assertGreater(wide["queue"][1]["gap_from_best"], 0)
        self.assertLessEqual(wide["queue"][1]["gap_from_best"], wide["allowed_gap"])

    def test_adaptive_gap_preserves_strict_ties_and_hard_cap(self):
        train = tuple(Sample(i/10, (i/10)**2+1) for i in range(-8, 8))
        first, second = self.queue[:2]
        selection, log = select(train, [first, second, first], noise_multiplier=2,
                                memory_attempts=2, memory_gap_ratio=0)
        self.assertEqual(selection, [first, second])
        self.assertEqual(log["eligible_routes"], 3)
        self.assertEqual([row["gap_from_best"] for row in log["queue"]], [0, 0])
        with self.assertRaises(ValueError):
            select(train, [first], noise_multiplier=2, memory_gap_ratio=0.1)

    def test_soft_screen_changes_eligibility_without_changing_rank_score(self):
        train = tuple(Sample(i/32, (i/32)**2+3+(1 if i == 0 else 0)) for i in range(64))
        proposal = self.queue[1]
        options = dict(noise_multiplier=2, memory_attempts=4, memory_gap_ratio=0.15)
        rejected, ordinary = select(train, [proposal], **options)
        admitted, soft = select(train, [proposal], **options, soft_screen_multiplier=1)
        self.assertEqual(rejected, [])
        self.assertEqual(admitted, [proposal])
        self.assertEqual(ordinary["probes"][0]["centered_rmse"], soft["best_rank_score"])
        self.assertGreater(ordinary["probes"][0]["centered_rmse"], ordinary["noise_threshold"])
        self.assertLess(soft["probes"][0]["soft_l1_spread"], soft["soft_screen_threshold"])

    def test_soft_spread_preserves_small_signal_and_removes_offset(self):
        self.assertEqual(soft_l1_spread([7.0] * 8, 0.07), 0)
        values = [-1e-12, 1e-12]*4
        self.assertAlmostEqual(soft_l1_spread(values, 0.07)/1e-12, 1.0)
