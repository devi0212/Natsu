"""One call that does everything the reader screen needs."""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Any

from . import __version__
from .furi import KANJI
from .grammar import GrammarHit, find
from .tokens import Token, tokenize
import re

_KANJI_CHAR = re.compile(f"[{KANJI}]")


@dataclass
class Analysis:
    text_hash: str
    core_version: str
    tokens: list[Token]
    grammar: list[GrammarHit]
    kanji: list[str]
    furi: str
    level: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "textHash": self.text_hash, "coreVersion": self.core_version,
            "tokens": [_camel(t.to_dict()) for t in self.tokens],
            "grammar": [_camel(h.to_dict()) for h in self.grammar],
            "kanji": self.kanji, "furi": self.furi, "level": self.level,
        }


def _camel(d: dict) -> dict:
    out = {}
    for k, v in d.items():
        parts = k.split("_")
        out[parts[0] + "".join(p.title() for p in parts[1:])] = v
    return out


def analyze(text: str, grammar: list[dict] | None = None,
            word_levels: dict[str, int] | None = None) -> Analysis:
    """grammar: content Grammar entries. word_levels: lemma -> JLPT level
    (5..1) for estimating how hard the text is; unknown words are counted."""
    toks = tokenize(text)
    hits = find(toks, grammar or [])
    furi_parts, last = [], 0
    for t in toks:
        furi_parts.append(text[last:t.start])
        furi_parts.append(t.furi)
        last = t.end
    furi_parts.append(text[last:])

    seen, kanji = set(), []
    for ch in _KANJI_CHAR.findall(text):
        if ch not in seen:
            seen.add(ch)
            kanji.append(ch)

    level: dict[str, Any] = {}
    if word_levels is not None:
        counts: dict[str, int] = {}
        unknown = 0
        for t in toks:
            if not t.is_content:
                continue
            lv = word_levels.get(t.lemma)
            if lv is None:
                unknown += 1
            else:
                counts[str(lv)] = counts.get(str(lv), 0) + 1
        level = {"jlpt": counts, "unknown": unknown}

    return Analysis(
        text_hash=hashlib.sha1(text.encode("utf-8")).hexdigest()[:16],
        core_version=__version__,
        tokens=toks, grammar=hits, kanji=kanji,
        furi="".join(furi_parts), level=level,
    )
