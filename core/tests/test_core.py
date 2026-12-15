import json
from pathlib import Path

import pytest

import natsu_core as nc
from natsu_core import furi

CONTENT = Path(__file__).resolve().parents[2] / "content"


# ------------------------------------------------------------ markup

@pytest.mark.parametrize("surface,reading,expected", [
    ("取り組ん", "とりくん", "取[と]り組[く]ん"),
    ("環境", "かんきょう", "環境[かんきょう]"),
    ("今日", "きょう", "今日[きょう]"),                  # irregular: one run, one reading
    ("食べる", "タベル", "食[た]べる"),                    # katakana reading
    ("ひらがな", "ひらがな", "ひらがな"),
    ("出来上がっ", "できあがっ", "出来上[できあ]がっ"),
])
def test_align(surface, reading, expected):
    assert furi.to_markup(furi.align(surface, reading)) == expected


def test_markup_round_trip():
    m = "環境[かんきょう]問題[もんだい]に取[と]り組[く]む"
    assert furi.to_markup(furi.parse(m)) == m
    assert furi.strip(m) == "環境問題に取り組む"
    assert furi.reading_of(m) == "かんきょうもんだいにとりくむ"


# ------------------------------------------------------------ tokens / furigana

def test_furigana_matches_handwritten_content():
    assert nc.furigana("環境問題に真剣に取り組んでいる。") == \
        "環境[かんきょう]問題[もんだい]に真剣[しんけん]に取[と]り組[く]んでいる。"
    assert nc.furigana("振り返ると感慨深い。") == "振[ふ]り返[かえ]ると感慨[かんがい]深[ぶか]い。"


@pytest.mark.parametrize("text,expected", [
    ("一匹", "一[いっ]匹[ぴき]"), ("三匹", "三[さん]匹[びき]"), ("六本", "六[ろっ]本[ぽん]"),
    ("五本", "五[ご]本[ほん]"), ("三十分", "三十[さんじゅっ]分[ぷん]"), ("四分", "四[よん]分[ぷん]"),
    ("一回", "一[いっ]回[かい]"), ("三階", "三[さん]階[がい]"), ("十杯", "十[じゅっ]杯[ぱい]"),
    ("九回", "九[きゅう]回[かい]"),
])
def test_counter_readings(text, expected):
    assert nc.furigana(text) == expected


@pytest.mark.parametrize("text,expected", [
    ("私は", "私[わたし]は"), ("明日", "明日[あした]"), ("日曜日", "日曜[にちよう]日[び]"),
    ("富士山", "富士[ふじ]山[さん]"), ("何も", "何[なに]も"), ("何と", "何[なん]と"),
    ("和菓子", "和[わ]菓子[がし]"), ("一期一会", "一[いち]期[ご]一会[いちえ]"),
    ("七時", "七[しち]時[じ]"), ("九時", "九[く]時[じ]"), ("四時", "四[よ]時[じ]"), ("三時", "三[さん]時[じ]"),
    ("一か月", "一[いっ]か月[げつ]"), ("三か月", "三[さん]か月[げつ]"),
    ("何かできる", "何[なに]かできる"), ("誰かの一日", "誰[だれ]かの一日[いちにち]"),
    ("四月一日", "四[し]月[がつ]一日[ついたち]"), ("七月", "七[しち]月[がつ]"), ("六か月", "六[ろっ]か月[げつ]"), ("社会人", "社会[しゃかい]人[じん]"),
])
def test_context_readings(text, expected):
    assert nc.furigana(text) == expected


def test_nihon_not_nippon():
    assert nc.furigana("日本語を勉強する") == "日本[にほん]語[ご]を勉強[べんきょう]する"
    assert nc.furigana("日本に行く").startswith("日本[にほん]")


def test_iu_is_written_i():
    assert "言[い]う" in nc.furigana("猿も木から落ちるって言うでしょう。")
    assert "言[い]った" in nc.furigana("と言った。")


def test_tokens_have_offsets_and_dictionary_forms():
    text = "勉強したものの、合格できなかった。"
    toks = nc.tokenize(text)
    assert all(text[t.start:t.end] == t.surface for t in toks)
    assert [t.lemma for t in toks if t.surface == "し"] == ["する"]   # not 為る
    assert nc.tokenize("パン")[0].lemma == "パン"                       # not パン-pao


