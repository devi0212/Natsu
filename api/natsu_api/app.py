"""Natsu API: natsu-core over HTTP, plus content and dictionary lookups.

Run locally:
    uvicorn natsu_api.app:app --reload --port 8000      (from the api/ folder)
"""
from __future__ import annotations

import os
from functools import lru_cache

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from pydantic import BaseModel, Field

import natsu_core as nc

from . import content as content_mod
from . import dictionary

MAX_CHARS = int(os.environ.get("NATSU_MAX_CHARS", "6000"))

app = FastAPI(title="Natsu API", version="0.1.0",
              description="Japanese analysis for learners: furigana, words, grammar points.")

origins = [o for o in os.environ.get(
    "NATSU_CORS", "http://localhost:5173,http://127.0.0.1:5173").split(",") if o]
app.add_middleware(GZipMiddleware, minimum_size=1000)
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["GET", "POST"],
                   allow_headers=["*"])


class TextIn(BaseModel):
    text: str = Field(..., description="Japanese text, plain (no furigana markup)")


def _check(text: str) -> str:
    text = text.replace("\r\n", "\n")
    if not text.strip():
        raise HTTPException(422, "text is empty")
    if len(text) > MAX_CHARS:
        raise HTTPException(413, f"text is {len(text)} characters; the limit is {MAX_CHARS}. "
                                 "Split it into parts.")
    return text


@lru_cache(maxsize=512)
def _analyze_cached(text: str) -> dict:
    c = content_mod.get()
    a = nc.analyze(text, grammar=c.grammar, word_levels=c.word_levels).to_dict()
    for t in a["tokens"]:
        t["contentId"] = c.word_ids.get(t["lemma"]) or c.word_ids.get(t["surface"])
    a["grammarInfo"] = {h["grammarId"]: c.grammar_info[h["grammarId"]]
                        for h in a["grammar"] if h["grammarId"] in c.grammar_info}
    return a


@app.get("/api/health")
def health() -> dict:
    c = content_mod.get()
    return {"ok": True, "core": nc.__version__, "content": c.version,
            "counts": {k: len(v) for k, v in c.files.items()}}


@app.post("/api/analyze")
def analyze(body: TextIn) -> dict:
    """Everything the reader screen needs, in one call."""
    return _analyze_cached(_check(body.text))


@app.post("/api/furigana")
def furigana(body: TextIn) -> dict:
    return {"furi": nc.furigana(_check(body.text))}


@app.get("/api/dict")
def dict_lookup(q: str = Query(..., min_length=1, max_length=50),
                limit: int = Query(5, ge=1, le=10)) -> dict:
    try:
        return {"query": q, "results": dictionary.lookup(q, limit)}
    except dictionary.DictionaryUnavailable:
        raise HTTPException(503, "The dictionary is not reachable right now. Try again soon.")


@app.get("/api/content")
def content_index() -> dict:
    c = content_mod.get()
    return {"version": c.version, "files": {k: len(v) for k, v in c.files.items()}}


@app.get("/api/content/{name}")
def content_file(name: str):
    c = content_mod.get()
    if name not in c.files:
        raise HTTPException(404, f"no content file '{name}'")
    return c.files[name]
