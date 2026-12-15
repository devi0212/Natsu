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
    surprises = []
    for g in grammar:
        text = furi.strip(g["examples"][0]["jp"])
        for h in nc.find_in_text(text, grammar):
            if h.grammar_id != g["id"]:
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