def test_furigana_keeps_spaces_and_newlines():
    text = "今日は\n晴れ です。"
    assert furi.strip(nc.furigana(text)) == text


# ------------------------------------------------------------ grammar

def test_expand_pattern():
    assert nc.expand_pattern("～ながら(も)") == ["ながら", "ながらも"]
    assert nc.expand_pattern("～を通じて／を通して") == ["を通じて", "を通して"]


def test_derived_match_handles_kana_kanji_and_conjugation():
    g = [{"id": "x", "pattern": "～にかんして"}]
    assert nc.find_in_text("事件に関して報道された。", g)
    g = [{"id": "y", "pattern": "～わけにはいかない"}]
    assert nc.find_in_text("休むわけにはいかなかった。", g)


def test_nested_hit_is_dropped():
    g = [{"id": "kara", "pattern": "～からこそ"}, {"id": "koso", "pattern": "～こそ"}]
    hits = nc.find_in_text("努力したからこそ成功した。", g)
    assert [h.grammar_id for h in hits] == ["kara"]


def test_no_match_inside_unrelated_words():
    g = [{"id": "nagara", "pattern": "～ながら"}]
    assert not nc.find_in_text("中村さんが来た。", g)
    assert nc.find_in_text("音楽を聞きながら勉強する。", g)


def _all_grammar():
    out = []
    for name in ("grammar.json", "grammar_more.json"):
        p = CONTENT / name
        if p.exists():
            out += json.loads(p.read_text(encoding="utf-8"))
    return out


@pytest.mark.skipif(not (CONTENT / "grammar.json").exists(), reason="run the importer first")
def test_every_grammar_point_is_found_in_its_own_example():
    grammar = _all_grammar()
    missing = [g["id"] + " " + g["pattern"] for g in grammar
               if not nc.find_in_text(furi.strip(g["examples"][0]["jp"]), [g])]
    assert missing == []


@pytest.mark.skipif(not (CONTENT / "grammar.json").exists(), reason="run the importer first")
def test_examples_have_no_surprise_grammar_hits():
    grammar = _all_grammar()
    levels = {g["id"]: g.get("jlpt") for g in grammar}
    surprises = []
    for g in grammar:
        text = furi.strip(g["examples"][0]["jp"])
        allowed = {g["id"], *g["examples"][0].get("also", [])}
        level = g.get("jlpt") or 1
        for h in nc.find_in_text(text, grammar):
            # harder sentences naturally contain easier grammar (N2 examples use ～ている)
            if h.grammar_id in allowed or (levels.get(h.grammar_id) or 1) > level:
                continue
            surprises.append((g["pattern"], h.grammar_id, text[h.start:h.end]))
    assert surprises == []


# ------------------------------------------------------------ analyze

def test_analyze_shape():
    a = nc.analyze("多くの人は思いがちだ。", grammar=[{"id": "g", "pattern": "～がち"}],
                   word_levels={"人": 5, "思う": 5})
    d = a.to_dict()
    assert d["furi"] == "多[おお]くの人[ひと]は思[おも]いがちだ。"
    assert d["kanji"] == ["多", "人", "思"]
    assert d["grammar"][0]["grammarId"] == "g"
    assert d["tokens"][0]["lemmaReading"]
    assert d["level"]["jlpt"] == {"5": 2} and d["level"]["unknown"] >= 1


@pytest.mark.skipif(not (CONTENT / "grammar_more.json").exists(), reason="run build_content first")
@pytest.mark.parametrize("text,not_expected", [
    ("座席の上に財布があった。", "～うえに"),        # location, not "moreover"
    ("大学生だった。", "～せいで"),                  # 生 is read せい, but it is not せい "because of"
    ("店の前には長い列ができた。", "～前に"),        # in front of, not "before doing"
    ("アルバイトを始めた。", "～をはじめ(として)／をはじめとする"),
    ("でも、金魚は逃げた。", "～ても"),              # sentence-initial でも "but"
])
def test_known_false_matches_stay_fixed(text, not_expected):
    grammar = _all_grammar()
    names = {g["id"]: g["pattern"] for g in grammar}
    assert not_expected not in [names[h.grammar_id] for h in nc.find_in_text(text, grammar)]
