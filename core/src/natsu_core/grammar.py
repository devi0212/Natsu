"""Find grammar points in tokenised text.

A grammar point's `match` is a list of alternatives; each alternative is a
list of steps, and each step matches ONE token:

    {"surface": "もの"}        exact surface
    {"suffix": "まみれ"}       surface ends with this (for words UniDic
                                keeps whole, like 泥まみれ)
    {"lemma": "かかわる"}      dictionary form (any conjugation)
    {"text": ["で", "だ"]}     any of surface/lemma/readings is listed
                                (what derive() produces)
    {"pos": "Verb"}            English part of speech
    {"pos2": "接続助詞"}        UniDic's finer class (から "because" vs から "from")
    {"optional": true}         may be skipped

Matches must start and end on token boundaries, so ながら never fires inside
a longer word. When a grammar point has no hand-written `match`, one is
derived from its pattern text (see derive), then checked against its own
example sentence by the importer's tests.
"""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from typing import Any

from .tokens import Token, tokenize

Step = dict[str, Any]


@dataclass
class GrammarHit:
    grammar_id: str
    start: int          # character offsets in the text
    end: int
    token_start: int    # token index range [start, end)
    token_end: int

    def to_dict(self) -> dict:
        return asdict(self)


def expand_pattern(pattern: str) -> list[str]:
    """'～ながら(も)' → ['ながら', 'ながらも'];  'を通じて／を通して' → both."""
    out: list[str] = []
    for alt in re.split(r"[／/・]", pattern):
        alt = alt.replace("～", "").replace("〜", "").strip()
        if not alt:
            continue
        m = re.search(r"[(（]([^)）]+)[)）]", alt)
        if m:
            bare = alt[:m.start()] + alt[m.end():]
            full = alt[:m.start()] + m.group(1) + alt[m.end():]
            out.extend(x for x in (bare, full) if x)
        else:
            out.append(alt)
    seen, uniq = set(), []
    for x in out:
        if x not in seen:
            seen.add(x)
            uniq.append(x)
    return uniq


def _forms(t: Token) -> list[str]:
    return sorted({t.surface, t.lemma, t.reading, t.lemma_reading} - {""})


def derive(pattern: str) -> list[list[Step]]:
    """Turn pattern text into token steps by tokenising it.

    Each derived step is {"text": [...]}: the token's surface, dictionary
    form and both readings. A text token matches if ANY of its own forms is
    in that list, so:
      いかない  also finds いかなかった   (same dictionary form)
      にかんして also finds に関して      (same reading)
      おかげで  finds the particle で, although で alone tokenises as だ
    """
    alts = []
    for text in expand_pattern(pattern):
        steps: list[Step] = [{"text": _forms(t)} for t in tokenize(text)]
        if steps:
            alts.append(steps)
    return alts


READING_MATCH_POS = {"Verb", "Adjective", "Auxiliary"}


def _text_forms(tok: Token) -> set[str]:
    """What a text token may match by. Readings only count for conjugating words
    (関して ↔ かんして); for nouns they cause false hits (生 read せい ≠ ～せいで,
    上 read うえ ≠ ～うえに)."""
    forms = {tok.surface, tok.lemma}
    if tok.pos in READING_MATCH_POS:
        forms |= {tok.reading, tok.lemma_reading}
    return forms - {""}


def _step_ok(step: Step, tok: Token) -> bool:
    if "text" in step and not set(step["text"]) & _text_forms(tok):
        return False
    if "suffix" in step and not tok.surface.endswith(step["suffix"]):
        return False
    if "surface" in step and tok.surface != step["surface"]:
        return False
    if "lemma" in step and tok.lemma != step["lemma"]:
        return False
    if "pos" in step and tok.pos != step["pos"]:
        return False
    if "pos2" in step and (len(tok.pos_detail) < 2 or tok.pos_detail[1] != step["pos2"]):
        return False
    return True


def _match_at(steps: list[Step], toks: list[Token], i: int) -> int | None:
    """Return the end token index if steps match starting at i."""
    if not steps:
        return i
    step, rest = steps[0], steps[1:]
    if i < len(toks) and _step_ok(step, toks[i]):
        end = _match_at(rest, toks, i + 1)
        if end is not None:
            return end
    if step.get("optional"):
        return _match_at(rest, toks, i)
    return None


def find(tokens: list[Token], grammar: list[dict]) -> list[GrammarHit]:
    """grammar: content Grammar entries ({id, pattern, match?})."""
    hits: list[GrammarHit] = []
    for g in grammar:
        alts = g.get("match") or derive(g["pattern"])
        taken: set[int] = set()
        for i in range(len(tokens)):
            if i in taken:
                continue
            best = None
            for steps in alts:
                end = _match_at(steps, tokens, i)
                if end is not None and end > i and (best is None or end > best):
                    best = end
            if best is not None:
                hits.append(GrammarHit(g["id"], tokens[i].start, tokens[best - 1].end, i, best))
                taken.update(range(i, best))
    # a hit strictly inside a longer one is part of it (こそ in からこそ)
    hits = [h for h in hits if not any(
        o is not h and o.start <= h.start and h.end <= o.end and (o.end - o.start) > (h.end - h.start)
        for o in hits)]
    hits.sort(key=lambda h: (h.start, -(h.end - h.start)))
    return hits


def find_in_text(text: str, grammar: list[dict]) -> list[GrammarHit]:
    return find(tokenize(text), grammar)
