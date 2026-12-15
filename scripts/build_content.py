"""Build content/*.json from the hand-written sources in content/src/.

    .venv/Scripts/python scripts/build_content.py          (Windows)
    .venv/bin/python scripts/build_content.py              (macOS/Linux)

Japanese text without markup gets furigana from natsu-core. Text that
already contains markup (漢字[かんじ]) is kept as written, so a wrong
automatic reading is fixed by writing the markup by hand in content/src/.
Prints every generated reading so a human can check them.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from natsu_core import furigana

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "content" / "src", ROOT / "content"


def furi(text: str, log: list[str]) -> str:
    if "[" in text:
        return text
    marked = furigana(text)
    log.append(marked)
    return marked


def build_kotowaza(log: list[str]) -> list[dict]:
    items = json.loads((SRC / "kotowaza.json").read_text(encoding="utf-8"))
    for k in items:
        k["example"]["jp"] = furi(k["example"]["jp"], log)
    return items


def build_stories(log: list[str]) -> list[dict]:
    items = json.loads((SRC / "stories.json").read_text(encoding="utf-8"))
    for s in items:
        s["title"] = furi(s["title"], log)
        s["paragraphs"] = [furi(p, log) for p in s["paragraphs"]]
        for q in s.get("questions", []):
            q["prompt"] = furi(q["prompt"], log)
            for c in q["choices"]:
                c["text"] = furi(c["text"], log)
    return items


def build_grammar_more(log: list[str]) -> list[dict]:
    items = []
    for name in ("grammar_basic.json", "grammar_more.json"):
        items += json.loads((SRC / name).read_text(encoding="utf-8"))
    for g in items:
        for ex in g["examples"]:
            ex["jp"] = furi(ex["jp"], log)
    return items


def build_words_more(log: list[str]) -> list[dict]:
    items = json.loads((SRC / "momiji_words.json").read_text(encoding="utf-8"))
    for w in items:
        for ex in w.get("examples", []):
            ex["jp"] = furi(ex["jp"], log)
    return items


def build_phrases(log: list[str]) -> list[dict]:
    items = json.loads((SRC / "phrases.json").read_text(encoding="utf-8"))
    for p in items:
        p["jp"] = furi(p["jp"], log)
    return items


def write(name: str, data) -> None:
    (OUT / name).write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{name:16} {len(data)}")


def main() -> int:
    log: list[str] = []
    write("kotowaza.json", build_kotowaza(log))
    write("stories.json", build_stories(log))
    write("grammar_more.json", build_grammar_more(log))
    write("words_more.json", build_words_more(log))
    write("phrases.json", build_phrases(log))
    if "-v" in sys.argv:
        print("\n--- generated readings (check these) ---")
        print("\n".join(log))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
