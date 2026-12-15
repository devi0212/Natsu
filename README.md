# Natsu 夏

A Japanese learning app: read real Japanese with furigana, grammar and dictionary help, and study vocab, kanji, grammar, reading, listening and JLPT-style questions with spaced repetition.

Work in progress. See [docs/data-model.md](docs/data-model.md).

| Folder | What |
|---|---|
| core/ | natsu-core: Python analysis (tokens, furigana, grammar), pip package |
| api/ | Python API around natsu-core |
| web/ | React app (responsive, installable) |
| content/ | Study content as JSON |
| scripts/ | One-off tools, e.g. importing n2-dojo content |
| legacy/ | The original Streamlit versions |
