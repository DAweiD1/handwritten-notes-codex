"""Formula-only cursive pen for the bicolor revision. Coordinates in a 10-unit box."""

import math
from random import Random

import ink
import lettering

# Separate writing skeletons. A slash separates pen lifts and a repeated key
# introduces another form of the same symbol.
art = """S 8,2.6 11,-1.1,4.2,-.5,1.6,1.9 -1,4.4,10.7,5.1,9.1,7.7 7.3,10.6,-1.5,10.9,.3,8.5 .8,7.8,2.1,7.7,3.3,7.8
S 8.8,2.1 11.9,-1.2,.4,.2,1,2.7 1.5,4.4,9.4,5.4,9,7.2 8.5,10.1,-1.2,11.4,.6,8.1 1.2,7.4,2.5,7.5,3.8,7.8
T .1,1.8 .3,-.1,6.6,1.2,10,0/5.2,.9 5.8,3,3.1,9.2,4.9,9.8 5.5,10,6,9.7,6.7,9.2
T .2,1.1 3.2,.1,7.5,1.4,10,.1/5.7,.6 6.1,2.6,3.9,7.3,4.4,9.7 4.7,10.3,5.5,10,6.7,9.5
F 1.7,1 2.9,3,-.4,10.8,.5,9.8 1.5,8.9,1.4,8,1.7,7.6/.1,1.4 1.4,-.1,6.6,1.4,10,0/.1,5.8 2,4.6,5.7,5.5,7.6,4.5
K 1,.3 2.5,2.1,.1,8.6,.8,10/9.3,.1 7,2,3.2,5.3,1.9,5.1 .6,5,2.4,4.2,3.6,5 5.2,5.9,7.2,10.5,10,9.5
P 1.4,1.9 2.5,4.1,.1,8.2,1,10/.1,2.4 -.5,.6,9.7,-1.9,9.4,2 9.2,4.4,4.6,6,1.6,5.8
C 7,2.9 12.8,-1.8,4,-.4,1.4,4.3 -1.9,10.4,3,11.6,10,7.4
C 8,2.6 11.2,-.3,8.8,-.4,6,.8 .3,3.2,-3.8,12.1,5,9.3 6.9,8.7,8.4,8,9.9,7
N 0,9.9 1.7,6.3,.6,1.3,1.4,.4 1.8,-.3,6.7,9.7,8.3,9.5 8.9,9.4,8.1,1.9,10,.1
V .2,1 .6,-.9,1.6,.4,2.1,2.6 3.3,6.9,4,10.1,4.4,9.9 4.8,9.7,8.6,1.4,9.8,.1
B 1.4,1.3 1.9,3.4,-.4,9.2,.5,9.8/.1,1.9 6,-1.8,14.5,.4,3.9,4.6 .5,5.7,4.1,4.3,6.7,4.6 15.3,5.7,3.8,11.7,1.5,9
E 9.9,.1 6.1,.9,2.9,.1,.7,1.2 1.9,3.2,.6,6.9,.4,9.6 3.5,10.2,6.6,9.1,10,8.8/.5,5.6 2.2,4.6,6.2,5.4,8.2,4.5
D 1.3,1.3 2.4,3.1,-.4,9.4,.6,9.8/.1,1.1 3.3,-1.4,11.9,1.7,9,6.1 7.2,8.8,2.9,10.1,.6,9.4
R 1.4,1.5 2.1,3.4,.1,7.7,.5,10/.1,2 7,-2.6,15.6,1.9,2.2,5.3 3.4,4.7,6.9,10.5,10,9.6
A 0,10 1.8,7.8,4.6,.1,5.7,.2 6.9,.3,7.4,9.9,10,9.3/.8,6.9 4.7,5.7,7.3,5.8,9.5,5.4
d 7.1,5.2 4.8,2.6,-1,6.5,.6,9.1 2.3,11.1,6.9,7.8,8.5,1.9 9.7,-1.9,7.6,.9,7.3,5.3 7.1,8.7,7.4,10.4,10,8.9
d 7.4,5.2 5.5,2.9,-1,6.6,.6,9.2 2.4,11.2,7.5,7,8.8,.1 7.7,4.5,5.9,11.8,10,8.6
t 6.3,0 4.5,2.8,-1.7,13.3,10,8/.2,4 2.7,3.2,7.3,3.7,9.3,3
t 5.9,.1 3.3,4.4,-.4,13.1,9.9,8.2/.2,3.7 3.6,4,7.9,2.9,9.3,3.1
r 0,3.3 1.8,-3.5,2.9,4,1.4,9.5 2.7,4.5,6.2,-1.6,9.7,2.1
r .2,2.2 3,-2.4,1.7,6.4,1.8,9.6 2.9,6.2,6,-2.5,9.8,2.2
e .1,6.6 3.8,5.2,9.4,2.2,7.1,.6 4.6,-1.2,-1.1,4.3,1.1,8 2.6,10.4,6.2,9.8,10,6.7
l .6,6.6 4.7,4.9,11.1,.1,6.4,.1 1.3,.2,-2.4,12.1,10,8.8
n .1,2.1 3.2,-2.6,1.3,7.1,1.1,9.7 2,6.8,6.7,-1.6,7.9,1.4 8.8,3.9,5.5,12.4,10,8
u .5,1.1 -.1,5.2,-.3,16.9,7.9,.4 6.8,5.8,7.2,12.7,10,7.7
a 7.5,2.7 6,-2.3,-.6,2.1,.5,8 1.4,12.6,6.8,7.3,7.9,.9 7.4,4.3,6.5,12.8,10,7.6
x 0,1.7 4.1,-2.1,4.9,12,10,8.5/9.9,.1 6.8,1.1,3.2,9.4,0,9.8
i 1,4.3 5.6,3,-.4,11.6,9.2,8.8/5,.6 6,0
0 7.1,1.8 5.6,-2.9,-.4,2.6,.7,7.6 2,12.9,10.2,8.2,9,2.2 8.4,-.2,6,.1,4.7,1.5
0 6.7,.9 3.6,-1.9,-1.9,6.1,1.9,9.1 5.8,12.1,11.4,4.2,8,.9 7.1,0,5.3,.4,4.3,1.9
1 .1,3.7 3.4,2.8,6.1,.5,7,.3 7.6,.1,5.4,8,6.3,9.9
2 .3,3 1.9,-1.2,10.7,-1.2,8.1,3.1 6.2,6.3,-.3,9.3,.3,9.6 1,10,3.2,8,5.5,8.7 7,9.1,8.8,9.6,10,8.4
3 .1,1.9 5.8,-1.6,13.7,.4,3.7,4.8 11.2,2.3,12.4,10.6,3.4,9.6 1.7,9.4,1.1,8.8,.5,8
7 0,1.7 2.4,.4,8.6,.6,10,0 8.6,1.6,4.2,8,4.4,9.9/1.8,5.9 8,5.1
σ 8.9,.5 5.4,2.1,.4,-.9,.6,6.3 .9,12.8,9.8,9.5,6.8,4.3 6.3,3.3,4.8,2,3.2,1.4
τ .1,3.5 1.4,.8,6,1.6,10,.3/5.6,1.7 3.2,6.5,2.6,12.3,9.3,8.3
Δ .4,9.7 1.9,6.7,4.7,.1,5.4,.3 6.2,.4,7.2,6.7,9.8,9.2 6.9,8.8,2.2,10.3,.1,9.6
Γ .7,10 1.7,6.1,1.3,3.4,.9,1.1 3.5,.2,7.2,1.2,10,.1
Π 1.7,1.2 2.2,4.6,1.3,8.7,1.1,9.9/8.4,.8 8,3.3,7.1,9,9.1,9.8/.1,1.4 3.1,.4,7.8,.9,10,.2
∂ 1.6,1.5 8.5,-3.3,12.4,5.6,6.1,9.1 .5,12.2,-2.4,5.9,3.6,4.2 6.1,3.5,8,4.7,8.4,6
∑ 9.8,.1 6,1,1.2,.1,.6,.8 1.2,2,4,4,6.1,5 4.9,6.1,.3,8.7,.2,9.8 3.6,9.5,7.2,9.8,10,8.9
π .2,3.8 1.4,.6,7.1,1.9,10,.1/3.7,1.8 3.1,5.7,2.4,8.6,.8,9.7/7.3,1.1 6,7.8,6.5,11.8,10,8.1"""
forms = {}
for line in art.splitlines():
    symbol, desc = line.split(" ", 1)
    forms.setdefault(symbol, []).append(
        [
            [tuple(map(float, p.split(","))) for p in seq.split()]
            for seq in desc.split("/")
        ]
    )
