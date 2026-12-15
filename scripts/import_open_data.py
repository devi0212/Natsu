"""Import open JLPT data (N5–N2) into content/.

    python scripts/import_open_data.py DOWNLOADS_DIR

DOWNLOADS_DIR must contain (see content/DATA_LICENSES.md for where each comes from):
    open_anki/n5.csv … n2.csv      vocabulary + meanings  (MIT, from Waller's CC BY lists)
    kanji_data/kanji.json          KANJIDIC fields + Waller N-levels (CC BY-SA 4.0)

Writes:
    content/vocab.json   words not already in words.json (n2-dojo), with JLPT level
    content/kanji_jlpt.json   kanji N5–N2 not already in kanji.json

Only KANJIDIC fields are taken from kanji.json; the WaniKani fields (wk_*) are
WaniKani's own content and are deliberately left out.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
LEVELS = (5, 4, 3, 2)
KANJI_RE = re.compile(r"[㐀-鿿々]")


def _hid(*parts: str) -> str:
    return hashlib.sha1("|".join(parts).encode("utf-8")).hexdigest()[:10]


def clean_expr(s: str) -> tuple[str, str]:
    """'(かさを～) さす' → ('さす', '(かさを～) さす'). Returns (clean, note)."""
    raw = s.strip()
    out = re.sub(r"[（(][^)）]*[)）]", "", raw)
    out = out.replace("〜", "").replace("～", "").replace(" ", "").replace("　", "")
    out = re.split(r"[;；、,/／]", out)[0].strip()
    return out, (raw if out != raw else "")


def kata(s: str) -> str:
    return "".join(chr(ord(c) + 0x60) if "ぁ" <= c <= "ゖ" else c for c in s)


def import_vocab(src: Path, existing: list[dict]) -> list[dict]:
    have = {(w["word"], w["reading"]) for w in existing} | {(w["word"], w["word"]) for w in existing}
    seen: set[tuple[str, str]] = set()
    out = []
    for lv in LEVELS:
        with (src / f"n{lv}.csv").open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                word, note = clean_expr(r["expression"])
                reading, _ = clean_expr(r["reading"])
                meaning = re.sub(r"\s+", " ", r["meaning"]).strip().strip(",").strip()
                if not word or not meaning:
                    continue
                reading = reading or word
                key = (word, reading)
                if key in have or key in seen:
                    continue
                seen.add(key)
                item = {
                    "id": f"jw{lv}_{_hid(r.get('guid') or '', word, reading)}",
                    "word": word, "reading": reading, "meaning": meaning,
                    "kind": "word", "jlpt": lv,
                    "tags": [f"jlpt:n{lv}", "source:jlpt-open"],
                    "examples": [],
                }
                if note:
                    item["note"] = note
                out.append(item)
    return out


def import_kanji(src: Path, existing: list[dict], vocab: list[dict]) -> list[dict]:
    data = json.loads((src / "kanji.json").read_text(encoding="utf-8"))
    have = {k["char"] for k in existing}
    # a key word for each kanji: the easiest vocab word that uses it
    by_level = sorted(vocab, key=lambda w: (-w["jlpt"], len(w["word"])))
    out = []
    for ch, k in data.items():
        lv = k.get("jlpt_new")
        if lv not in LEVELS or ch in have:
            continue
        meanings = [m for m in (k.get("meanings") or []) if "radical" not in m.lower()]
        if not meanings:
            continue
        key = next((w for w in by_level if ch in w["word"] and len(w["word"]) > 1 and w["jlpt"] >= lv), None) \
            or next((w for w in by_level if ch in w["word"]), None)
        out.append({
            "id": f"kj_{ch}", "char": ch,
            "on": [kata(x) for x in (k.get("readings_on") or [])][:4],
            "kun": [x.replace(".", "（", 1) + "）" if "." in x else x for x in (k.get("readings_kun") or [])][:4],
            "meaning": ", ".join(m.lower() if m[:1].isupper() and m[1:2].islower() else m for m in meanings[:3]),
            "jlpt": lv, "strokes": k.get("strokes"), "grade": k.get("grade"), "freq": k.get("freq"),
            "keyWord": ({"word": key["word"], "reading": key["reading"], "meaning": key["meaning"], "wordId": key["id"]}
                        if key else {"word": "", "reading": "", "meaning": "", "wordId": None}),
            "examples": [],
            "tags": [f"jlpt:n{lv}", "source:kanjidic"],
        })
    out.sort(key=lambda x: (-x["jlpt"], x.get("freq") or 9999))
    return out


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    dl = Path(sys.argv[1])
    words = json.loads((CONTENT / "words.json").read_text(encoding="utf-8"))
    kanji = json.loads((CONTENT / "kanji.json").read_text(encoding="utf-8"))
    vocab = import_vocab(dl / "open_anki", words)
    kj = import_kanji(dl / "kanji_data", kanji, vocab + words)
    for name, data in (("vocab.json", vocab), ("kanji_jlpt.json", kj)):
        (CONTENT / name).write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    from collections import Counter
    print("vocab", len(vocab), dict(sorted(Counter(w["jlpt"] for w in vocab).items(), reverse=True)))
    print("kanji", len(kj), dict(sorted(Counter(k["jlpt"] for k in kj).items(), reverse=True)))
    print("kanji without a key word:", sum(1 for k in kj if not k["keyWord"]["word"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
