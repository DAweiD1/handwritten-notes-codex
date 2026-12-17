"""Handwritten vector outlines and formula layout. One job per process."""

import functools
import math
import os
import random
import re
from dataclasses import dataclass
from glob import glob
from pathlib import Path

import fitz
import marker
import pen as nib
from fontTools.pens.basePen import BasePen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

U = random.uniform


def configure(args, source, measured):
    global items, pdf, ft, gs, cm, cw, W, H, ch, marker_seed
    marker_seed = args.seed
    items, pdf = source, measured
    random.seed(args.seed)
    nib.motion.seed(args.seed ^ 0xD1A5)
    if args.portrait:
        W, H = H, W
    cw = (W - 2 * margin - (args.columns - 1) * gap) / args.columns
    ch = H - 2 * margin
    path = args.font or os.environ.get("HANDWRITTEN_FONT")
    if not path:
        found = sorted(
            glob("/System/Library/AssetsV2/*Font*/*/AssetData/Hanzipen.ttc")
            + glob("/System/Library/Fonts/**/Hanzipen.ttc", recursive=True)
        )
        if not found:
            raise ValueError(
                "HanziPen is unavailable. Supply a local handwriting font with --font."
            )
        path = found[0]
    regular = TTFont(path, fontNumber=args.face)
    if args.bold_font:
        bold = TTFont(args.bold_font, fontNumber=args.bold_face or 0)
    elif args.bold_face is not None:
        bold = TTFont(path, fontNumber=args.bold_face)
    elif Path(path).name.lower() == "hanzipen.ttc" and args.face == 0:
        bold = TTFont(path, fontNumber=2)
    else:
        bold = regular
    ft = [regular, bold]
    gs = [f.getGlyphSet() for f in ft]
    cm = [f.getBestCmap() for f in ft]
    glyph.cache_clear()
    edge_profile.cache_clear()
    print("Font:", path)


class P(BasePen):
    def __init__(self, g):
        super().__init__(g)
        self.cmds = []

    def _moveTo(self, p):
        self.cmds.append(("m", p))

    def _lineTo(self, p):
        self.cmds.append(("l", p))

    def _curveToOne(self, a, b, c):
        self.cmds.append(("c", a, b, c))

    def _closePath(self):
        self.cmds.append(("h",))


@functools.lru_cache(None)
def glyph(c, b=0):
    if ord(c) not in cm[b]:
        if b:
            return glyph(c, 0)
        raise ValueError(
            f"Font lacks {c!r} (U+{ord(c):04X}). Choose a font covering the input."
        )
    g = cm[b][ord(c)]
    p = P(gs[b])
    bp = BoundsPen(gs[b])
    gs[b][g].draw(p)
    gs[b][g].draw(bp)
    if not bp.bounds:
        raise ValueError(f"Empty glyph {c!r}")
    scale = 1000 / ft[b]["head"].unitsPerEm
    paths = [(k, *[(x * scale, y * scale) for x, y in points]) for k, *points in p.cmds]
    return ft[b]["hmtx"][g][0] * scale, tuple(v * scale for v in bp.bounds), paths


@functools.lru_cache(None)
def edge_profile(c, b):
    return tuple(nib.contour_profile(glyph(c, b)[2]))


W, H = 841.89, 595.28
margin = 12
gap = 11.5
cw = (W - 2 * margin - 2 * gap) / 3
ch = H - 2 * margin
black = "182135"
blue = "194ba0"
navy = "173b7d"
grey = "384359"
red = "b5492e"
turq = "136961"


def rgb(col):
    return " ".join("%.3f" % (int(col[i : i + 2], 16) / 255) for i in (0, 2, 4))


stream = ["1 J 1 j"]


def stroke(points, col, w):
    stream.append(rgb(col) + " rg " + nib.ribbon(points, w))


def dash(x, y, w, col, t, limit=1.05):
    # Reserve the same three draws as the earlier cubic for stable adjacent lettering.
    for _ in range(3):
        random.random()
    stroke(nib.horizontal(x, y, w, limit), col, t)


@dataclass
class Box:
    w: float
    top: float
    bot: float
    ops: list

    @property
    def h(self):
        return self.bot - self.top

    def put(self, x, y, sx=1, sy=1):
        return Box(
            self.w * sx,
            self.top * sy + y,
            self.bot * sy + y,
            [(x + a * sx, y + b * sy, w * sx, h * sy, k) for a, b, w, h, k in self.ops],
        )

    def draw(self, x, y):
        for a, b, w, h, k in self.ops:
            draw(x + a, y + b, w, h, *k)


