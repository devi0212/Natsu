"""Tokenising with fugashi + UniDic, into plain dataclasses."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from functools import lru_cache

from . import furi

POS_EN = {
    "名詞": "Noun", "動詞": "Verb", "形容詞": "Adjective", "形状詞": "Na-adjective",
    "副詞": "Adverb", "助詞": "Particle", "助動詞": "Auxiliary", "感動詞": "Interjection",
    "接続詞": "Conjunction", "連体詞": "Pre-noun", "代名詞": "Pronoun", "接頭辞": "Prefix",
    "接尾辞": "Suffix", "記号": "Symbol", "補助記号": "Punctuation", "空白": "Space",
}
CONTENT_POS = {"名詞", "動詞", "形容詞", "形状詞", "副詞", "代名詞", "連体詞", "感動詞", "接続詞"}


@dataclass
class Token:
    surface: str
    lemma: str          # dictionary form as written: 取り組む, する (not 為る)
    reading: str        # hiragana reading of the surface
    lemma_reading: str  # hiragana reading of the dictionary form
    pos: str            # English part of speech
    pos_detail: list[str] = field(default_factory=list)   # raw UniDic pos1-4
    conj: str = ""      # conjugation type/form, e.g. 五段-マ行/連用形-撥音便
    furi: str = ""      # markup for this token
    start: int = 0
    end: int = 0

    @property
    def is_content(self) -> bool:
        return bool(self.pos_detail) and self.pos_detail[0] in CONTENT_POS

    def to_dict(self) -> dict:
        return asdict(self)


@lru_cache(maxsize=1)
def _tagger():
    import fugashi  # imported lazily so the markup helpers work without it
    return fugashi.Tagger()


def _f(feature, name: str) -> str:
    v = getattr(feature, name, None)
    return "" if v in (None, "*") else str(v)


# UniDic picks a valid reading that isn't the one learners expect.
# surface -> (UniDic's reading, the usual one)
_LEARNER_READINGS = {
    "日本": ("にっぽん", "にほん"),
}


def _fix_reading(lemma: str, surface: str, reading: str) -> str:
    """UniDic gives some readings as pronounced, not as written in furigana."""
    if lemma == "言う" and surface.startswith("言") and reading.startswith("ゆ"):
        return "い" + reading[1:]           # 言う is furigana'd いう, though said ゆう
    fix = _LEARNER_READINGS.get(surface)
    if fix and reading == fix[0]:
        return fix[1]
    return reading


def tokenize(text: str) -> list[Token]:
    out: list[Token] = []
    pos = 0
    for w in _tagger()(text):
        surface = w.surface
        start = text.find(surface, pos)
        if start < 0:
            start = pos
        pos = start + len(surface)
        f = w.feature
        p1 = _f(f, "pos1")
        reading = furi.kata_to_hira(_f(f, "kana")) or surface
        base = _f(f, "orthBase") or _f(f, "lemma") or surface
        base = base.split("-")[0]           # パン-pao → パン
        reading = _fix_reading(base, surface, reading)
        out.append(Token(
            surface=surface,
            lemma=base,
            reading=reading,
            lemma_reading=furi.kata_to_hira(_f(f, "kanaBase")) or reading,
            pos=POS_EN.get(p1, p1 or "Unknown"),
            pos_detail=[x for x in (p1, _f(f, "pos2"), _f(f, "pos3"), _f(f, "pos4")) if x],
            conj="/".join(x for x in (_f(f, "cType"), _f(f, "cForm")) if x),
            furi=furi.to_markup(furi.align(surface, reading)) if reading != surface else surface,
            start=start,
            end=pos,
        ))
    return out


def furigana(text: str) -> str:
    """Plain text → furigana markup, keeping all whitespace and punctuation."""
    out, last = [], 0
    for t in tokenize(text):
        out.append(text[last:t.start])
        out.append(t.furi)
        last = t.end
    out.append(text[last:])
    return "".join(out)
