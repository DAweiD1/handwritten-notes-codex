"""Run with python3 -B -m unittest discover -s tests."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import pen


class PenTests(unittest.TestCase):
    def test_bound_and_scale(self):
        for i in range(100):
            pen.motion.seed(i)
            long = pen.horizontal(0, 0, 100)
            pen.motion.seed(i)
            short = pen.horizontal(0, 0, 5)
            self.assertLess(max(abs(y) for _, y in short), max(abs(y) for _, y in long))
            self.assertTrue(
                all(abs(y) <= 0.15 for _, y in pen.horizontal(0, 0, 80, 0.15))
            )
            self.assertTrue(all(y <= 0 for _, y in pen.horizontal(0, 0, 80, roof=True)))

    def test_taper_and_pressure(self):
        pts = pen.sample([(0, 0), (10, 0), (10, 12)])
        w = list(pen.widths(pts, 0.6, 1))
        self.assertLess(w[0], w[10])
        self.assertLess(w[-1], w[-10])
        self.assertGreater(max(w), min(w))
        self.assertLess(
            pen.speed_pressure(0.4, 4, 1)[0], pen.speed_pressure(0, 4, 1)[0]
        )
        self.assertGreater(
            pen.speed_pressure(0.4, 4, 1)[1], pen.speed_pressure(0, 4, 1)[1]
        )

    def test_joins_and_determinism(self):
        path = [(1, 3), (6, 0, 9, 0, 10, 5), (10, 5), (14, 7)]
        pen.motion.seed(42)
        a = pen.ribbon(path, 0.62)
        pen.motion.seed(42)
        self.assertEqual(a, pen.ribbon(path, 0.62))
        self.assertNotEqual(a, pen.ribbon(path, 0.62))
        self.assertEqual(a.count(" m "), 1)
        self.assertTrue(a.endswith("h f"))
        self.assertEqual(pen.ribbon([(1, 2), (1, 2)], 1), "")
        profile = list(
            pen.contour_profile([("m", (0, 0)), ("l", (1, 2)), ("l", (0, 0)), ("h",)])
        )
        self.assertEqual(profile[0], profile[-1])
