"""Parse inert note data. Never load a supplied HTML file in the browser."""

import json
import re

from bs4 import BeautifulSoup, NavigableString


def read_notes(path, limit):
    if path.suffix.lower() == ".pdf":
        raise ValueError(
            "Transcribe the requested PDF pages to notes JSON first. See SKILL.md."
        )
    data = path.read_text(encoding="utf-8-sig")
    if path.suffix.lower() in (".htm", ".html"):
        doc = BeautifulSoup(data, "html.parser")
        items = doc.select(".cols > *")[:limit]
        for i, it in enumerate(items, 1):
            classes = it.get("class", [])
            if (
                "lec" in classes
                and it.select_one(".lec-en")
                and it.select_one(".lecid")
            ):
                continue
            if (
                "frow" in classes
                and len(it.select(".fml .math")) == 1
                and it.select_one(".en-title")
                and it.select_one(".zh-paren")
            ):
                continue
            if "concl" in classes or "plain" in classes or "trap" in classes:
                continue
            raise ValueError(f"Unsupported HTML block {i}. Convert the sheet to JSON.")
    else:
        raw = json.loads(data)
        if not isinstance(raw, list):
            raise ValueError("Expected a JSON array")
        doc = BeautifulSoup("", "html.parser")

        def node(cls, text="", kind="div"):
            n = doc.new_tag(kind, attrs={"class": [cls]})
            if text:
                n.append(NavigableString(text))
            return n

        def math(tex, display):
            if not tex.strip():
                raise ValueError("Empty TeX expression")
            m = node("math", kind="span")
            m["data-tex"] = tex
            m["data-display"] = str(int(display))
            return m

        def rich(cls, text):
            n = node(cls)
            for part in re.split(r"(\$[^$]+\$|\*\*[^*]+\*\*)", text):
                if not part:
                    continue
                if part.startswith("$") and part.endswith("$") and len(part) > 2:
                    n.append(math(part[1:-1], False))
                elif part.startswith("**"):
                    n.append(node("bold", part[2:-2], "b"))
                elif "$" in part:
                    raise ValueError(
                        "Unpaired $ in text. Use full-width ＄ for currency."
                    )
                else:
                    n.append(NavigableString(part))
            return n

        items = []
        for i, obj in enumerate(raw[:limit], 1):
            if not isinstance(obj, dict):
                raise ValueError(f"Expected object at block {i}")
            for key, value in obj.items():
                if key == "stack" and isinstance(value, bool):
                    continue
                if key == "note_size":
                    if isinstance(value, (int, float)) and 0 < value < 100:
                        continue
                    raise ValueError(f"Invalid note size at block {i}")
                if not isinstance(value, str) or key == "stack":
                    raise ValueError(f"Invalid {key} at block {i}")
            typ = obj.get("type")
            fields = {
                "section": {"id", "en", "zh"},
                "formula": {"en", "zh", "tex", "note", "tag", "stack", "note_size"},
                "callout": {"text"},
                "paragraph": {"text"},
            }
            if typ not in fields or set(obj) - fields[typ] - {"type"}:
                raise ValueError(f"Unknown type or field at block {i}")
            if typ in ("section", "formula"):
                en = obj.get("en", "").strip()
                zh = obj.get("zh", "").strip()
                if not (en or zh):
                    raise ValueError(f"No title at block {i}")
                if "\n" in en + zh:
                    raise ValueError(f"Multiline title at block {i}")
            if typ == "section":
                it = node("lec")
                it.append(node("lecid", obj.get("id", ""), "span"))
                it.append(NavigableString(" " + zh))
                it.append(node("lec-en", en, "span"))
            elif typ == "formula":
                it = node("frow")
                it["data-eq"] = str(i)
                it["stack"] = obj.get("stack", False)
                it["note_size"] = obj.get("note_size", 8.54)
                it.append(node("en-title", en, "span"))
                it.append(
                    node("zh-paren", "（" + zh + "）" if en and zh else zh, "span")
                )
                if obj.get("tag"):
                    it.append(node("tag", obj["tag"], "span"))
                it.append(math(obj["tex"], True))
                if obj.get("note"):
                    it.append(rich("note", obj["note"]))
            else:
                it = rich("concl" if typ == "callout" else "plain", obj["text"])
            items.append(it)
    if not items:
        raise ValueError("No blocks. Expected notes JSON or .cols sheet HTML.")
    maths = []
    for i, it in enumerate(items, 1):
        for m in it.select(".math"):
            m["idx"] = str(len(maths))
            maths.append((m["data-tex"], m.get("data-display") == "1"))
        for n in it.select(".note,.plain,.concl,.trap") + (
            [it] if set(it["class"]) & {"plain", "concl", "trap"} else []
        ):
            for child in n.find_all(True, recursive=False):
                if child.name == "b" and not child.find(True):
                    continue
                if child.name == "span" and "math" in child.get("class", []):
                    continue
                raise ValueError(
                    f"Unsupported inline markup at block {i}. Convert to JSON."
                )
    return items, maths
