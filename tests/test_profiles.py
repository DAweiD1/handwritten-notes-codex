"""Small synthetic fixtures. Private handwriting assets are never required."""

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import fitz

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import bicolor
import ink
import stroke_data


class Profiles(unittest.TestCase):
    def test_stagger_keeps_bounds(self):
        for count in (1, 2, 15, 27):
            items = [{"class": ["plain"]}] * count
            blocks = [ink.Box(ink.cw - 2, 0, 17, []) for _ in items]
            with patch.object(ink, "items", items, create=True):
                cols = list(ink.columns(blocks, [count]))
                for seed in range(20):
                    pos = bicolor.stagger(blocks, cols, items, seed)
                    self.assertEqual(pos, bicolor.stagger(blocks, cols, items, seed))
                    bottom = 0
                    for i, (x, y) in pos.items():
                        self.assertGreaterEqual(x, -1.3)
                        self.assertLessEqual(x + blocks[i].w, ink.cw + 1.3)
                        if i:
                            y += cols[0][2]
                            self.assertGreaterEqual(y, 1.84)
                        bottom += y + blocks[i].h
                    self.assertLessEqual(bottom, ink.ch + 0.001)

    def test_scale_validation(self):
        args = SimpleNamespace(
            ends=[2, 4],
            column_scales=[1, 1.1, 1.2],
            style="fusion",
            layout=None,
            palette=None,
        )
        with self.assertRaises(ValueError):
            bicolor.prepare(args, [{} for _ in range(4)])

    def test_reject_wrong_assets(self):
        with (
            tempfile.TemporaryDirectory() as folder,
            patch.dict("os.environ", {"HOLOGRAPH_REPO": folder}),
        ):
            file = Path(folder) / "data/p3/preset_neatest/gen.pkl"
            file.parent.mkdir(parents=True)
            file.write_bytes(b"not a preset")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                stroke_data.profile("neatest")

    def test_vector_colors(self):
        import os
        from glob import glob

        if not os.getenv("HANDWRITTEN_FONT") and not glob(
            "/System/Library/AssetsV2/*Font*/*/AssetData/Hanzipen.ttc"
        ):
            self.skipTest("set HANDWRITTEN_FONT for the rendering test")
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "test.json"
            source.write_text(
                '[{"type":"section","id":"L01","en":"Test","zh":"测试"},{"type":"paragraph","text":"说明"}]',
                encoding="utf8",
            )
            for mode, n in [("duo", 2), ("trio", 3)]:
                pdf = Path(folder) / (mode + ".pdf")
                subprocess.run(
                    [
                        sys.executable,
                        "-B",
                        str(ROOT / "scripts/render.py"),
                        str(source),
                        str(pdf),
                        "--style",
                        "bicolor",
                        "--palette",
                        mode,
                        "--layout",
                        "staggered",
                    ],
                    check=True,
                )
                with fitz.open(pdf) as d:
                    self.assertEqual(1, len(d))
                    colors = set(
                        re.findall(
                            rb"([0-9.]+ [0-9.]+ [0-9.]+) (?:rg|RG)\b",
                            d[0].read_contents(),
                        )
                    )
                    self.assertEqual(len(colors), n)
                    self.assertEqual(len(d.get_toc()), 1)