def merge(*args):
    return Box(
        max(x + b.w for x, y, b in args),
        min(y + b.top for x, y, b in args),
        max(y + b.bot for x, y, b in args),
        [op for x, y, b in args for op in b.put(x, y).ops],
    )


def join(ls, g=0):
    x = 0
    parts = []
    for b in ls:
        parts.append((x, 0, b))
        x += b.w + g
    return merge(*parts)


def space(w):
    return Box(w, 0, 0, [])


def draw(x, y, w, h, c, b, col, kind):
    if c == "1":
        a = U(0.57, 0.69)
        pen = max(0.395, h * (0.114 if not b else 0.152))
        stroke(
            [
                (x + 0.04 * w, y + 0.285 * h),
                (x + w * a, y + 0.03 * h),
                (x + 0.46 * w, y + 0.94 * h),
            ],
            col,
            pen,
        )
        stroke(
            [(x + 0.02 * w, y + h * 0.951), (x + 0.95 * w, y + h * 0.93)],
            col,
            pen * 0.88,
        )
        return
    if c == "t" and kind == "m":
        pen = max(0.385, h * 0.107)
        a = U(0.56, 0.72)
        stroke(
            [
                (x + a * w, y + 0.03 * h),
                (
                    x + 0.40 * w,
                    y + 0.36 * h,
                    x - w * 0.06,
                    y + 1.20 * h,
                    x + w * 0.89,
                    y + h * 0.856,
                ),
            ],
            col,
            pen,
        )
        stroke(
            [(x + 0.065 * w, y + h * 0.402), (x + w * 0.956, y + h * 0.347)],
            col,
            pen * 0.87,
        )
        return
    if c == "radical":
        a = min(w * 0.57, 8.4, h * 0.74)
        stroke(
            [
                (x, y + 0.51 * h),
                (x + a * 0.19, y + 0.45 * h),
                (x + a * 0.45, y + h),
                (x + a, y),
                *nib.horizontal(x + a, y, w - a, 0.88, roof=True)[1:],
            ],
            col,
            0.56,
        )
        return
    if c == "integral":
        stroke(
            [
                (x + w, y + 0.07 * h),
                (
                    x + w * 0.42,
                    y - h * 0.25,
                    x + 0.64 * w,
                    y + 1.25 * h,
                    x,
                    y + h * 0.93,
                ),
            ],
            col,
            0.72,
        )
        return
    if c == "bar":
        dash(x, y, w, col, U(0.49, 0.60), b if b else 1.05)
        return
    if c in "⟹⟺":
        shaft = nib.horizontal(x + 1, y, w - 2, min(0.44, h * 0.08))
        for dy in [0.38, 0.62]:
            for _ in range(3):
                random.random()
            stroke([(u, v + dy * h) for u, v in shaft], col, 0.57)
        for u, sg in [(x + w, -1)] if c == "⟹" else [(x + w, -1), (x, 1)]:
            stroke(
                [(u + sg * 3.7, y), (u, y + 0.49 * h), (u + sg * 3.9, y + h)], col, 0.65
            )
        return
    if c == "{":
        stroke(
            [
                (x + w, y),
                (x + w * 0.13, y, x + w * 0.9, y + h * 0.45, x, y + h * 0.50),
                (x + w * 0.88, y + h * 0.55, x + w * 0.05, y + h, x + w, y + h),
            ],
            col,
            0.72,
        )
        return
    if c in "()" and kind == "m":
        a = x + w if c == "(" else x
        d = -1 if c == "(" else 1
        stroke(
            [
                (a, y),
                (
                    a + d * w * 1.25,
                    y + h * 0.23,
                    a + d * w * 1.34,
                    y + h * 0.73,
                    a + d * w * 0.93 * 0.06,
                    y + h,
                ),
            ],
            col,
            min(0.77, 0.23 + h * 0.036),
        )
        return
    if c == "^":
        stroke([(x, y + h), (x + w * 0.47, y), (x + w, y + h * 0.92)], col, 0.63)
        return
    if c == "∗":
        for a in [0, math.pi / 3, math.pi * 2 / 3]:
            u, v = 0.5 * math.cos(a), 0.5 * math.sin(a)
            stroke(
                [
                    (x + w * (0.5 - u), y + h * (0.5 - v)),
                    (x + w * (0.5 + u), y + h * (0.5 + v)),
                ],
                col,
                0.44,
            )
        return
    _, (l, bt, r, tp), cmds = glyph(c, b)
    tilt = U(-0.044, 0.045)
    slant = U(-0.035, 0.055) + (0.115 if kind == "m" and c.isalpha() else 0.028)
    cx = x + w / 2 + U(-0.07, 0.07)
    cy = y + h / 2 + U(-0.123, 0.123) + 0.122 * math.sin(x * 0.103 + y * 0.19)
    sx = w / (r - l) * U(0.96, 1.03)
    sy = h / (tp - bt) * U(0.957, 1.036)
    phase = U(0, 6.28)
    alpha = U(0.025, 0.085)
    beta = U(0.027, 0.067)

    edges = iter(edge_profile(c, b))
    # Thin additional edge variation; keep small counters and indices open.
    gain = min(0.049, 0.0058 * h, 0.008 * w)

    def pt(p):
        nx, ny, travel, slowing = next(edges)
        load = gain * (0.94 * slowing + 0.63 * math.sin(travel + phase))
        a = (p[0] - (l + r) * 0.5) * sx + nx * load
        d = ((bt + tp) * 0.5 - p[1]) * sy - ny * load
        return "%.3f %.3f " % (
            cx + a - (tilt + slant) * d + alpha * math.sin(phase + d * 0.86 + a * 0.3),
            cy + d + tilt * a + beta * math.sin(phase + a * 0.95 - d * 0.25),
        )

    thick = U(0.022, 0.065) if not b else U(0, 0.025)
    if kind == "m":
        thick = U(0.047, 0.103)
    ink = rgb(col)
    stream.append(
        ink
        + " rg "
        + ink
        + " RG %.3f w " % thick
        + "".join("".join(map(pt, pts)) + k + " " for k, *pts in cmds)
        + "B"
    )


