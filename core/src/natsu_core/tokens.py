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
    "私": ("わたくし", "わたし"),
    "明日": ("あす", "あした"),
}

# Readings that depend on the neighbouring token.
# (surfaces of a token run, index of the token to fix, new reading)
_SEQUENCE_READINGS = [
    (("富士", "山"), 1, "さん"),
    (("和", "菓子"), 1, "がし"),
    (("一", "期", "一会"), 1, "ご"),
    (("何", "も"), 0, "なに"),
    (("社会", "人"), 1, "じん"),
]

# Counters that change the NUMBER's reading instead (o'clock: よじ, しちじ, くじ).
_NUMBER_BEFORE = {"時": {4: "よ", 7: "しち", 9: "く"},      # 四時 よじ
                  "月": {4: "し", 7: "しち", 9: "く"}}      # 四月 しがつ (a month's name)
_NUM_FORMS = {4: ("よん", "し"), 7: ("なな", "しち"), 9: ("きゅう", "く")}

# Counter sound changes. For each counter: the counter's reading after a number
# ending in 1/3/4/6/8/10, and which of those numbers become small-っ (いっ, ろっ…).
_NUM_LAST = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9, "十": 10}
_SOKUON = {1: ("いち", "いっ"), 6: ("ろく", "ろっ"), 8: ("はち", "はっ"), 10: ("じゅう", "じゅっ")}
_NUM_READING = {1: "いち", 2: "に", 3: "さん", 4: "よん", 5: "ご", 6: "ろく", 7: "なな", 8: "はち", 9: "きゅう", 10: "じゅう"}
_COUNTER_BASE = {"匹": "ひき", "本": "ほん", "杯": "はい", "分": "ふん", "回": "かい", "個": "こ",
                 "階": "かい", "軒": "けん", "冊": "さつ", "歳": "さい", "足": "そく",
                 "か月": "かげつ", "ヶ月": "かげつ", "カ月": "かげつ", "ヵ月": "かげつ"}
_COUNTERS: dict[str, tuple[dict[int, str], set[int]]] = {
    #        counter reading by number                       numbers that take っ
    "匹": ({1: "ぴき", 3: "びき", 6: "ぴき", 8: "ぴき", 10: "ぴき"}, {1, 6, 8, 10}),
    "本": ({1: "ぽん", 3: "ぼん", 6: "ぽん", 8: "ぽん", 10: "ぽん"}, {1, 6, 8, 10}),
    "杯": ({1: "ぱい", 3: "ばい", 6: "ぱい", 8: "ぱい", 10: "ぱい"}, {1, 6, 8, 10}),
    "分": ({1: "ぷん", 3: "ぷん", 4: "ぷん", 6: "ぷん", 8: "ぷん", 10: "ぷん"}, {1, 6, 8, 10}),
    "回": ({}, {1, 6, 8, 10}),
    "個": ({}, {1, 6, 8, 10}),
    "階": ({3: "がい"}, {1, 6, 8, 10}),
    "軒": ({3: "げん"}, {1, 6, 8, 10}),
    "冊": ({}, {1, 8, 10}),
    "歳": ({}, {1, 8, 10}),
    "足": ({3: "ぞく"}, {1, 8, 10}),
    **{k: ({}, {1, 6, 8, 10}) for k in ("か月", "ヶ月", "カ月", "ヵ月")},   # 一か月 いっかげつ
}


def _retoken(t: "Token", reading: str) -> None:
    t.reading = reading
    t.furi = furi.to_markup(furi.align(t.surface, reading)) if reading != t.surface else t.surface


def _fix_sequences(toks: list["Token"]) -> None:
    for seq, idx, new in _SEQUENCE_READINGS:
        n = len(seq)
        for i in range(len(toks) - n + 1):
            if tuple(t.surface for t in toks[i:i + n]) == seq:
                _retoken(toks[i + idx], new)
    # one token that is number + counter (UniDic reads 三本 as the surname みもと)
    for t in toks:
        s = t.surface
        if len(s) == 2 and s[0] in _NUM_LAST and s[1] in _COUNTERS:
            n = _NUM_LAST[s[0]]
            num = _NUM_READING[n]
            counter_readings, sokuon = _COUNTERS[s[1]]
            if n in sokuon:
                num = _SOKUON[n][1]
            _retoken(t, num + counter_readings.get(n, _COUNTER_BASE[s[1]]))
    for i, t in enumerate(toks):
        nxt = toks[i + 1] if i + 1 < len(toks) else None
        before = toks[i - 1] if i else None
        # 何か → なにか (but 何か月 stays なんかげつ)
        if t.surface == "何" and nxt and nxt.surface == "か" and t.reading == "なん":
            after = toks[i + 2] if i + 2 < len(toks) else None
            if not (after and after.surface == "月"):
                _retoken(t, "なに")
        # 一日 is ついたち only as a date (四月一日); otherwise いちにち
        if t.surface == "一日" and t.reading == "ついたち" and not (before and before.surface.endswith("月")):
            _retoken(t, "いちにち")
    for i in range(1, len(toks)):
        prev, cur = toks[i - 1], toks[i]
        if prev.end != cur.start:
            continue
        last = prev.surface[-1] if prev.surface else ""
        # 四時 よじ, 七時 しちじ, 九時 くじ
        if cur.surface in _NUMBER_BEFORE and last in _NUM_LAST:
            n = _NUM_LAST[last]
            new = _NUMBER_BEFORE[cur.surface].get(n)
            if new:
                for form in _NUM_FORMS[n]:
                    if prev.reading.endswith(form):
                        _retoken(prev, prev.reading[: -len(form)] + new)
                        break
            continue
        # 日曜日, 金曜日 …: 日 after ～曜 is び
        if cur.surface == "日" and prev.surface.endswith("曜") and cur.reading == "ひ":
            _retoken(cur, "び")
            continue
        rule = _COUNTERS.get(cur.surface)
        if not rule or not prev.surface or prev.surface[-1] not in _NUM_LAST:
            continue
        n = _NUM_LAST[prev.surface[-1]]
        counter_readings, sokuon = rule
        _retoken(cur, counter_readings.get(n, _COUNTER_BASE[cur.surface]))
        if n == 4 and prev.reading.endswith("し"):
            _retoken(prev, prev.reading[:-1] + "よん")
        elif n == 9 and prev.reading.endswith("く") and not prev.reading.endswith("きゅう"):
            _retoken(prev, prev.reading[:-1] + "きゅう")
        if n in sokuon:
            plain, small = _SOKUON[n]
            if prev.reading.endswith(plain):
                _retoken(prev, prev.reading[: -len(plain)] + small)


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
    _fix_sequences(out)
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
