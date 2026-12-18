"""Readable layout. Like ink, run one document per process."""

from functools import partial
from random import Random

import fitz

import formula_groups
import ink
import lettering
import mathpen
import study_guide_layout

STUDY_GUIDE_RED = "D92D20"
STUDY_GUIDE_BLUE = "1463D8"


def prepare(args, items):
    args.layout = args.layout or ("staggered" if args.style == "fusion" else "aligned")
    if args.palette is None:
        args.palette = "study-guide" if args.layout == "study-guide" else (
            "trio" if args.style == "fusion" else "duo"
        )
    if args.layout == "study-guide":
        for item in items:
            heading = item.select_one(".lecid") if "lec" in item["class"] else None
            if heading is not None:
                heading.string = study_guide_layout.subsection_id(heading.get_text())
    ends = list(args.ends or [])
    if ends and ends[-1] != len(items):
        ends.append(len(items))
    if ends and [0] + ends != sorted(set([0] + ends)):
        raise ValueError("Invalid column ends")
    scales = args.column_scales or [1.16]
    if len(scales) != 1 and len(scales) != len(ends):
        raise ValueError("Use one scale, or an explicit --ends and a scale per column")
    if not all(0.85 <= v <= 1.45 for v in scales):
        raise ValueError("Column scales must be between 0.85 and 1.45")
    args.scales = {}
    start = 0
    for col, end in enumerate(ends or [len(items)]):
        for item in items[start:end]:
            args.scales[id(item)] = scales[col if len(scales) > 1 else 0]
        start = end
    ink.margin = 14.8
    if args.style == "fusion":
        from stroke_data import DIGESTS, checked

        for n in DIGESTS:
            checked(n)


def underline(x, x2, y, h, *args, **kwargs):
    end = min(21, x2 - x)
    return (
        ink.rgb(ink.turq)
        + " rg "
        + ink.nib.ribbon(
            [
                (x + 1, y + h + 1.25),
                (
                    x + 0.3 * end,
                    y + h + 1.65,
                    x + 0.68 * end,
                    y + h + 0.85,
                    x + end,
                    y + h + 1.03,
                ),
            ],
            0.79,
        )
    )


def footer(n):
    b = ink.txt(str(n), 15.2, ink.black, 1)
    b.draw((ink.W - b.w) / 2, ink.H - 19.28 - (b.top + b.bot) / 2)


def label(it, scales):
    s = scales[id(it)]
    parts = [
        ink.txt(it.select_one(".en-title").text, 9.55 * s, ink.blue, 1, 0.955),
        ink.space(0.68),
        ink.txt(it.select_one(".zh-paren").text, 8.68 * s, ink.blue, 0, 0.953),
    ]
    if it.select_one(".tag"):
        parts.extend(
            [ink.space(3.5), ink.txt(it.select_one(".tag").text, 7.45 * s, ink.black)]
        )
    b = ink.join(parts)
    if b.w > ink.cw * 1.23:
        raise ValueError("Title too wide, use a wider column")
    return ink.scaleX(b, 0.955 * min(1, (ink.cw - 1) / b.w))


def rich(node, size, width):
    # An equation supplied by itself is still part of the formula.
    color = (
        ink.black if len(node.contents) == 1 and node.select_one(".math") else ink.grey
    )
    return ink.rich(node, size, color, width, r"\d+(?:\.\d+)?%?|[a-zA-Z0-9]+|.")


