# Where the study content comes from

Natsu's **code** is MIT-licensed (see `/LICENSE`). The **content** in this folder
comes from several sources, each under its own terms. If you reuse a file,
keep its credit.

| File(s) | Source | License |
|---|---|---|
| `words.json`, `kanji.json`, `grammar.json`, `readings.json`, `listening.json`, `exam.json` | n2-dojo, by the Natsu author | MIT |
| `kotowaza.json`, `stories.json`, `grammar_more.json` | Written for Natsu (example sentences are original) | MIT |
| `words_more.json`, `phrases.json` | Momiji, by the Natsu author | MIT |
| `vocab.json` (JLPT N5–N2 vocabulary) | Jonathan Waller's JLPT lists, [tanos.co.uk/jlpt](https://www.tanos.co.uk/jlpt/), as cleaned by [open-anki-jlpt-decks](https://github.com/jamsinclair/open-anki-jlpt-decks) (Jamie Sinclair) | Word lists: [CC BY](https://creativecommons.org/licenses/by/4.0/) Jonathan Waller; cleaning: MIT |
| `kanji_jlpt.json` (JLPT N5–N2 kanji) | [KANJIDIC2](https://www.edrdg.org/wiki/index.php/KANJIDIC_Project) by the Electronic Dictionary Research and Development Group, via [kanji-data](https://github.com/davidluzgouveia/kanji-data) (David Gouveia); JLPT levels from Jonathan Waller | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) (EDRDG licence) |

Notes
- `kanji_jlpt.json` is a derivative of KANJIDIC2, so it is shared under CC BY-SA 4.0:
  changes to it must be shared under the same licence.
- kanji-data also carries WaniKani fields; those are WaniKani's own content and are **not** used.
- JLPT has published no official lists since 2010, so all N-levels are well-established estimates.
- Dictionary lookups in the app come live from [Jisho.org](https://jisho.org) (JMdict, EDRDG, CC BY-SA 4.0) and are not stored here.

Rebuild: `node scripts/import_n2dojo.mjs`, `python scripts/import_open_data.py <downloads>`,
`python scripts/import_momiji.py`, then `python scripts/build_content.py`.
