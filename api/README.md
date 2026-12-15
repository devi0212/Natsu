# Natsu API

natsu-core over HTTP, plus the study content and dictionary lookups.

## Run locally

```bash
# once, from the repo root
python -m venv .venv
.venv/Scripts/pip install -r api/requirements.txt      # Windows (.venv/bin/pip elsewhere)

# start
cd api
../.venv/Scripts/python -m uvicorn natsu_api.app:app --reload --port 8000
```

Interactive docs: http://localhost:8000/docs

## Endpoints

| | |
|---|---|
| `GET /api/health` | status, natsu-core version, content version and counts |
| `POST /api/analyze` `{text}` | furigana, tokens (with `contentId` when the word is in the content), grammar hits + `grammarInfo`, kanji, level estimate |
| `POST /api/furigana` `{text}` | `{furi}` markup only |
| `GET /api/dict?q=&limit=` | Jisho lookup, cached; 503 when Jisho is unreachable |
| `GET /api/content` | content version + file sizes |
| `GET /api/content/{name}` | words, kanji, grammar, grammar_more, readings, stories, listening, exam, exam_sections, kotowaza, tags, decks |

## Settings (environment variables)

| | default |
|---|---|
| `NATSU_CONTENT` | `../content` |
| `NATSU_MAX_CHARS` | `6000` (longer texts get 413) |
| `NATSU_CORS` | `http://localhost:5173,http://127.0.0.1:5173` |

## Tests

```bash
cd api && ../.venv/Scripts/python -m pytest
```