def formula(it, scale, *, group_multiline=False):
    lab = ink.label(it)
    width = ink.cw - 1
    node = it.select_one(".math")
    fx = (
        formula_groups.equation(node, 10.1 * scale, width - 3)
        if group_multiline
        else ink.eq(node, 10.1 * scale)
    )
    note = it.select_one(".note")
    size = float(it.get("note_size", 8.54))
    n = rich(note, 10 if size == 8.54 else size, ink.cw - 5) if note else None
    if fx.w > 1.25 * width:
        raise ValueError("Formula too wide, split at a relation or use fewer columns")
    if fx.w > width - 3:
        fx = ink.scaleX(fx, (width - 3) / fx.w)
    if (
        n
        and not it.get("stack")
        and fx.h > 17
        and max(lab.w, n.w + 2) + 7 + fx.w * 0.945 <= width
    ):
        left = ink.stack([(0, lab), (2, n)], 2.3)
        if fx.w > width - left.w - 7:
            fx = ink.scaleX(fx, (width - left.w - 7) / fx.w)
        return ink.centered(
            (0, left), (max(left.w + 7, (width + left.w - fx.w) / 2), fx)
        )
    if not it.get("stack") and lab.w + fx.w * 0.91 + 6 <= width:
        if fx.w > width - lab.w - 6:
            fx = ink.scaleX(fx, (width - lab.w - 6) / fx.w)
        row = ink.centered(
            (0, lab),
            (max(lab.w + 6, min(width * 0.55, (width + lab.w - fx.w) / 2)), fx),
        )
        if n:
            return ink.stack([(0, row), (3, n)], 1.6)
        return row
    if n and n.w * 0.96 + lab.w + 6 <= width and n.h < 14 and not it.get("stack"):
        if n.w > width - lab.w - 6:
            n = ink.scaleX(n, (width - lab.w - 6) / n.w)
        lab = ink.centered((0, lab), (width - n.w, n))
        n = None
    pts = [(0, lab), ((width - fx.w) / 2, fx)]
    if n:
        pts.append((3, n))
    return ink.stack(pts, 1.9)


def study_guide_formula(it, scale):
    if it.get("stack"):
        return formula(it, scale, group_multiline=True)
    title = ink.label(it)
    width = ink.cw - 5
    if title.w > width * 0.43:
        title = ink.scaleX(title, width * 0.43 / title.w)
    left = max(title.w + 5, width * 0.37)
    right_width = width - left
    equation = formula_groups.equation(it.select_one(".math"), 10.1 * scale, right_width)
    if equation.w > right_width / 0.72:
        raise ValueError(
            "Formula is too wide for the right side. Use aligned rows at existing "
            "relations, a wider column, or an explicit --stack override."
        )
    if equation.w > right_width:
        equation = ink.scaleX(equation, right_width / equation.w)
    row = ink.centered((0, title), (left, equation))
    note = it.select_one(".note")
    if not note:
        return row
    note_size = float(it.get("note_size", 8.54))
    return ink.stack([(0, row), (2.6, rich(note, note_size, width))], 1.45)


def block(it, scale, *, study_guide=False):
    if "lec" in it["class"]:
        en = it.select_one(".lec-en").text
        zh = "".join(str(n) for n in it.children if not n.name).strip()
        seq = [
            ink.txt(it.select_one(".lecid").text, 14.1, ink.turq, 1),
            ink.space(5),
            ink.txt(en, 12.8, ink.turq, 1),
            ink.txt("（" + zh + "）" if zh and en else zh, 11.5, ink.turq, 1),
        ]
        b = ink.join(seq)
        if not b.w or b.w > ink.cw * 1.35:
            raise ValueError("Section heading too long")
        return ink.scaleX(b, min(1, (ink.cw - 7) / b.w))
    if it.has_attr("data-eq"):
        return (study_guide_formula if study_guide else formula)(it, scale)
    if (
        "plain" in it["class"]
        and not it.find()
        and it.text.rstrip().endswith("）")
        and "（" in it.text
    ):
        b = ink.txt(it.text, 10.9, ink.blue, 1)
        if b.w < ink.cw * 1.12:
            return ink.scaleX(b, min(1, (ink.cw - 4) / b.w))
    return rich(it, 9 * scale, ink.cw - 6)


def stagger(blocks, cols, items, seed):
    """Allocate spare column height between groups. Never displace a glyph on its own."""
    rng = Random(seed ^ 0xDA17)
    result = {}
    for col, (a, b, gap) in enumerate(cols):
        n = b - a
        free = ink.ch - sum(blocks[i].h + ink.extra(i) for i in range(a, b))
        floor = 1.85
        spare = max(0, free - floor * (n - 1))
        top = min(
            spare * 0.40, rng.uniform(0.3, 2.0) if col % 3 == 0 else rng.uniform(5, 12)
        )
        budget = min(spare - top, (n - 1) * max(0, gap - floor))
        weights = [
            rng.uniform(0.32, 1.72) + (1.35 if "lec" in items[i]["class"] else 0)
            for i in range(a + 1, b)
        ]
        total = sum(weights)
        drift = rng.uniform(1, 6)
        for i in range(a, b):
            indent = 5 if "concl" in items[i]["class"] else 0
            room = max(0, ink.cw - blocks[i].w - indent)
            drift = 0.42 * drift + 0.58 * rng.uniform(0, 16)
            preferred = (
                rng.uniform(1, 4)
                if "lec" in items[i]["class"]
                else drift + rng.uniform(-6, 6)
            )
            dx = min(room + 1.3, max(-1.3, preferred))
            dy = top if i == a else floor + budget * weights[i - a - 1] / total - gap
            result[i] = (dx, dy)
    return result


