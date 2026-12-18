"""Group multiline formula-guide expressions without changing their TeX source.

Aligned rows are measured separately, like the source sheet does, so a group
can have any number of rows and tall delimiters keep their own height.
"""

import re

import ink

ALIGNED = re.compile(
    r"\\begin\{(?P<env>aligned|alignedat|gathered|split)\}(?P<body>.*)\\end\{(?P=env)\}",
    re.DOTALL,
)
TOKEN = re.compile(r"\\(?:[A-Za-z]+|[^\n])|[{}]")


def top_level(tex, separator):
    """Find separators outside TeX groups, environments and scalable delimiters."""
    groups = environments = delimiters = 0
    for match in TOKEN.finditer(tex):
        token = match.group()
        if token == separator and groups == environments == delimiters == 0:
            yield match
        if token == "{":
            groups += 1
        elif token == "}":
            groups -= 1
        elif token == r"\begin":
            environments += 1
        elif token == r"\end":
            environments -= 1
        elif token == r"\left":
            delimiters += 1
        elif token == r"\right":
            delimiters -= 1


def split_at(tex, separator):
    parts = []
    start = 0
    for delimiter in top_level(tex, separator):
        parts.append(tex[start:delimiter.start()].strip())
        start = delimiter.end()
    parts.append(tex[start:].strip())
    return parts


def strip_row(row):
    """Remove alignment tabs and optional row spacing from a measured row."""
    row = re.sub(r"^\s*\[[^\]]*\]\s*", "", row)
    return re.sub(r"(?<!\\)&", "", row).strip()


def aligned_rows(match):
    """Rows of an aligned/gathered block, split at \\\\ and top-level \\qquad."""
    body = match["body"]
    if match["env"] == "alignedat":
        body = re.sub(r"^\s*\{[^{}]*\}", "", body, count=1)
    rows = []
    for line in split_at(body, r"\\"):
        rows.extend(split_at(line, r"\qquad"))
    return [strip_row(row) for row in rows]


def prepare(items, expressions):
    for item in items:
        if "frow" not in item["class"]:
            continue
        node = item.select_one(".math")
        tex = node["data-tex"].strip()
        aligned = ALIGNED.fullmatch(tex)
        if aligned:
            rows = aligned_rows(aligned)
            if len(rows) < 2 or not all(rows):
                continue
            index = int(node["idx"])
            expressions[index] = (rows[0], True)
            ids = [index]
            for row in rows[1:]:
                ids.append(len(expressions))
                expressions.append((row, True))
            node["data-guide-rows"] = [str(i) for i in ids]
            node["data-guide-multiline"] = "1"
            continue
        parts = split_at(tex, r"\qquad")
        if len(parts) > 1 and all(parts):
            start = len(expressions)
            node["data-guide-rows"] = [str(i) for i in range(start, start + len(parts))]
            expressions.extend((part, True) for part in parts)


def with_left_brace(box):
    width = 6
    brace = ink.Box(width, 0, box.h, [(0, 0, width, box.h, ("{", 0, ink.black, "m"))])
    return ink.centered((0, brace), (width + 2, box))


def stacked(node, size, indices):
    rows = [ink.eq({**node.attrs, "idx": index}, size) for index in indices]
    return ink.stack([(0, row) for row in rows], 1.65)


def equation(node, size, width):
    if node.has_attr("data-guide-multiline"):
        return with_left_brace(stacked(node, size, node["data-guide-rows"]))
    box = ink.eq(node, size)
    indices = node.get("data-guide-rows")
    if indices and box.w > width / 0.9:
        return with_left_brace(stacked(node, size, indices))
    return box
