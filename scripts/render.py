#!/usr/bin/env python3
"""Render local handwritten notes with no agent-specific runtime."""

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION = re.search(
    r'(?m)^  version: "([^"]+)"', (ROOT / "SKILL.md").read_text(encoding="utf-8")
)[1]


def indices(s):
    return [int(v) for v in s.split(",")]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=VERSION)
    parser.add_argument("input", type=Path, help="Notes JSON or compatible sheet HTML")
    parser.add_argument("output", type=Path, help="New .pdf path")
    parser.add_argument("--columns", type=int, choices=[1, 2, 3])
    parser.add_argument(
        "--style",
        choices=("classic", "bicolor", "fusion"),
        default="classic",
        help="Original highlights, local two-color lettering, or verified SDT strokes",
    )
    parser.add_argument(
        "--column-scales",
        type=lambda s: [float(t) for t in s.split(",")],
        help="One multiplier or one per explicit column in bicolor/fusion",
    )
    parser.add_argument(
        "--palette",
        choices=("duo", "trio", "study-guide"),
        help="Two inks, the original three inks, or bright red sections and blue formula labels",
    )
    parser.add_argument(
        "--layout",
        choices=("aligned", "staggered", "study-guide"),
        help="Align, stagger whole groups, or place formula labels left and formulas right",
    )
    parser.add_argument("--portrait", action="store_true")
    parser.add_argument("--limit", type=int, help="First N input blocks")
    parser.add_argument(
        "--ends", type=indices, help="Column ends, cumulative 1-based block counts"
    )
    parser.add_argument(
        "--stack",
        type=indices,
        default=[],
        help="Place these formulas below their titles (block numbers)",
    )
    parser.add_argument(
        "--compact-notes",
        type=indices,
        default=[],
        help="Slightly reduce annotations at these blocks",
    )
    parser.add_argument(
        "--preview", action="store_true", help="Render sibling -pNN.png files"
    )
    parser.add_argument("--seed", type=int, default=5290)
    parser.add_argument("--font", type=Path)
    parser.add_argument("--bold-font", type=Path)
    parser.add_argument("--face", type=int, default=0)
    parser.add_argument("--bold-face", type=int)
    args = parser.parse_args()
    args.version = VERSION
    args.columns = args.columns or (2 if args.portrait else 3)
    if args.limit is not None and args.limit <= 0:
        parser.error("Use a positive limit")
    if args.output.suffix.lower() != ".pdf" or args.output.exists():
        parser.error("Choose a new .pdf path")
    import ink
    from measure import measure
    from source import read_notes

    items, expr = read_notes(args.input, args.limit)
    for seq, key, val in [
        (args.stack, "stack", True),
        (args.compact_notes, "note_size", 8.35),
    ]:
        for i in seq:
            if not 1 <= i <= len(items) or "frow" not in items[i - 1]["class"]:
                parser.error(f"Block {i} is not a formula")
            items[i - 1][key] = val
    if args.style == "classic":
        if args.column_scales or args.palette or args.layout:
            parser.error(
                "Palette, layout and column scales need --style bicolor or fusion"
            )
    else:
        import bicolor

        bicolor.prepare(args, items)
        if args.layout == "study-guide":
            from formula_groups import prepare

            prepare(items, expr)
    measured = measure(expr)
    doc = (ink if args.style == "classic" else bicolor).render(args, items, measured)
    out = args.output
    paths = (
        [out.with_name(f"{out.stem}-p{i + 1:02d}.png") for i in range(len(doc))]
        if args.preview
        else []
    )
    if any(p.exists() for p in paths):
        parser.error("Output preview already exists")
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("xb") as f:
        f.write(doc.tobytes(garbage=4, deflate=True))
    for p, path in zip(doc, paths):
        with path.open("xb") as f:
            f.write(p.get_pixmap(dpi=216).tobytes("png"))
    print(out)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, FileNotFoundError, ImportError) as exc:
        sys.exit(str(exc))