def txt(s, sz, col=black, b=0, wx=1):
    x = 0
    op = []
    for c in s:
        if c.isspace():
            x += sz * 0.29
            continue
        aw, (l, bt, r, tp), _ = glyph(c, b)
        off = 0
        sy = sz / 1000
        hy = 1
        if c in "（）：；、，。":
            off = 70 - l
            aw = r - l + 160
            if c in "（）":
                hy = 0.89
            if c in "：；":
                aw += 120
        if c in "、，。":
            aw += 80
        op.append(
            (
                x + (l + off) * sy * wx,
                (-tp * hy - (1 - hy) * 320) * sy,
                (r - l) * sy * wx,
                (tp - bt) * sy * hy,
                (c, b, col, "t"),
            )
        )
        x += sy * aw * wx
    return Box(
        x, min([a[1] for a in op] + [0]), max([a[1] + a[3] for a in op] + [0]), op
    )


def eq(m, f, col=black):
    p = pdf[int(m["idx"])]
    ops = []
    for sp in p.get_texttrace():
        for code, gid, (x, y), rect in sp["chars"]:
            c = chr(code)
            if c.isspace():
                continue
            z = sp["size"]
            adv = rect[2] - x
            mid = x + adv / 2
            if c == "∫":
                h = z * (2.14 if "Size2" in sp["font"] else 1.16)
                w = adv * 0.9
                t = y - z * 0.245 - h / 2
                c = "integral"
            elif c in "({)[ ]⟹⟺^∑∗":
                if c in "()":
                    h = 0.96 * z
                    w = 0.53 * adv
                    if "Size" in sp["font"]:
                        h = {"1": 1.08, "2": 1.53, "3": 2.11, "4": 2.75}[
                            sp["font"].split("Size")[1][0]
                        ] * z
                elif c in "[]":
                    h = 0.95 * z
                    w = 0.64 * adv
                elif c == "{":
                    w = 0.73 * adv
                    h = 2.67 * z
                elif c == "∑":
                    w = 0.78 * adv
                    h = 1.12 * z
                elif c == "∗":
                    w = 0.82 * adv
                    h = 0.44 * z
                elif c == "^":
                    w = adv * 0.87
                    h = 0.215 * z
                else:
                    w = 0.94 * adv
                    h = 0.54 * z
                t = y - z * 0.255 - h / 2
                if c == "^":
                    t = y - z * 0.75
            else:
                aw, (l, bt, r, tp), _ = glyph(c)
                w = min(adv * 0.90, (r - l) * z * 0.00113)
                h = (tp - bt) * z * 0.000949
                t = y - tp * z * 0.000949
                if c in "=+−<>×≈≤":
                    w = 0.8 * adv
                    h = min(h, z * 0.54)
                    t = y - z * 0.245 - h / 2
                if c in "πΠμλαβε":
                    w = adv * 0.85
                if c in "πμαεr":
                    h *= 1.08
                    t -= 0.036 * z
                if c == ",":
                    w = 0.63 * adv
            if 26 < z < 30 and 103 < y < 112:
                t += 1.65
            if z < 22 and y > 85:
                t += 1.18
            if c == "t":
                w = adv * 0.86
            if c == "1":
                w = adv * 0.69
            if c == "∑":
                w = adv * 0.69
                h = 0.99 * z
                t = y - z * 0.255 - h / 2
            ops.append((mid - w / 2, t, w, h, (c, 0, col, "m")))
    clip = p.rect
    for d in p.get_drawings(extended=True):
        if d["type"] == "clip":
            clip = d["scissor"]
            continue
        if "rect" not in d:
            continue
        x, y, r, b = d["rect"]
        if b - y <= 3:
            ops.append((x - 0.8, (y + b) / 2, r - x + 1.6, 1, ("bar", 0, col, "m")))
        elif (
            r > p.rect.width and r"\sqrt" in m["data-tex"] and clip.width < p.rect.width
        ):
            ops.append((x, y, clip.x1 - x, b - y, ("radical", 0, col, "m")))
        else:
            raise ValueError(
                "Unsupported vector decoration. Split or simplify the TeX layout without changing the math."
            )
    if not ops:
        raise ValueError("Empty expression")
    if any(x < 0 or y < 0 or x + w > 1500 or y + h > 180 for x, y, w, h, k in ops):
        raise ValueError("Expression exceeds measurement page")
    l = min(a[0] for a in ops)
    r = max(a[0] + a[2] for a in ops)
    top = min(a[1] for a in ops)
    bottom = max(a[1] + a[3] for a in ops)
    scale = f / 40
    # Measure local room above and below each rule in the 40 pt source.
    for i, (x, y, w, h, k) in enumerate(ops):
        if k[0] != "bar":
            continue
        clearance = min(
            (
                max(0, ty - y, y - ty - th) * scale
                for tx, ty, tw, th, tk in ops
                if tk[0] not in ("bar", "radical") and tx < x + w and tx + tw > x
            ),
            default=2.0,
        )
        limit = min(1.05, max(0.045, clearance - 0.74))
        ops[i] = (x, y, w, h, ("bar", limit, col, "m"))
    return Box(
        r - l,
        top - 100.5,
        bottom - 100.5,
        [(x - l, y - 100.5, w, h, k) for x, y, w, h, k in ops],
    ).put(0, 0, scale, scale)


