# Natsu — Data Model (v0.2)

Natsu is an all-round Japanese learning app, not only a JLPT trainer:
**natsu** (read real Japanese: furigana, grammar, dictionary, AI)
+ **n2-dojo** (vocab, kanji, grammar, reading, listening, exam drills)
+ **kotowaza**, **graded stories**, and whatever decks come next.

JLPT is one label among others. Every content item can carry `jlpt`, but
nothing requires it; levels and topics come from `Level` and `tags`.

### Content files (generated — edit the sources, then rebuild)

| File | Made by | From |
|---|---|---|
| words, kanji, grammar, readings, listening, exam, exam_sections, tags, decks | `node scripts/import_n2dojo.mjs` | n2-dojo `App.jsx` + `content/overrides/` |
| kotowaza, stories | `python scripts/build_content.py` | `content/src/*.json` (furigana added by natsu-core; hand-written markup wins) |

Three kinds of data, kept strictly apart:

| Layer | Where it lives | Who changes it |
|---|---|---|
| **Content** — the study material | `content/*.json` in the repo, served as static files | contributors, via pull request |
| **Analysis** — what natsu-core says about a text | computed by the Python API, cached in the browser | nobody (derived) |
| **Learner data** — your cards, reviews, texts, XP | the browser (IndexedDB), export/import as one JSON file | you |

No accounts and no server database, so hosting stays free and your data stays yours.

---

## 0. One text format everywhere: furigana markup

```
環境[かんきょう]問題[もんだい]に取[と]り組[く]む
```
`漢字[よみ]` puts the reading over the kanji run just before it. This is n2-dojo's
format, kept because it is easy to type by hand in JSON. natsu-core **outputs the same
markup**, so hand-written content and analysed user texts render through one component.
Type: `Furi = string`.

---

## 1. Content (static, versioned)

Every content item has a stable `id` that never changes: learner data points at it.

```ts
type JLPT = 5 | 4 | 3 | 2 | 1;

// A level that works without JLPT. stage is the main scale; jlpt is a hint.
interface Level {
  stage: "beginner" | "elementary" | "intermediate" | "upper" | "advanced";
  jlpt?: JLPT;
}

type ContentRef = {
  kind: "word" | "kanji" | "grammar" | "kotowaza" | "reading" | "listening";
  id: string;
};

// Tags are "namespace:value": theme:food, jlpt:n2, source:n2-dojo, connector:0…
// tags.json gives display names: { "theme:society": { jp: "社会・経済", en: "Society & Economy" } }

interface Deck {              // a named collection to study, across content types
  id: string; title: string; description: string;
  items: ContentRef[]; tags: string[];
}

interface Example { jp: Furi; en: string; }

// vocab + connectors + affix patterns + compound verbs → one entity
interface Word {
  id: string;                 // "w_shakai"
  word: string;               // 社会
  reading: string;            // しゃかい
  meaning: string;
  kind: "word" | "connector" | "affix" | "compound";
  jlpt?: JLPT;
  tags: string[];             // themes: ["society"], connector group: ["contrast"]
  note?: string;              // e.g. "main point often follows"
  examples: Example[];
}

interface Kanji {
  id: string;                 // "k0"
  char: string;
  on: string[]; kun: string[];
  meaning: string;
  jlpt?: JLPT;
  keyWord: { word: string; reading: string; meaning: string; wordId: string | null };
  examples: Example[];
  tags: string[];
}

interface Kotowaza {          // proverbs and 四字熟語
  id: string;                 // "kw_saru"
  text: Furi;                 // readings hand-written: old readings like 蛙[かわず]
  literal: string;            // word-for-word meaning
  meaning: string;            // what it actually means
  equivalent?: string;        // closest English saying
  example: Example;
  tags: string[];             // kotowaza, yojijukugo, theme:animals…
}

// ONE grammar entity serves both studying AND detecting grammar in your own texts
interface Grammar {
  id: string;                 // "g_monono"
  pattern: string;            // ～ものの
  meaning: string;
  group: string;              // 逆接・譲歩 Contrast
  jlpt?: JLPT;
  examples: Example[];
  match?: TokenPattern[];     // how natsu-core finds it in real text (see §2)
}

interface Choice { text: Furi; correct: boolean; why?: string; }

interface Reading {           // stories AND exam passages (読解)
  id: string;
  kind: "story" | "exam" | "article";
  title: Furi; titleEn?: string;
  level: Level | { jlpt: JLPT };
  paragraphs: Furi[];
  questions: { id: string; prompt: Furi; choices: Choice[]; explanation?: string }[];
  related?: ContentRef[];     // e.g. the story that teaches 急がば回れ
  tags: string[];
}

interface Listening {         // 聴解 (browser TTS now, recorded audio later)
  id: string; script: Furi; prompt: Furi; choices: Choice[];
  voices?: { speaker: string; line: Furi }[];   // for two-person dialogues
  audio?: string;
}

interface ExamQuestion {      // 問題1–8, JLPT format
  id: string;                 // "m1_0"
  section: "kanji_reading" | "orthography" | "word_formation" | "context"
         | "paraphrase" | "usage" | "grammar_form" | "sentence_order" | "text_grammar";
  stem: { before: string; target?: string; after: string; blank?: boolean };
  // target = underlined part; blank = （　） to fill
  choices: Choice[];
  parts?: string[]; order?: number[]; star?: number;   // sentence_order (★) only
  jlpt: JLPT;
  explanation: string;
  tests?: ContentRef[];       // which word/grammar it checks → mistakes feed the SRS
}
```

