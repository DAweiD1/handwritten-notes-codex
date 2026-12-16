"""Translucent chisel-tip highlighter. Coordinates use PDF points, y down."""

import math
import random

# Each pass deposits translucent dye. Drawing under the text preserves its contrast.
OPACITY = dict(HLBody=0.49, HLWash=0.105, HLTrace=0.062, HLGlint=0.19, HLWet=0.23)


def resources(doc, page):
    kind, value = doc.xref_get_key(page.xref, "Resources")
    if kind == "xref":
        target, prefix = int(value.split()[0]), "ExtGState/"
    else:
        target, prefix = page.xref, "Resources/ExtGState/"
    for name, alpha in OPACITY.items():
        doc.xref_set_key(target, prefix + name, f"<</Type/ExtGState/ca {alpha}>>")


def highlight(left, right, y, h, seed):
    """Sweep a tilted nib along a shallow arc, with uneven wet edges and a lifted tail."""
    rng = random.Random(seed)
    u = rng.uniform
    width = right - left
    # Keep the ends in the column margin even on a full-width heading.
    start = left + u(-0.38, 0.83)
    stop = right + u(0.28, 1.62)
    lead = u(1.05, 3.85)
    rake = u(0.68, 3.85)
    height = h * u(0.62, 0.72)
    level = y + h * u(0.669, 0.727)
    rise = u(-0.12, 0.09) * h
    bow = rng.choice([-1, 1]) * u(0.042, 0.093) * h
    phase = u(0, math.tau)
    flick = u(0.12, 1.58)
    distance = stop - start
    tail = min(u(5, 10), width * 0.2)
    dwell = u(0.45, 1.45)
    lift = u(0.08, 0.21)
    count = max(10, math.ceil(width / 3))
    # Use a shared trajectory for the fibres. Small deviations accumulate smoothly.
    samples = [i / count for i in range(count + 1)]
    samples = sorted(
        set(
            samples
            + [v / distance for v in (0.35, 1, 2, 4) if v < distance / 2]
            + [
                1 - v / distance
                for v in (0.26, 0.65, 1.3, 2, 3.6, 5.2)
                if v < distance / 2
            ]
        )
    )

    def geometry(t):
        d = distance * t
        rest = distance - d
        arc = 4 * t * (1 - t)
        center = (
            level
            + rise * (t - 0.5)
            + bow * arc
            + 0.19 * math.sin(phase + 0.071 * d)
            + 0.063 * math.sin(0.213 * d + phase)
        )
        center -= flick * math.exp(-rest / tail * 2)
        contact = 1 + 0.039 * math.sin(phase + 0.094 * d) + 0.022 * math.cos(0.22 * d)
        contact += 0.068 * math.exp(-d / 3.1) + 0.095 * dwell * math.exp(
            -(((rest - 3.4) / 2.5) ** 2)
        )
        contact -= lift * math.exp(-rest / 1.7)
        radius = height * 0.5 * contact
        return center - radius, min(y + h + 1.35, center + radius)

    # Precompute the upper and lower edges. Subtle tooth is common to all passes.
    rail = []
    for t in samples:
        a, b = geometry(t)
        rail.append((t, a + u(-0.078, 0.078), b + u(-0.065, 0.065)))

    def tip(f, end):
        # A chisel edge with rounded corners and a small irregular fringe.
        curve = 0.74 * (abs(f - 0.5) * 2) ** 7
        tooth = 0.043 * math.sin(41 * f + phase) + 0.04 * math.cos(69 * f - phase)
        if end:
            return (
                stop + rake * (0.5 - f) - curve + tooth + 0.24 * math.sin(6 * f + phase)
            )
        return start + lead * (0.5 - f) + curve + tooth - 0.23 * math.sin(5 * f)

    def pos(i, f):
        t, top, base = rail[i]
        x = tip(f, False) * (1 - t) + tip(f, True) * t
        return x, top + (base - top) * f

    ops = ["q"]

    def shape(points, opacity, colour="1 .90 .055"):
        ops.append(
            f"/{opacity} gs {colour} rg "
            + " ".join(
                f"{a:.3f} {b:.3f} " + ("l" if i else "m")
                for i, (a, b) in enumerate(points)
            )
            + " h f"
        )

    def stripe(low, high, opacity, colour="1 .90 .055", left_trim=0, right_trim=0):
        edge = []
        length = distance - left_trim - right_trim
        for i, (t, top, base) in enumerate(rail):
            f = low + 0.004 * math.sin(t * 13 + phase + low)
            x, v = pos(i, f)
            edge.append((x + left_trim - (distance - length) * t, v))
        steps = max(1, math.ceil((high - low) * 31))
        for i in range(1, steps):
            x, v = pos(-1, low + (high - low) * i / steps)
            edge.append((x - right_trim, v))
        for i in reversed(range(len(rail))):
            t = rail[i][0]
            x, v = pos(i, high + 0.005 * math.cos(t * 11 + high + phase))
            edge.append((x + left_trim - (distance - length) * t, v))
        for i in range(1, steps):
            x, v = pos(0, high - (high - low) * i / steps)
            edge.append((x + left_trim, v))
        shape(edge, opacity, colour)

    stripe(0.0, 1.0, "HLBody")
    stripe(0.043, 0.96, "HLWash", left_trim=-0.1, right_trim=-0.15)
    stripe(0.13, 0.69, "HLTrace", left_trim=0.04, right_trim=-0.23)
    # Ink collects at first contact and during the short pause before lifting.
    for end in (False, True):
        k = -1 if end else 0
        for inset, weight, shade in [
            (0, 2.5, "HLWash"),
            (0.02, 1.22, "HLWet"),
            (0.07, 0.37, "HLWet"),
        ]:
            corners = []
            inner = []
            for j in range(29):
                f = 0.025 + j * 0.95 / 28
                x, v = pos(k, f)
                offset = (
                    weight
                    * (dwell if end else 1)
                    * (0.38 + math.sin(math.pi * f) * 0.63)
                    * (0.95 + 0.13 * math.cos(f * 8 + phase))
                )
                direction = -1 if end else 1
                corners.append((x + direction * inset, v))
                inner.append((x + direction * offset, v))
            shape(corners + inner[::-1], shade, "1 .80 .015")
    # A few fibres end earlier/later than their neighbours, without ragged noise.
    for j in range(12):
        f = u(0.01, 0.96)
        stripe(
            f,
            f + u(0.005, 0.026),
            "HLGlint" if j % 4 == 0 else "HLTrace",
            "1 1 .94" if j % 4 == 0 else "1 .82 0",
            u(-0.32, 0.54),
            u(-0.58, 0.65),
        )
    ops.append("Q")
    return "\n".join(ops)
