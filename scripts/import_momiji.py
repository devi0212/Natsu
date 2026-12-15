"""One-off import of study material from the Momiji projects into content/src/.

    python scripts/import_momiji.py [path/to/momiji-tokyo/src]

  data/phrases.json      -> beautiful words (木漏れ日, 寄り道…)   content/src/momiji_words.json
  lib/safety.ts          -> food-label words (かつお節, 豚骨…)    content/src/momiji_words.json
  app/talk/page.tsx      -> situational phrases                content/src/phrases.json

Then run scripts/build_content.py to add furigana.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "content" / "src"
EMOJI = re.compile("[\U0001F000-\U0001FAFF☀-➿️]")


def strip_emoji(s: str) -> str:
    return EMOJI.sub("", s).strip()


def beautiful_words(base: Path) -> list[dict]:
    items = json.loads((base / "data" / "phrases.json").read_text(encoding="utf-8"))
    out = []
    for p in items:
        out.append({
            "id": f"mw_{p['id']}", "word": p["ja"], "reading": p["furigana"].replace("・", ""),
            "meaning": p["meaning"], "kind": "word", "note": p.get("note", ""),
            "tags": ["theme:beautiful", "source:momiji"],
            "examples": [{"jp": p["example_ja"], "en": p["example_en"]}] if p.get("example_ja") else [],
        })
    return out


FLAG = re.compile(r'\{\s*term:\s*"([^"]+)",\s*reading:\s*"([^"]+)",\s*category:\s*"([^"]+)",\s*english:\s*"([^"]+)",'
                  r'\s*severity:\s*"([^"]+)",\s*why:\s*"([^"]*)"')


def food_words(base: Path) -> list[dict]:
    text = (base / "lib" / "safety.ts").read_text(encoding="utf-8")
    out, seen = [], set()
    for term, reading, cat, english, severity, why in FLAG.findall(text):
        if term in seen:
            continue
        seen.add(term)
        english = re.sub(r"\s*\((Kanji|Kana)\)\s*$", "", english)
        out.append({
            "id": f"mf_{len(out)}", "word": term, "reading": reading, "meaning": english,
            "kind": "word", "note": f"{'Avoid' if severity == 'danger' else 'Check'}: {why}",
            "tags": ["theme:food-labels", f"food:{cat}", "source:momiji"], "examples": [],
        })
    return out


CAT = re.compile(r'title:\s*"([^"]+)",\s*icon:\s*\w+,\s*phrases:\s*\[(.*?)\]\s*,?\s*\}', re.S)
PHRASE = re.compile(r'\{\s*ja:\s*"([^"]+)",\s*kana:\s*"([^"]*)",\s*en:\s*"([^"]+)"(?:,\s*note:\s*"([^"]*)")?\s*,?\s*\}', re.S)


def phrases(base: Path) -> list[dict]:
    text = (base / "app" / "talk" / "page.tsx").read_text(encoding="utf-8")
    out = []
    for ci, (title, body) in enumerate(CAT.findall(text)):
        scene = strip_emoji(title)
        for pi, (ja, kana, en, note) in enumerate(PHRASE.findall(body)):
            out.append({"id": f"ph_{ci}_{pi}", "jp": ja, "kana": kana, "en": en, "note": note,
                        "scene": scene, "tags": ["phrase", "source:momiji"]})
    return out


def main() -> int:
    base = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "momiji-tokyo" / "src"
    words = beautiful_words(base) + food_words(base)
    ph = phrases(base)
    SRC.mkdir(parents=True, exist_ok=True)
    (SRC / "momiji_words.json").write_text(json.dumps(words, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (SRC / "phrases.json").write_text(json.dumps(ph, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    scenes = sorted({p["scene"] for p in ph})
    print(f"words: {len(words)} (beautiful {sum('theme:beautiful' in w['tags'] for w in words)}, "
          f"food labels {sum('theme:food-labels' in w['tags'] for w in words)})")
    print(f"phrases: {len(ph)} in scenes {scenes}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