**Why `correct: boolean` on choices instead of `a: 0`:** shuffling can't break the answer,
and every wrong choice can carry its own `why`.

---

## 2. Analysis (natsu-core, Python)

```ts
interface Token {
  surface: string;            // 取り組ん
  lemma: string;              // 取り組む
  reading: string;            // とりくん
  pos: string;                // Verb
  posDetail: string[];        // raw UniDic fields, for grammar matching
  furi: Furi;                 // 取[と]り組[く]ん
  start: number; end: number; // character offsets in the source text
}

interface TokenPattern {      // one step of a grammar match = one token
  surface?: string;           // exact surface
  suffix?: string;            // surface ends with (泥まみれ is one token)
  lemma?: string;             // dictionary form, any conjugation
  text?: string[];            // any of surface/lemma/readings (what derive() makes)
  pos?: string;
  optional?: boolean;
}
// Grammar without `match` gets one derived from its pattern text, so
// ～にかんして also finds に関して and ～わけにはいかない finds いかなかった.
// Hand-written rules live in content/overrides/grammar_match.json.

interface GrammarHit { grammarId: string; start: number; end: number; tokenIdx: [number, number]; }

interface Analysis {
  textHash: string;           // cache key
  coreVersion: string;        // re-analyse when natsu-core improves
  tokens: Token[];
  grammar: GrammarHit[];
  kanji: string[];            // unique, in order of appearance
  furi: Furi;                 // the whole text with readings
  level: { jlpt: Partial<Record<JLPT, number>>; unknown: number };   // how hard is this text?
}
```

Matching grammar on **tokens** (lemma + POS) instead of regex on raw text stops false
matches like ように inside 同じように.

---

## 3. Learner data (IndexedDB)

```ts
// Anything you can review: content you study, or a word you found while reading
interface Card {
  id: string;
  source:
    | { type: "content"; ref: ContentRef }
    | { type: "mined"; word: string; reading: string; meaning: string;
        context: Furi; textId: string };     // the sentence you found it in
  direction: "recognise" | "recall";        // 日本語→English, or English→日本語
  fsrs: {                                   // FSRS scheduler state
    due: string; stability: number; difficulty: number;
    reps: number; lapses: number;
    state: "new" | "learning" | "review" | "relearning";
    lastReview?: string;
  };
  suspended: boolean;
  createdAt: string;
}

interface Review {            // append-only history: stats, graphs, re-tuning FSRS
  id: string; cardId: string; at: string;
  rating: 1 | 2 | 3 | 4;      // again / hard / good / easy
  elapsedDays: number; scheduledDays: number; durationMs: number;
}

interface Answer {            // every quiz / passage / listening / exam question
  id: string; at: string;
  itemId: string;             // ExamQuestion / Reading question / Listening id
  correct: boolean;
  chosen: string;
  tests?: ContentRef[];       // a wrong answer can add or boost a Card
}

interface MyText {            // the reader library: things you pasted, uploaded or photographed
  id: string; title: string;
  source: "paste" | "pdf" | "image" | "url";
  body: string;
  analysis?: Analysis;        // cached
  createdAt: string; lastOpened: string;
  progress?: number;          // 0..1, how far you've read
}

interface AIResult {          // cached AI output (translations, explanations, mnemonics)
  id: string; kind: "translate" | "explain" | "mnemonic" | "kanji_breakdown";
  inputHash: string; model: string; text: string;
  verified: boolean;          // passed vetloop checks
  createdAt: string;
}

interface Profile {           // one row
  xp: number; streak: number; lastStudy: string;
  dailyGoal: number;
  targetLevel: JLPT;
  examDate?: string;          // was hard-coded 2026-07-05 in n2-dojo
  settings: {
    furigana: "always" | "unknown_only" | "never";   // unknown_only = hide readings you know
    theme: "shoujo" | "shoujo_night";
    tts: { voice?: string; rate: number };
    groqKey?: string;         // optional: your own key, kept only in this browser
  };
  schemaVersion: number;      // for migrating saved data
}
```

### Rules that tie it together
1. **XP comes from `Review` and `Answer`.** Streak and level are recomputed from the
   history, so they can't drift out of sync.
2. **Mistakes become study.** A wrong `Answer` whose `tests` points at a word or grammar
   point creates that `Card`, or brings it due sooner.
3. **Reading becomes study.** Tap a word in `MyText` → a "mined" `Card` that keeps the real
   sentence you met it in.
4. **"unknown_only" furigana** uses your cards: readings disappear as you learn words.
5. **Export = one JSON file** with every learner store + `schemaVersion`. Import migrates old versions.

---

## 4. Moving n2-dojo's content over (done: scripts/import_n2dojo.mjs)

| n2-dojo | count | becomes |
|---|---|---|
| THEMES (vocab) | 288 in 12 themes | `Word kind:"word"`, theme → tag |
| CONNECTORS | 58 | `Word kind:"connector"`, group → tag + note |
| PATTERNS | 53 | `Word kind:"affix"` |
| COMPOUNDS | 25 | `Word kind:"compound"` + example |
| GRAMMAR | 46 | `Grammar` (+ `match` rules added by hand) |
| KANJI + KSENT | 103 + 89 sentences | `Kanji` + examples |
| DOKKAI | 5 passages, 10 questions | `Reading kind:"exam"` |
| CHOUKAI | 4 | `Listening` |
| MONDAI | 72 questions in 7 sections | `ExamQuestion` |
| `known` sets | — | existing cards, imported as already reviewed |

A one-off script pulls these out of `App.jsx` into `content/*.json`, so nothing is retyped.