def render(args, items, measured):
    ink.configure(args, items, measured)
    ink.ch = ink.H - ink.margin - 29.48
    ink.blue = "1D4591"
    ink.black = "191C21"
    rgb = ink.rgb
    if args.palette == "trio":
        palette = {ink.turq: "AE302A", ink.grey: ink.blue, ink.navy: ink.blue}
    elif args.palette == "study-guide":
        palette = {ink.turq: STUDY_GUIDE_RED, ink.blue: STUDY_GUIDE_BLUE}
    else:
        palette = {ink.blue: ink.blue, ink.turq: ink.blue}
    ink.rgb = lambda c: rgb(palette.get(c, ink.black))
    ink.marker.highlight = underline
    ink.label = partial(label, scales=args.scales)
    base_glyph = ink.glyph

    def glyph(c, b=0):
        alias = {"∼": "～", "ϵ": "ε"}.get(c, c)
        return base_glyph(alias if ord(alias) in ink.cm[b] else c, b)

    ink.glyph = glyph
    lettering.install(args.seed)
    mathpen.install(args.seed)
    metadata = {
        "title": args.input.stem,
        "creator": "handwritten-notes-codex " + args.version,
        "keywords": " ".join([args.style, args.palette, args.layout]),
    }
    if args.style == "fusion":
        import hands

        hands.install(ink, args.seed)
        metadata["subject"] = hands.credit
        if args.layout == "study-guide":
            import guide_lettering

            guide_lettering.install(args.seed)
    blocks = []
    for i, item in enumerate(items):
        try:
            if args.layout == "study-guide":
                b = block(item, args.scales[id(item)], study_guide=True)
            else:
                b = block(item, args.scales[id(item)])
            if not b.ops or b.w > ink.cw + 0.1:
                raise ValueError("Empty or too wide for this column")
        except (ValueError, KeyError, IndexError) as e:
            raise ValueError(f"Block {i + 1}: {e}") from e
        blocks.append(b)
    cols = list(ink.columns(blocks, args.ends))
    offsets = None
    if args.layout == "study-guide":
        offsets = study_guide_layout.stagger(
            blocks, cols, items, width=ink.cw, height=ink.ch,
            per_page=args.columns, seed=args.seed, extra_height=ink.extra,
        )
    elif args.layout == "staggered":
        offsets = stagger(blocks, cols, items, args.seed)
    d = fitz.open()
    toc = []
    for start in range(0, len(cols), args.columns):
        group = cols[start : start + args.columns]
        for item in items[group[0][0] : group[-1][1]]:
            if "lec" in item["class"]:
                code = item.select_one(".lecid").text
                en = item.select_one(".lec-en").text
                zh = "".join(str(n) for n in item.children if not n.name).strip()
                if (
                    code
                    and zh.endswith("· 续")
                    and any(row[1].startswith(code + " ") for row in toc)
                ):
                    continue
                toc.append(
                    [
                        1,
                        (
                            code + " " + en + ("（" + zh + "）" if en and zh else zh)
                        ).strip(),
                        len(d) + 1,
                    ]
                )
        ink.page(d, group, blocks, footer=footer, offsets=offsets)
    if toc:
        d.set_toc(toc)
    d.set_metadata(metadata)
    if args.style == "fusion":
        print("Trajectory glyphs:", dict(hands.counts))
    print(
        len(items),
        "blocks,",
        sum(it.has_attr("data-eq") for it in items),
        "formula titles,",
        len(d),
        "pages. Column ends:",
        [b for a, b, g in cols],
    )
    return d
