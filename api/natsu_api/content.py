"""Loads content/*.json once and builds the lookups the API needs."""
from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

DEFAULT_DIR = Path(__file__).resolve().parents[2] / "content"

# Files the app may fetch through /api/content/{name}. Sources and overrides stay private.
PUBLIC = ["words", "words_more", "vocab", "kanji", "kanji_jlpt", "grammar", "grammar_more",
          "readings", "stories", "listening", "exam", "exam_sections", "kotowaza", "phrases",
          "tags", "decks"]


@dataclass
class Content:
    root: Path
    files: dict[str, list | dict] = field(default_factory=dict)
    grammar: list[dict] = field(default_factory=list)
    grammar_info: dict[str, dict] = field(default_factory=dict)
    word_levels: dict[str, int] = field(default_factory=dict)   # word -> JLPT level
    word_ids: dict[str, str] = field(default_factory=dict)      # word -> content id
    version: str = ""


def load(root: Path | None = None) -> Content:
    root = Path(root or os.environ.get("NATSU_CONTENT") or DEFAULT_DIR)
    c = Content(root=root)
    digest = hashlib.sha1()
    for name in PUBLIC:
        p = root / f"{name}.json"
        if p.exists():
            raw = p.read_bytes()
            c.files[name] = json.loads(raw.decode("utf-8"))
            digest.update(name.encode() + b"\0" + raw)
    # stable across restarts and machines: changes only when content changes
    c.version = digest.hexdigest()[:12]

    c.grammar = c.files.get("grammar", []) + c.files.get("grammar_more", [])
    c.grammar_info = {g["id"]: {"pattern": g["pattern"], "meaning": g["meaning"],
                                "group": g.get("group", ""), "jlpt": g.get("jlpt")}
                      for g in c.grammar}
    # vocab (graded N5–N2) first, so a word's level is its JLPT list level
    for name in ("vocab", "words", "words_more"):
        for w in c.files.get(name, []):
            c.word_ids.setdefault(w["word"], w["id"])
            if w.get("jlpt"):
                c.word_levels.setdefault(w["word"], w["jlpt"])
    return c


@lru_cache(maxsize=1)
def get() -> Content:
    return load()
