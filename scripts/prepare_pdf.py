"""Collect page references for transcription without guessing mathematical structure."""

import argparse
from pathlib import Path

import fitz


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf", type=Path)
    p.add_argument("folder", type=Path, help="New working folder")
    p.add_argument(
        "--pages", required=True, help="1-based page numbers, e.g. 1 or 2-4,7"
    )
    p.add_argument(
        "--columns",
        type=int,
        choices=[1, 2, 3, 4],
        default=1,
        help="Text extraction only. Use 1 for irregular layouts.",
    )
    args = p.parse_args()
    with fitz.open(args.pdf) as pdf:
        if pdf.needs_pass:
            p.error("Input requires a password.")
        pages = []
        for part in args.pages.split(","):
            start, _, end = part.partition("-")
            if not start.isdigit() or not (end or start).isdigit():
                p.error("Invalid page selection")
            a, b = int(start), int(end or start)
            if not 1 <= a <= b <= len(pdf):
                p.error(f"Expected pages between 1 and {len(pdf)}")
            pages.extend(range(a, b + 1))
        args.folder.mkdir(parents=True, exist_ok=False)
        for index in dict.fromkeys(pages):
            page = pdf[index - 1]
            base = args.folder / f"p{index:03}"
            zoom = min(3, 3600 / max(page.rect.width, page.rect.height))
            page.get_pixmap(matrix=fitz.Matrix(zoom, zoom)).save(str(base) + ".png")
            text = []
            for c in range(args.columns):
                clip = fitz.Rect(
                    page.rect.width * c / args.columns,
                    0,
                    page.rect.width * (c + 1) / args.columns,
                    page.rect.height,
                )
                text.append(
                    page.get_text("text", clip=clip * page.derotation_matrix, sort=True)
                )
            base.with_suffix(".txt").write_text("\n\n".join(text), encoding="utf-8")
            print(
                f"{base} — {sum(len(t) for t in text)} extracted characters. Check math against PNG."
            )


if __name__ == "__main__":
    main()