forms["∏"] = forms["Π"]


def install(seed):
    fallback = ink.draw
    rng = Random(seed * 100 + 4)
    u = rng.uniform

    def draw(x, y, w, h, c, b, col, kind):
        if kind != "m":
            return fallback(x, y, w, h, c, b, col, kind)

        def stroke(pts, pen):
            ink.stroke(pts, col, pen)

        # Short mathematical operators are independent of the text glyphs.
        if c in ("=", "−", "+", "ˉ"):
            scale = min(1.12, max(0.68, w / 7))
            pen = u(0.73, 0.85) * scale
            dy = u(-0.10, -0.03) * w
            for i in range(2 if c == "=" else 1):
                a = x + w * (u(0.06, 0.13) if i == 0 and c == "=" else u(0.01, 0.07))
                z = x + w * (u(0.87, 0.96) if i == 0 and c == "=" else u(0.94, 1.01))
                m = y + h * (0.5 if c != "=" else (0.16 if i == 0 else 0.90))
                stroke(
                    [
                        (a, m - dy * 0.5),
                        (
                            a + 0.29 * w,
                            m + u(-0.2, 0.04),
                            z - 0.24 * w,
                            m + u(-0.15, 0.16),
                            z + 0.01,
                            m + dy * u(0.32, 0.65),
                        ),
                    ],
                    pen * u(0.92, 1.06),
                )
            if c == "+":
                stroke(
                    [
                        (x + w * 0.58, y + 0.04 * h),
                        (
                            x + w * 0.56,
                            y + h * 0.45,
                            x + 0.43 * w,
                            y + 0.77 * h,
                            x + 0.46 * w,
                            y + h,
                        ),
                    ],
                    pen * 1.04,
                )
            return
        if c in ("×", "/", "∣", "′", ","):
            pen = max(0.42, min(0.8, h * 0.045 + 0.48, w * 0.23 + 0.35))
            if c == "×":
                stroke(
                    [
                        (x + 0.17 * w, y + 0.08 * h),
                        (
                            x + 0.4 * w,
                            y + 0.37 * h,
                            x + 0.52 * w,
                            y + 0.68 * h,
                            x + 0.82 * w,
                            y + 0.95 * h,
                        ),
                    ],
                    pen,
                )
                stroke(
                    [
                        (x + 0.83 * w, y + 0.01 * h),
                        (
                            x + 0.59 * w,
                            y + 0.38 * h,
                            x + 0.44 * w,
                            y + 0.77 * h,
                            x + 0.14 * w,
                            y + 0.97 * h,
                        ),
                    ],
                    pen * 0.9,
                )
            elif c == "∣":
                stroke(
                    [
                        (x + 0.99 * w, y),
                        (
                            x + 0.91 * w,
                            y + 0.29 * h,
                            x + 0.15 * w,
                            y + 0.6 * h,
                            x,
                            y + h,
                        ),
                    ],
                    pen,
                )
            elif c == ",":
                stroke(
                    [
                        (x + 0.63 * w, y + 0.11 * h),
                        (
                            x + 0.95 * w,
                            y + 0.15 * h,
                            x + 0.69 * w,
                            y + 0.52 * h,
                            x + 0.08 * w,
                            y + 0.93 * h,
                        ),
                    ],
                    pen * 1.18,
                )
            else:
                stroke(
                    [
                        (x + 0.94 * w, y),
                        (
                            x + 0.65 * w,
                            y + 0.24 * h,
                            x + 0.27 * w,
                            y + 0.71 * h,
                            x + 0.02 * w,
                            y + h,
                        ),
                    ],
                    pen,
                )
            return
        if c in ("(", ")", "[", "]"):
            left = c in "(["
            a = x + w if left else x
            k = -w if left else w
            pen = min(0.82, 0.30 + h * 0.043) * u(0.88, 1.06)
            offset = min(h * 0.058, w * 0.31)
            if c in "()":
                stroke(
                    [
                        (a + offset, y + u(0, 0.035) * h),
                        (
                            a + k * u(1.17, 1.42) + offset,
                            y + h * u(0.16, 0.28),
                            a + k * u(1.2, 1.4) - offset,
                            y + h * u(0.68, 0.84),
                            a - offset,
                            y + h * 0.985,
                        ),
                    ],
                    pen,
                )
            else:
                stroke(
                    [
                        (a + offset, y),
                        (a + 0.91 * k + offset, y + 0.03 * h),
                        (
                            a + 1.05 * k,
                            y + 0.46 * h,
                            a + k,
                            y + 0.82 * h,
                            a + 0.96 * k - offset,
                            y + h,
                        ),
                        (a - offset, y + 0.98 * h),
                    ],
                    pen,
                )
            return
        if c == "bar":
            # The local gap is supplied by the math layout pass.
            cap = min(b or 1.05, 0.12 + 0.036 * w)
            end = u(-0.85, -0.33) * cap
            bow = rng.choice((1, -1)) * cap * u(0.58, 0.9)
            start = y - 0.48 * end
            points = [
                (
                    x + w * t,
                    start
                    + end * t
                    + bow * 4 * t * (1 - t) * (0.85 + 0.13 * math.sin(8 * t + 1)),
                )
                for t in (i / 32 for i in range(33))
            ]
            stroke(
                points,
                (0.56 if cap < 0.1 else min(0.82, 0.52 + 0.011 * w)) * u(0.94, 1.05),
            )
            return
        if c == "radical":
            a = min(w * 0.55, h * 0.7, 8.2)
            t = w - a
            lift = min(0.48, 0.017 * t)
            y += 0.38
            h -= 0.38
            stroke(
                [
                    (x, y + 0.57 * h),
                    (
                        x + 0.13 * a,
                        y + 0.48 * h,
                        x + 0.22 * a,
                        y + 0.47 * h,
                        x + 0.26 * a,
                        y + 0.54 * h,
                    ),
                    (
                        x + 0.35 * a,
                        y + 0.64 * h,
                        x + 0.42 * a,
                        y + 0.93 * h,
                        x + 0.48 * a,
                        y + 0.97 * h,
                    ),
                    (
                        x + 0.6 * a,
                        y + 0.8 * h,
                        x + 0.84 * a,
                        y + 0.12 * h,
                        x + a,
                        y + 0.02 * h,
                    ),
                    (
                        x + a + 0.31 * t,
                        y - lift * 1.15,
                        x + a + 0.92 * t,
                        y + 0.18 * lift,
                        x + w,
                        y - 0.44 * lift,
                    ),
                ],
                min(0.78, 0.44 + 0.027 * h),
            )
            return
        if c not in forms and c not in lettering.paths:
            return fallback(x, y, w, h, c, b, col, kind)
        seqs = rng.choice(forms[c]) if c in forms else lettering.paths[c]
        high = c.isupper() or c.isdigit() or c in "ijlftbdhkgpqyδλμ∂∏∑"
        small = h < 6.9 if high else h < 4.45
        if c == "I":
            w = max(w, 0.39 * h)
        if c == "0":
            w = max(w, 0.58 * h)
        sw = max(0.445, min(1.10, h * (0.108 if high else 0.17))) * u(0.94, 1.07)
        if c in "ilj1dt":
            sw *= 0.91
        if small:
            sw = max(0.41, sw * 0.93)
        if c in "dnrl":
            sw *= 0.91
        if c in "∑":
            sw *= 0.92
        cx = x + 0.5 * w + u(-0.075, 0.075)
        cy = y + 0.5 * h + u(-0.11, 0.11) + 0.095 * math.sin(0.184 * x + 0.32 * y)
        shear = u(0.23, 0.35) if not small else u(0.165, 0.255)
        if c in "0NΔVAtli":
            shear *= 0.83
        if c == "σ":
            shear *= 0.49
        if c == "4":
            shear *= 0.46
            if small:
                cx += 0.32
        if c == "j":
            shear = 0.025
            cx += 0.19
        if c in "FST":
            shear += 0.03
        tilt = u(-0.13, 0.033)
        width = (w - 0.56 * sw) * u(0.975, 1.055)
        if c in "SCe":
            width *= 1.105
        if c in "ilj":
            width = max(w - 0.3 * sw, 1.2)
        if c == "j":
            width *= 0.84
        height = (h - 0.57 * sw) * u(0.961, 1.029)
        if c in "eanuσr":
            height *= 1.054
        bow = u(-0.052, 0.052) * width

        def pt(a, d):
            v = (0.1 * d - 0.5) * height
            z = (0.1 * a - 0.5) * width
            return cx + z - v * shear + bow * (
                1 - (0.2 * d - 1) ** 2
            ), cy + v + tilt * z

        for i, seq in enumerate(seqs):
            points = [
                tuple(v for a, d in zip(seg[::2], seg[1::2]) for v in pt(a, d))
                for seg in seq
            ]
            weight = 1.28 if c in "ij" and i else 0.81 if c in "tF" and i else 1
            stroke(points, sw * weight)

    ink.draw = draw
    # A nested fraction can reach its parent's rule. Raise only the
    # denominator of a nested fraction if the two rules leave too little room.
    old_eq = ink.eq

    def eq(*args, **kwargs):
        box = old_eq(*args, **kwargs)
        bars = [(x, y, w) for x, y, w, h, k in box.ops if k[0] == "bar"]
        for left, baseline, length in bars:
            for x, y, w in bars:
                if not (
                    left <= x
                    and x + w <= left + length
                    and y < baseline
                    and w < length * 0.2
                ):
                    continue
                for i, (a, t, d, h, k) in enumerate(box.ops):
                    if x <= a + d / 2 <= x + w and y < t < baseline and k[0].isdigit():
                        lift = min(
                            max(0, t + h + 0.91 - baseline), max(0, t - y - 0.91)
                        )
                        box.ops[i] = (a, t - lift, d, h, k)
        return box

    ink.eq = eq
