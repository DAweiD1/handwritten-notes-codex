"""The highlighter must not affect other strokes or consume their RNG state."""

import random
import sys
import unittest
from pathlib import Path

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import marker


class MarkerTests(unittest.TestCase):
    def test_repeatability(self):
        state = random.getstate()
        one = marker.highlight(15, 90, 10, 11, "section:1")
        self.assertEqual(one, marker.highlight(15, 90, 10, 11, "section:1"))
        self.assertNotEqual(one, marker.highlight(15, 90, 10, 11, "section:2"))
        self.assertEqual(state, random.getstate())

    def test_translucent_and_bounded(self):
        d = fitz.open()
        for i in range(6):
            p = d.new_page(width=300, height=50)
            marker.resources(d, p)
            ref = d.get_new_xref()
            d.update_object(ref, "<<>>")
            end = 45 + i * 48
            d.update_stream(
                ref,
                (
                    "q 1 0 0 -1 0 50 cm " + marker.highlight(10, end, 10, 11, i) + " Q"
                ).encode(),
            )
            p.set_contents(ref)
            strokes = p.get_drawings()
            self.assertGreater(len(strokes), 3)
            self.assertTrue(all(0 < s["fill_opacity"] < 1 for s in strokes))
            self.assertTrue(
                all(s["rect"] in fitz.Rect(7, 10, end + 5, 23) for s in strokes)
            )
