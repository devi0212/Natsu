"""Dictionary lookups through Jisho's public search API, with a small cache.

Jisho's API is unofficial and rate-limited by courtesy, so every result is
cached in memory and requests have a short timeout. Only the fields the app
shows are returned.
"""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import OrderedDict

JISHO = "https://jisho.org/api/v1/search/words?keyword="
USER_AGENT = "natsu-japanese-learning-app (open source)"
_cache: OrderedDict[str, tuple[float, list[dict]]] = OrderedDict()
CACHE_SIZE = 2000
CACHE_TTL_S = 7 * 24 * 3600


class DictionaryUnavailable(RuntimeError):
    pass


def _simplify(entry: dict) -> dict:
    jp = entry.get("japanese") or [{}]
    return {
        "word": jp[0].get("word") or jp[0].get("reading", ""),
        "reading": jp[0].get("reading", ""),
        "otherForms": [j.get("word") or j.get("reading") for j in jp[1:4]],
        "common": bool(entry.get("is_common")),
        "jlpt": [t.replace("jlpt-n", "") for t in entry.get("jlpt", [])],
        "senses": [{
            "meanings": s.get("english_definitions", [])[:5],
            "pos": s.get("parts_of_speech", [])[:3],
        } for s in entry.get("senses", [])[:4]],
    }


def lookup(query: str, limit: int = 5, fetch=None) -> list[dict]:
    """fetch(url) -> bytes can be injected for tests."""
    key = query.strip()
    if not key:
        return []
    hit = _cache.get(key)
    if hit and time.time() - hit[0] < CACHE_TTL_S:
        _cache.move_to_end(key)
        return hit[1][:limit]

    url = JISHO + urllib.parse.quote(key)
    try:
        if fetch:
            raw = fetch(url)
        else:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=6) as r:
                raw = r.read()
        data = json.loads(raw.decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
        raise DictionaryUnavailable(str(e)) from e

    results = [_simplify(e) for e in data.get("data", [])[:10]]
    _cache[key] = (time.time(), results)
    if len(_cache) > CACHE_SIZE:
        _cache.popitem(last=False)
    return results[:limit]
