"""Furigana markup: 漢字[かんじ] puts a reading over the kanji run before it.

This is the one text format shared by hand-written content and analysed
text, so these helpers are used by both the importer and the analyser.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

KANJI = r"㐀-䶿一-鿿豈-﫿々〆ヶ"
_KANJI_RE = re.compile(f"[{KANJI}]")
_RUN_RE = re.compile(f"([{KANJI}]+)|([^{KANJI}]+)")
MARKUP_RE = re.compile(f"([{KANJI}]+)\\[([^\\]]+)\\]")


@dataclass(frozen=True)
class Seg:
    text: str
    rt: str | None = None   # reading, only on kanji runs


def has_kanji(s: str) -> bool:
    return bool(_KANJI_RE.search(s))


def kata_to_hira(s: str) -> str:
    return "".join(chr(ord(c) - 0x60) if "ァ" <= c <= "ヶ" else c for c in s)


def align(surface: str, reading: str) -> list[Seg]:
    """Split a word into segments with readings only over the kanji.

    align("取り組ん", "とりくん") -> 取[と] り 組[く] ん
    Falls back to one reading over the whole word when kana don't line up
    (e.g. irregular readings like 今日 → きょう still work: one kanji run).
    """
    reading = kata_to_hira(reading)
    if not has_kanji(surface) or not reading:
        return [Seg(surface)]
    runs = [(m.group(1), m.group(2)) for m in _RUN_RE.finditer(surface)]
    pattern = "".join("(.+?)" if k else re.escape(kata_to_hira(kana)) for k, kana in runs)
    m = re.fullmatch(pattern, reading)
    if not m:
        return [Seg(surface, reading)]
    out, gi = [], 1
    for k, kana in runs:
        if k:
            out.append(Seg(k, m.group(gi)))
            gi += 1
        else:
            out.append(Seg(kana))
    return out


def to_markup(segs: list[Seg]) -> str:
    return "".join(f"{s.text}[{s.rt}]" if s.rt else s.text for s in segs)


def parse(markup: str) -> list[Seg]:
    """Markup → segments (the inverse of to_markup)."""
    out, last = [], 0
    for m in MARKUP_RE.finditer(markup):
        if m.start() > last:
            out.append(Seg(markup[last:m.start()]))
        out.append(Seg(m.group(1), m.group(2)))
        last = m.end()
    if last < len(markup):
        out.append(Seg(markup[last:]))
    return out


def strip(markup: str) -> str:
    """Remove readings: 環境[かんきょう] → 環境."""
    return MARKUP_RE.sub(r"\1", markup)


def reading_of(markup: str) -> str:
    """Whole text in kana: 環境[かんきょう]を → かんきょうを."""
    return "".join(s.rt or s.text for s in parse(markup))
