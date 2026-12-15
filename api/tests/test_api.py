import json

import pytest
from fastapi.testclient import TestClient

from natsu_api import dictionary
from natsu_api.app import app

client = TestClient(app)


def test_health_counts_content():
    r = client.get("/api/health")
    assert r.status_code == 200
    counts = r.json()["counts"]
    assert counts["words"] == 424 and counts["grammar"] == 46 and counts["kotowaza"] >= 20
    assert counts["vocab"] > 4000 and counts["kanji_jlpt"] > 800 and counts["phrases"] >= 10


def test_analyze_returns_reader_data():
    r = client.post("/api/analyze", json={"text": "勉強したものの、合格できなかった。"})
    assert r.status_code == 200
    d = r.json()
    assert d["furi"].startswith("勉強[べんきょう]")
    assert [h["grammarId"] for h in d["grammar"]] == ["g0"]
    assert d["grammarInfo"]["g0"]["pattern"] == "～ものの"
    toks = {t["surface"]: t for t in d["tokens"]}
    assert toks["合格"]["lemma"] == "合格"


def test_analyze_links_tokens_to_content_words():
    d = client.post("/api/analyze", json={"text": "経済が発展した。"}).json()
    linked = {t["surface"]: t["contentId"] for t in d["tokens"] if t["contentId"]}
    assert linked.get("経済", "").startswith("v_")


def test_text_limits():
    assert client.post("/api/analyze", json={"text": "   "}).status_code == 422
    assert client.post("/api/analyze", json={"text": "あ" * 7000}).status_code == 413


def test_furigana_endpoint():
    r = client.post("/api/furigana", json={"text": "日本語を勉強する"})
    assert r.json()["furi"] == "日本[にほん]語[ご]を勉強[べんきょう]する"


def test_content_files_and_private_ones_hidden():
    assert client.get("/api/content/kotowaza").json()[0]["id"].startswith("kw_")
    assert client.get("/api/content/src").status_code == 404
    assert client.get("/api/content/overrides").status_code == 404


def test_dict_lookup_uses_cache(monkeypatch):
    calls = []
    fake = {"data": [{"japanese": [{"word": "猫", "reading": "ねこ"}], "is_common": True,
                      "jlpt": ["jlpt-n5"], "senses": [{"english_definitions": ["cat"],
                                                       "parts_of_speech": ["Noun"]}]}]}

    def fetch(url):
        calls.append(url)
        return json.dumps(fake).encode()

    real = dictionary.lookup
    monkeypatch.setattr(dictionary, "lookup", lambda q, limit=5: real(q, limit, fetch=fetch))
    dictionary._cache.clear()
    r1 = client.get("/api/dict", params={"q": "猫"}).json()
    r2 = client.get("/api/dict", params={"q": "猫"}).json()
    assert r1 == r2 and len(calls) == 1
    e = r1["results"][0]
    assert e["word"] == "猫" and e["jlpt"] == ["5"] and e["senses"][0]["meanings"] == ["cat"]


def test_dict_unavailable_is_503(monkeypatch):
    def broken(q, limit=5):
        raise dictionary.DictionaryUnavailable("down")
    monkeypatch.setattr(dictionary, "lookup", broken)
    assert client.get("/api/dict", params={"q": "犬"}).status_code == 503


def test_cors_allows_local_web_app():
    r = client.options("/api/analyze", headers={
        "Origin": "http://localhost:5173", "Access-Control-Request-Method": "POST"})
    assert r.headers.get("access-control-allow-origin") == "http://localhost:5173"


def test_content_is_gzipped():
    r = client.get("/api/content/vocab", headers={"Accept-Encoding": "gzip"})
    assert r.headers.get("content-encoding") == "gzip"


def test_word_levels_come_from_jlpt_lists():
    d = client.post("/api/analyze", json={"text": "青い空を見る。"}).json()
    assert d["level"]["jlpt"].get("5", 0) >= 2


def test_every_question_has_exactly_one_answer_and_links_resolve():
    files = {n: client.get(f"/api/content/{n}").json() for n in
             ("stories", "readings", "listening", "exam", "words", "words_more", "vocab", "kanji",
              "kanji_jlpt", "grammar", "grammar_more", "kotowaza")}
    ids = {"word": {w["id"] for n in ("words", "words_more", "vocab") for w in files[n]},
           "kanji": {k["id"] for n in ("kanji", "kanji_jlpt") for k in files[n]},
           "grammar": {g["id"] for n in ("grammar", "grammar_more") for g in files[n]},
           "kotowaza": {k["id"] for k in files["kotowaza"]}}
    problems = []
    for r in files["stories"] + files["readings"]:
        for q in r["questions"]:
            if sum(c["correct"] for c in q["choices"]) != 1:
                problems.append(q["id"])
        for ref in r.get("related", []):
            if ref["id"] not in ids.get(ref["kind"], set()):
                problems.append(f"{r['id']} -> {ref}")
    for q in files["exam"]:
        if sum(c["correct"] for c in q["choices"]) != 1:
            problems.append(q["id"])
        for ref in q.get("tests", []):
            if ref["id"] not in ids.get(ref["kind"], set()):
                problems.append(f"{q['id']} -> {ref}")
    assert problems == []


def test_stories_cover_n5_to_n2():
    levels = {s["level"]["jlpt"] for s in client.get("/api/content/stories").json()}
    assert {5, 4, 3, 2} <= levels