def rich(t, f, col, width, token_pattern=r"[a-zA-Z0-9]+|."):
    tokens = []
    for n in t.children:
        if getattr(n, "name", None) == "span":
            tokens.append((None, eq(n, f * 1.03, col)))
            continue
        bold = getattr(n, "name", None) == "b"
        s = n.get_text() if bold else str(n)
        for v in re.findall(token_pattern, s):
            tokens.append((v, txt(v, f, navy if bold else col, int(bold), 0.975)))

    def assemble(arr):
        a = []
        for v, b in arr:
            if v is None:
                if a and a[-1].w > f * 0.35:
                    a.append(space(1.5))
                a.extend([b, space(1)])
            else:
                a.append(b)
        return join(a)

    lines = []
    part = []
    size = 0
    for v, b in tokens:
        if v == " " and not part:
            continue
        w = b.w + (2.5 if v is None else 0)
        if size + w > width and part:
            back = []
            if len(part) > 1 and (
                (v or " ") in "、：；，。）/+≈−=" or (part[-1][0] or " ") in "（+≈−="
            ):
                while len(part) > 1 and (part[-1][0] == " " or not back):
                    back.insert(0, part.pop())
            lines.append(assemble(part))
            part = back
            size = sum(bx.w for _, bx in back)
        part.append((v, b))
        size += w
    if part:
        lines.append(assemble(part))
    if not lines:
        raise ValueError("Empty text block")
    return stack([(0, l) for l in lines], 0.95)


def stack(ls, g):
    y = 0
    arr = []
    for x, b in ls:
        arr.append((x, y - b.top, b))
        y += b.h + g
    return merge(*arr)


