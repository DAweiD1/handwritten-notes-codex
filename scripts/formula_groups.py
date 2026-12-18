"""Group multiline formula-guide expressions into separately measured rows.

Aligned rows are measured separately, like the source sheet does, so a group
can have any number of rows and tall delimiters keep their own height.
"""

import re

import ink

ALIGNED = re.compile(
    r"\\begin\{(?P<env>alignedat|aligned|alignat|align|gathered|gather|split)\*?\}"
    r"(?P<body>.*)\\end\{(?P=env)\*?\}",
    re.DOTALL,
)
TOKEN = re.compile(r"\\(?:[A-Za-z]+|[^\n])|[{}]|\[|\]|&")
COMMAND = re.compile(r"\\([A-Za-z]+)\s*$")
DELIMITER_OPEN = {"left", "bigl", "Bigl", "biggl", "Biggl"}
DELIMITER_CLOSE = {"right", "bigr", "Bigr", "biggr", "Biggr"}
OPTIONAL_ARGUMENT = {"sqrt", "smash", "rule", "xrightarrow", "xleftarrow"}


def top_level(tex, separator):
    """Find separators outside groups, environments, delimiters and optional args."""
    groups = environments = delimiters = brackets = 0
    for match in TOKEN.finditer(tex):
        token = match.group()
        if token == separator and not (groups or environments or delimiters or brackets):
            yield match
        if token == "{":
            groups += 1
        elif token == "}":
            groups -= 1
        elif token == "[":
            command = COMMAND.search(tex[: match.start()])
            if groups == 0 and (
                brackets or (command and command.group(1) in OPTIONAL_ARGUMENT)
            ):
                brackets += 1
        elif token == "]":
            if groups == 0 and brackets:
                brackets -= 1
        elif token == r"\begin":
            environments += 1
        elif token == r"\end":
            environments -= 1
        elif token.lstrip("\\") in DELIMITER_OPEN:
            delimiters += 1
        elif token.lstrip("\\") in DELIMITER_CLOSE:
            delimiters -= 1


def split_at(tex, separator):
    parts = []
    start = 0
    for delimiter in top_level(tex, separator):
        parts.append(tex[start:delimiter.start()].strip())
        start = delimiter.end()
    parts.append(tex[start:].strip())
    return parts


def break_at(tex):
    """Split at top-level \\\\ and consume a following spacing argument."""
    parts = []
    start = 0
    for delimiter in top_level(tex, r"\\"):
        parts.append(tex[start:delimiter.start()].strip())
        start = delimiter.end()
        while start < len(tex) and tex[start].isspace():
            start += 1
        if start < len(tex) and tex[start] == "*":
            start += 1
        spacing = re.match(r"\s*\[[^\]]*\]", tex[start:])
        if spacing:
            start += spacing.end()
    parts.append(tex[start:].strip())
    return parts


def strip_row(row):
    """Replace top-level alignment tabs in a measured row, preserving nested ones."""
    amps = list(top_level(row, "&"))
    if not amps:
        return row.strip()
    if len(amps) == 1:
        return (row[: amps[0].start()] + row[amps[0].end() :]).strip()
    cells = []
    start = 0
    for amp in amps:
        cells.append(row[start : amp.start()].strip())
        start = amp.end()
    cells.append(row[start:].strip())
    return r"\quad ".join(cell for cell in cells if cell)


def aligned_rows(match):
    """Rows of a multiline block, split at \\\\ and top-level \\qquad."""
    body = match["body"]
    if match["env"] in {"alignedat", "alignat"}:
        body = re.sub(r"^\s*\{[^{}]*\}", "", body, count=1)
    rows = []
    for line in break_at(body):
        rows.extend(split_at(line, r"\qquad"))
    return [strip_row(row) for row in rows if row.strip()]


def prepare(items, expressions):
    for item in items:
        if "frow" not in item["class"]:
            continue
        node = item.select_one(".math")
        tex = node["data-tex"].strip()
        aligned = ALIGNED.fullmatch(tex)
        if aligned:
            rows = aligned_rows(aligned)
            rows = [row for row in rows if row]
            if len(rows) < 2:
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
        parts = [part for part in split_at(tex, r"\qquad") if part]
        if len(parts) > 1:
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
