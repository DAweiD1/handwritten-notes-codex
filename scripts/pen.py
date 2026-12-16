"""Pressure and tapered strokes in page points. No digitizer data is inferred."""

import math
from random import Random

# Keep motion independent from layout and the original glyph RNG.
motion = Random()


def speed_pressure(turn, travel, phase):
    """A normalized pen model. Slow at bends, ease pressure after acceleration."""
    speed = (1.0 + 0.16 * math.sin(phase + travel * 0.23)) / (1.0 + 2.3 * turn)
    return speed, 1.0 + 0.52 * (1 - speed) + 0.085 * math.sin(
        travel * 0.39 + phase * 1.5
    )


def sample(path):
    """Convert move/line/cubic coordinates to a continuous centreline."""
    pts = [path[0]]
    for part in path[1:]:
        a = pts[-1]
        end = part[-2:]
        if len(part) == 2:
            n = max(1, math.ceil(math.dist(a, end) / 0.47))
            pts.extend(
                (a[0] + (end[0] - a[0]) * i / n, a[1] + (end[1] - a[1]) * i / n)
                for i in range(1, n + 1)
            )
        else:
            b, c = part[:2], part[2:4]
            length = math.dist(a, b) + math.dist(b, c) + math.dist(c, end)
            n = max(6, math.ceil(length / 0.36))
            for i in range(1, n + 1):
                t = i / n
                s = 1 - t
                pts.append(
                    tuple(
                        s**3 * a[k]
                        + 3 * s * s * t * b[k]
                        + 3 * s * t * t * c[k]
                        + t**3 * end[k]
                        for k in (0, 1)
                    )
                )
    return [p for i, p in enumerate(pts) if not i or math.dist(p, pts[i - 1]) > 1e-6]


def widths(pts, width, phase):
    lengths = [0.0]
    for a, b in zip(pts, pts[1:]):
        lengths.append(lengths[-1] + math.dist(a, b))
    run = lengths[-1]
    pressure = 1.0
    for i, (p, d) in enumerate(zip(pts, lengths)):
        left = pts[max(0, i - 2)]
        right = pts[min(i + 2, len(pts) - 1)]
        span = math.dist(p, left) + math.dist(p, right)
        turn = max(0, 1 - math.dist(left, right) / max(span, 1e-7)) ** 0.5
        speed, target = speed_pressure(turn, d, phase)
        # A finite response time prevents sudden width changes at corners.
        dt = (d - lengths[i - 1]) / speed if i else 0
        pressure += (target - pressure) * (1 - math.exp(-dt / 1.0))
        attack = min(1, d / min(run * 0.28, 2.1))
        release = min(1, (run - d) / min(run * 0.32, 3.6))
        contact = (0.72 + 0.28 * math.sin(attack * math.pi / 2)) * (
            0.52 + 0.48 * math.sin(release * math.pi / 2)
        )
        yield width * max(0.46, min(1.32, pressure * contact))


def ribbon(path, width):
    """A single filled path with round tips, without seams between samples."""
    pts = sample(path)
    if len(pts) < 2:
        return ""
    left = []
    right = []
    for i, ((x, y), w) in enumerate(
        zip(pts, widths(pts, width, motion.uniform(0, math.tau)))
    ):
        ax, ay = pts[max(i - 1, 0)]
        bx, by = pts[min(i + 1, len(pts) - 1)]
        scale = 0.5 * w / max(1e-7, math.hypot(bx - ax, by - ay))
        dx, dy = (ay - by) * scale, (bx - ax) * scale
        left.append((x + dx, y + dy))
        right.append((x - dx, y - dy))

    def cap(a, b):
        dx = (a[1] - b[1]) * 2 / 3
        dy = (b[0] - a[0]) * 2 / 3
        return f"{a[0] + dx:.3f} {a[1] + dy:.3f} {b[0] + dx:.3f} {b[1] + dy:.3f} {b[0]:.3f} {b[1]:.3f} c "

    def side(points):
        return "".join(f"{x:.3f} {y:.3f} l " for x, y in points)

    return (
        f"{left[0][0]:.3f} {left[0][1]:.3f} m "
        + side(left[1:])
        + cap(left[-1], right[-1])
        + side(right[-2::-1])
        + cap(right[0], left[0])
        + "h f"
    )


def horizontal(x, y, w, limit=1.05, roof=False):
    """Length-dependent drift with a bounded bow, and small, smooth corrections."""
    u = motion.uniform
    sign = motion.choice((-1, 1))
    slope = motion.choice((-1, 1)) * u(0.26, 0.56)
    bow = sign * u(0.47, 0.80)
    if roof:
        bow = -abs(bow)
        slope = u(-0.37, -0.01)
    phase = u(0, math.tau)
    amp = min(limit, 0.08 + 0.036 * w, 1.08)
    n = max(8, math.ceil(w / 1.15))
    pts = []
    for i in range(n + 1):
        t = i / n
        arch = 4 * t * (1 - t)
        wave = 0.14 * math.sin(phase + t * (4.4 + w * 0.045)) + 0.046 * math.sin(
            phase * 1.7 + w * t * 0.52
        )
        offset = slope * (t if roof else t - 0.5) + arch * (bow + wave)
        pts.append((x + t * w, y + amp * max(-1, min(1, offset))))
    return pts


def contour_profile(commands):
    """Cache normals and distance along each closed control polygon, in 1000 em units.

    Font outlines do not encode stroke order. Track their edges cyclically, with
    no artificial nib lift at the arbitrary first point of a contour.
    """
    contours = []
    for op, *points in commands:
        if op == "m":
            contours.append([])
        contours[-1].extend(points)
    for pts in contours:
        duplicate = len(pts) > 1 and pts[-1] == pts[0]
        if duplicate:
            pts = pts[:-1]
        edges = [(x - u, y - v) for (x, y), (u, v) in zip(pts, pts[-1:] + pts[:-1])]
        lengths = [math.hypot(x, y) for x, y in edges]
        directions = [
            (x / max(d, 1e-7), y / max(d, 1e-7)) for (x, y), d in zip(edges, lengths)
        ]
        total = max(1, sum(lengths))
        cycles = max(1, round(total / 1660))
        distance = 0
        profile = []
        for i, (x, y) in enumerate(pts):
            a, b = directions[i]
            c, d = directions[(i + 1) % len(pts)]
            # Average the normals, attenuating displacement at acute tips.
            nx, ny = (b + d) * 0.5, -(a + c) * 0.5
            turn = 0.5 * math.hypot(a - c, b - d)
            phase = math.tau * cycles * distance / total
            speed = (1 - 0.48 * turn) * (1 + 0.28 * math.sin(phase + x * 0.0013))
            profile.append((nx, ny, phase, 1 - speed))
            distance += lengths[(i + 1) % len(pts)]
        yield from profile
        if duplicate:
            yield profile[0]