def centered(*ls):
    return merge(*[(x, -(b.top + b.bot) / 2, b) for x, b in ls])


def scaleX(b, f):
    return b.put(0, 0, f, 1)


def label(it):
    a = txt(it.select_one(".en-title").text, 9.55, blue, 1, 0.955)
    b = txt(it.select_one(".zh-paren").text, 8.68, blue, 0, 0.953)
    ls = [a, space(0.68), b]
    if it.select_one(".tag"):
        ls.extend([space(3.5), txt(it.select_one(".tag").text, 7.45, red, 0)])
    result = join(ls)
    if result.w > cw * 1.23:
        raise ValueError(
            "Title too long. Use a wider column or shorten with permission."
        )
    return scaleX(result, min(1, (cw - 1) / result.w))


def block(i):
    it = items[i]
    if "lec" in it["class"]:
        en = it.select_one(".lec-en").text
        zh = "".join(str(n) for n in it.children if not n.name).strip()
        h = join(
            [
                txt(it.select_one(".lecid").text, 11.4, black, 1),
                space(5),
                txt(en, 11.15, black, 1),
                space(0.65),
                txt("（" + zh + "）" if zh and en else zh, 9.95, black, 1),
            ]
        )
        if not h.w or h.w > cw * 1.35:
            raise ValueError("Section heading too long")
        return scaleX(h, min(1, (cw - 6) / h.w))
    if "plain" in it["class"] or "trap" in it["class"]:
        return rich(it, 9.0, black, cw - 6)
    if "concl" in it["class"]:
        return rich(it, 9.0, black, cw - 6)
    lab = label(it)
    fx = eq(it.select_one(".math"), 10.1)
    note = it.select_one(".note")
    n = rich(note, float(it.get("note_size", 8.54)), grey, cw - 10) if note else None
    if fx.w > 1.25 * (cw - 7):
        raise ValueError("Formula too wide. Use fewer columns or split at a relation.")
    if fx.w > cw - 7:
        fx = scaleX(fx, (cw - 7) / fx.w)
    if (
        lab.w + fx.w + 7 <= cw * 1.06
        and not it.get("stack")
        and (cw - lab.w - 7) > 0.82 * fx.w
    ):
        if lab.w + fx.w + 7 > cw:
            fx = scaleX(fx, (cw - lab.w - 7) / fx.w)
        if n and fx.h > 19 and max(n.w + 4, lab.w) + fx.w + 8 <= cw:
            lt = stack([(0, lab), (3, n)], 2.4)
            x = (cw + lt.w - fx.w) * 0.5
            if cw > 400:
                x = max(lt.w + 7, min(141, x))
            return centered((0, lt), (x, fx))
        row = centered(
            (0, lab),
            (max(lab.w + 6.7, min(141, cw * 0.54, (cw + lab.w - fx.w) * 0.5)), fx),
        )
        if n:
            return stack([(0, row), (6, n)], 1.65)
        return row
    if n and lab.w + n.w + 9 < cw:
        row = centered((0, lab), (cw - n.w - 1, n))
        n = None
    else:
        row = lab
    lines = [(0, row), ((cw - fx.w) / 2, fx)]
    if n:
        lines.append((6, n))
    return stack(lines, 2.05)


def extra(i):
    return (
        3 if "lec" in items[i]["class"] else 0.35 if "concl" in items[i]["class"] else 0
    )


def columns(blocks, ends):
    # Explicit cuts count source blocks, never split titles from equations.
    n = len(blocks)
    if ends:
        if ends[-1] != n:
            ends.append(n)
        cuts = [0] + ends
        if cuts != sorted(set(cuts)) or cuts[-1] != n:
            raise ValueError("Invalid column ends")
    else:
        cuts = [0]
        while cuts[-1] < n:
            a = b = cuts[-1]
            used = 0
            while b < n and used + blocks[b].h + extra(b) <= ch:
                used += blocks[b].h + extra(b) + 3
                b += 1
            if b < n and b > a and "lec" in items[b - 1]["class"]:
                b -= 1
            if b <= a:
                raise ValueError(f"Block {a + 1} too tall for one column")
            cuts.append(b)
    for a, b in zip(cuts, cuts[1:]):
        free = ch - sum(blocks[i].h + extra(i) for i in range(a, b))
        if free < 2 * (b - a - 1):
            raise ValueError(f"Column {a + 1}–{b} is too crowded")
        yield a, b, min(6, round(free / max(1, b - a - 1), 2))


