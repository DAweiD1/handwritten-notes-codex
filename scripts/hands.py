"""Use different pen trajectories for headings, annotations and main variables."""

import functools
import math
from collections import Counter
from random import Random

import numpy as np
from stroke_data import Trajectories, profile


def normalized(strokes):
    a = np.concatenate(strokes)
    small = a.min(axis=0)
    extent = np.maximum(a.max(axis=0) - small, 1e-6)
    return [(np.array(s) - small) / extent for s in strokes]


credit = "Holograph, using MathWriting (Google, CC BY-NC-SA 4.0) · https://creativecommons.org/licenses/by-nc-sa/4.0/ · Adapted with MarkdownToHandwrite and custom math lettering for bilingual study notes."
counts = Counter()


def curve(stroke):
    # Smooth the node transitions without softening the edges of the ink.
    if len(stroke) < 3:
        return stroke
    result = [stroke[0]]
    for a, b, c in zip(stroke, stroke[1:], stroke[2:]):
        result.extend(
            (0.22 * a + 0.78 * b, 0.08 * a + 0.84 * b + 0.08 * c, 0.78 * b + 0.22 * c)
        )
    result.append(stroke[-1])
    return np.array(result)


def install(ink, seed):
    store = Trajectories()
    data = profile("neatest")
    variables = profile("neat_slant")["en"]
    math_rng = Random(420000 + seed)
    rng = Random(seed * 100 + 5)

    old = ink.draw

    @functools.lru_cache(None)
    def samples(c, role):
        if role == "variable":
            drafts = variables[c][:1] if c == "B" else variables[c]
        elif role == "en":
            drafts = data["en"][c]
        elif role == "title":
            drafts = data["cjk"].get(c, [])
        else:
            drafts = [store.load(c)]
        return [[curve(s) for s in normalized(item)] for item in drafts[:2] if item]

    def draw(x, y, w, h, c, b, col, k):
        # Maintain the formula renderer's fixed layout for fine indices.
        if k == "m" and c in "SKTFPVDNB23678" and h >= 7.02:
            r = math_rng.uniform
            parts = math_rng.choice(samples(c, "variable"))
            # Stroke hints are used only for the main variables, not indices.
            pen = min(1.09, h * 0.109) * r(0.955, 1.04)
            W = (w - 0.54 * pen) * r(0.975, 1.029)
            H = (h - 0.59 * pen) * r(0.953, 1.021)
            cx, cy = x + w * 0.5 + r(-0.07, 0.07), y + h * 0.5 + r(-0.095, 0.095)
            shear = r(0.106, 0.191)
            if c == "F":
                cx += 0.18
                shear *= 0.80
            tilt = r(-0.078, 0.032)
            for s in parts:
                pts = [
                    (
                        float(cx + (a - 0.5) * W - (t - 0.5) * H * shear),
                        float(cy + (t - 0.5) * H + (a - 0.5) * W * tilt),
                    )
                    for a, t in s
                ]
                if len(pts) > 1:
                    ink.stroke(pts, col, pen)
            counts["variable"] += 1
            return
        if k == "m" and c in ("F", "d") and h < 7.02:
            # Protect the gap around FRA superscripts and subscript commas.
            return old(x + 0.35, y, w - 0.17, h, c, b, col, k)
        if len(c) != 1 or k == "m":
            return old(x, y, w, h, c, b, col, k)
        cn = "\u4e00" <= c <= "\u9fff"
        if cn:
            role = "title" if col in (ink.blue, ink.turq) else "body"
        elif c.isascii() and c.isalpha() and c not in "ijltfqgzJQsynF":
            role = "en"
        else:
            return old(x, y, w, h, c, b, col, k)
        options = samples(c, role)
        if not options:
            return old(x, y, w, h, c, b, col, k)
        parts = rng.choice(options)
        counts[role] += 1
        r = rng.uniform
        cx = x + 0.5 * w + r(-0.06, 0.06)
        cy = y + 0.5 * h + r(-0.13, 0.13) + 0.065 * math.sin(x * 0.27 + y * 0.6)
        if cn:
            # Leave wider counters in busy characters.
            density = sum(
                np.linalg.norm(np.diff(s, axis=0), axis=1).sum() for s in parts
            )
            pen = max(0.395, min(0.67, (w + h) * 0.0325)) * max(
                0.79, min(1.08, 1.31 - 0.053 * density)
            )
            if role == "title":
                pen *= 1.10
            W = (w - 0.32) * r(0.95, 1.01)
            H = (h - 0.2) * r(0.965, 1.028)
            slant = r(-0.01, 0.046)
        else:
            tall = c.isupper() or c in "bdhkpqy"
            pen = max(0.47, min(1.03, h * (0.109 if tall else 0.162))) * (
                0.945 if b else 0.89
            )
            W = (w - 0.59 * pen) * r(0.94, 1.02)
            H = (h - 0.43 * pen) * r(0.961, 1.012)
            slant = r(0.055, 0.139)
        tilt = r(-0.06, 0.034)
        for s in parts:
            points = []
            for a, d in s:
                v = (d - 0.5) * H
                z = (a - 0.5) * W
                pt = (float(cx + z - slant * v), float(cy + v + tilt * z))
                if not points or math.dist(points[-1], pt) > 0.068:
                    points.append(pt)
            if len(points) == 1:
                points.append((points[0][0] + 0.1, points[0][1] + 0.065))
            if points:
                ink.stroke(points, col, float(pen * r(0.953, 1.04)))

    ink.draw = draw
