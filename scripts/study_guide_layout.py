"""Section numbers and bounded group offsets for the formula guide."""
import re
from random import Random


def subsection_id(code):
    """Display 02.1 as 2.1 while keeping chapter numbers such as 02."""
    return re.sub(r'^0(?=[1-9]\.\d)', '', code)


def stagger(blocks, columns, items, *, width, height, per_page, seed, extra_height):
    rng = Random(seed ^ 0x7627)
    offsets = {}
    starts = (2.0, 19.0, 31.0)
    tails = (14.0, 31.0, 5.0)
    for col, (start, end, base_gap) in enumerate(columns):
        count = end - start
        if not count:
            continue
        page, slot = divmod(col, per_page)
        rhythm = (slot + page) % len(starts)
        content_height = sum(blocks[i].h + extra_height(i) for i in range(start, end))
        free = max(0.0, height - content_height)
        gap_count = max(0, count - 1)
        minimum_gap = min(1.6, free / gap_count) if gap_count else 0.0
        spare = max(0.0, free - minimum_gap * gap_count)
        top = min(starts[rhythm], spare * 0.53)
        tail = min(tails[rhythm], (spare - top) * 0.60)
        budget = min(spare - top - tail, gap_count * 6.2)
        weights = []
        for i in range(start + 1, end):
            classes = items[i]['class']
            weight = rng.uniform(0.18, 1.55)
            if 'lec' in classes:
                weight += 1.78
            elif 'fig' in classes:
                weight += 0.72
            elif 'symbols' in classes:
                weight *= 0.67
            weights.append(weight)
        total = sum(weights) or 1.0

        group_indent = (1.5, 7.5, 4.5)[rhythm]
        for i in range(start, end):
            classes = items[i]['class']
            if 'lec' in classes:
                group_indent = rng.uniform(1.0, 10.0)
            indent = 5.0 if 'concl' in classes else 0.0
            clearance = max(0.0, width - blocks[i].w - indent - 0.6)
            preferred = group_indent + rng.choice((-4.8, -1.5, 1.6, 5.7, 9.2))
            if 'fig' in classes:
                preferred = min(preferred, 3.0)
            dx = min(clearance, max(-1.5, preferred))
            dy = top if i == start else minimum_gap + budget * weights[i - start - 1] / total - base_gap
            offsets[i] = (dx, dy)
        assert top + minimum_gap * gap_count + budget <= free + 0.001
    return offsets