def page(d, cols, blocks, footer=None, offsets=None):
    stream.clear()
    stream.append("1 J 1 j")
    titles = []
    for j, (a, b, g) in enumerate(cols):
        x = margin + j * (cw + gap)
        y = margin
        for i in range(a, b):
            bx = blocks[i]
            it = items[i]
            dx = U(-0.3, 0.55)
            if offsets is not None:
                dx, dy = offsets[i]
                y += dy
            if "lec" in it["class"]:
                y += 1.3
                dx = 2 if offsets is None else dx
                start = x if offsets is None else x + dx - 2
                stream.append(
                    marker.highlight(
                        start - 0.6,
                        start + bx.w + 4,
                        y,
                        bx.h,
                        f"{marker_seed}:heading:{i}",
                    )
                )
            if "concl" in it["class"]:
                origin = x if offsets is None else x + dx
                dx = 5 + origin - x
                stroke(
                    [
                        (origin + 2.6, y + 0.5),
                        (origin + 0.5, y + 0.65),
                        (origin + U(-0.42, 0.43), y + bx.h * 0.61),
                        (origin + 0.18, y + bx.h - 0.28),
                        (origin + 2.5, y + bx.h - 0.52),
                    ],
                    blue,
                    0.79,
                )
            if it.has_attr("data-eq"):
                lb = label(it)
                letters = [o for o in bx.ops if o[4][2] == blue]
                if not letters:
                    raise ValueError(f"Missing title at block {i + 1}")
                baseline = y - bx.top + letters[0][1] - lb.ops[0][1]
                if not all(
                    abs((v[1] - u[1]) - (letters[0][1] - lb.ops[0][1])) < 0.001
                    for v, u in zip(letters, lb.ops)
                ):
                    raise ValueError("Title baseline moved")
                for sel, fn in [(".en-title", "helv"), (".zh-paren", "china-s")]:
                    text = it.select_one(sel).text
                    if not text:
                        continue
                    if not text.isascii():
                        fn = "china-s"
                    n = len("".join(text.split()))
                    if "".join(o[4][0] for o in letters[:n]) != "".join(text.split()):
                        raise ValueError(f"Title mismatch at block {i + 1}")
                    x1 = letters[0][0] + x + dx
                    x2 = letters[n - 1][0] + letters[n - 1][2] + x + dx
                    titles.append((x1, baseline, text, fn, x2 - x1))
                    letters = letters[n:]
            bx.draw(x + dx, y - bx.top)
            y += bx.h + g + extra(i) - (1.3 if "lec" in it["class"] else 0)
    if footer is not None:
        footer(len(d) + 1)
    p = d.new_page(width=W, height=H)
    if any("/HLBody gs" in op for op in stream):
        marker.resources(d, p)
    ref = d.get_new_xref()
    d.update_object(ref, "<<>>")
    d.update_stream(
        ref, ("q 1 0 0 -1 0 %.3f cm " % H + "\n".join(stream) + " Q").encode()
    )
    p.set_contents(ref)
    sh = p.new_shape()
    for x, y, word, fn, w in titles:
        pt = 8.65
        pos = fitz.Point(x, y)
        width = fitz.get_text_length(word, fontname=fn, fontsize=pt)
        sh.insert_text(
            pos,
            word,
            fontname=fn,
            fontsize=pt,
            render_mode=3,
            morph=(pos, fitz.Matrix(w / width, 1)),
        )
    sh.commit()


def render(args, source, measured):
    configure(args, source, measured)
    blocks = []
    for i, item in enumerate(items):
        try:
            bx = block(i)
            if not bx.ops or bx.w > cw + 0.1:
                raise ValueError("Empty or too wide for this column")
            blocks.append(bx)
        except (ValueError, KeyError, IndexError) as exc:
            raise ValueError(f"Block {i + 1}: {exc}") from exc
    cols = list(columns(blocks, args.ends))
    d = fitz.open()
    for start in range(0, len(cols), args.columns):
        page(d, cols[start : start + args.columns], blocks)
    d.set_metadata(
        {"title": args.input.stem, "creator": "handwritten-notes-codex " + args.version}
    )
    print(
        f"{len(items)} blocks, {sum(it.has_attr('data-eq') for it in items)} formula titles, {len(d)} pages. Column ends:",
        [b for a, b, g in cols],
    )
    return d
