// One-off importer: n2-dojo's App.jsx data → natsu content/*.json
//
//   node scripts/import_n2dojo.mjs [path/to/n2-dojo/src/App.jsx]
//
// Ids are kept exactly as n2-dojo made them (v_society_0, n_0_3, g5, k12...)
// so progress saved in n2-dojo maps straight onto the new content.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const src = process.argv[2] || path.join(here, "..", "..", "n2-dojo", "src", "App.jsx");
const outDir = path.join(here, "..", "content");
const code = fs.readFileSync(src, "utf8");

// Pull one `const NAME = <expression>;` out of the file and evaluate it,
// including any `.map(...)` n2-dojo applies after the literal. The
// expressions only reference the colour table T (stubbed) and data
// constants grabbed earlier, which are passed in through `env`.
const env = { T: new Proxy({}, { get: () => "" }) };
function grab(name) {
  const head = `const ${name} = `;
  const i = code.indexOf(head);
  if (i < 0) throw new Error(`${name} not found in ${src}`);
  let j = i + head.length, depth = 0, k = j, inStr = null;
  for (; k < code.length; k++) {
    const c = code[k];
    if (inStr) { if (c === "\\") k++; else if (c === inStr) inStr = null; continue; }
    if (c === '"' || c === "'" || c === "`") { inStr = c; continue; }
    if (c === "[" || c === "{" || c === "(") depth++;
    else if (c === "]" || c === "}" || c === ")") depth--;
    else if (c === ";" && depth === 0) break;
  }
  const names = Object.keys(env);
  env[name] = new Function(...names, `return (${code.slice(j, k)});`)(...names.map((n) => env[n]));
  return env[name];
}

const THEMES = grab("THEMES"), CONNECTORS = grab("CONNECTORS"), PATTERNS = grab("PATTERNS");
const COMPOUNDS = grab("COMPOUNDS"), GRAMMAR = grab("GRAMMAR"), DOKKAI = grab("DOKKAI");
const CHOUKAI = grab("CHOUKAI"), KSENT = grab("KSENT"), KANJI = grab("KANJI"), MONDAI = grab("MONDAI");

const SRC = "source:n2-dojo", N2 = "jlpt:n2";
const splitGroup = (g) => { const [jp, en] = g.split(" — "); return { jp: jp.trim(), en: (en || "").trim() }; };
const tags = {};

// ------------------------------------------------------------ words
const words = [];
THEMES.forEach((th) => {
  tags[`theme:${th.key}`] = { jp: th.jp, en: th.en };
  th.words.forEach((w, i) => words.push({
    id: `v_${th.key}_${i}`, word: w[0], reading: w[1] || w[0], meaning: w[2],
    kind: "word", jlpt: 2, tags: [`theme:${th.key}`, N2, SRC], examples: [],
  }));
});
CONNECTORS.forEach((g, gi) => {
  tags[`connector:${gi}`] = splitGroup(g.group);
  g.items.forEach((it, j) => words.push({
    id: `n_${gi}_${j}`, word: it[0], reading: it[1] || it[0], meaning: it[2],
    kind: "connector", jlpt: 2, tags: [`connector:${gi}`, N2, SRC], examples: [],
  }));
});
PATTERNS.forEach((g, gi) => {
  tags[`affix:${gi}`] = { ...splitGroup(g.group), note: g.note || "" };
  g.items.forEach((it, j) => words.push({
    id: `p_${gi}_${j}`, word: it[0], reading: it[1] || it[0], meaning: it[2],
    kind: "affix", jlpt: 2, tags: [`affix:${gi}`, N2, SRC], examples: [],
  }));
});
tags["compound"] = { jp: "複合動詞", en: "Compound verbs" };
COMPOUNDS.forEach((c) => words.push({
  id: c.id, word: c.word, reading: c.reading, meaning: c.meaning,
  kind: "compound", jlpt: 2, tags: ["compound", N2, SRC], examples: [{ jp: c.ex, en: c.exEn }],
}));

const wordByText = new Map();
for (const w of words) if (!wordByText.has(w.word)) wordByText.set(w.word, w.id);

// ------------------------------------------------------------ kanji
const kanji = KANJI.map((k) => ({
  id: k.id, char: k.char,
  on: k.on === "—" ? [] : k.on.split("・"),
  kun: k.kun === "—" ? [] : k.kun.split("・"),
  meaning: k.meaning, jlpt: 2,
  keyWord: { word: k.word, reading: k.reading, meaning: k.wordMeaning, wordId: wordByText.get(k.word) || null },
  examples: k.sentence ? [{ jp: k.sentence, en: k.sentenceEn }] : [],
  tags: [N2, SRC],
}));

// ------------------------------------------------------------ grammar
const overridesPath = path.join(outDir, "overrides", "grammar_match.json");
const matchOverrides = fs.existsSync(overridesPath) ? JSON.parse(fs.readFileSync(overridesPath, "utf8")) : {};
const grammar = GRAMMAR.map((g) => ({
  id: g.id, pattern: g.pattern, meaning: g.meaning, group: g.group, jlpt: 2,
  examples: [{ jp: g.ex, en: "" }], tags: [N2, SRC],
  ...(matchOverrides[g.id] ? { match: matchOverrides[g.id] } : {}),
}));

// ------------------------------------------------------------ readings (読解)
const readings = DOKKAI.map((d) => ({
  id: d.id, kind: "exam", title: d.title, level: { jlpt: 2 },
  paragraphs: d.body.split(/\n+/).filter(Boolean),
  questions: d.qs.map((q, qi) => ({
    id: `${d.id}_q${qi}`, prompt: q.q,
    choices: q.opts.map((t, i) => ({ text: t, correct: i === q.a })),
    explanation: q.exp || "",
  })),
  tags: [N2, SRC],
}));

// ------------------------------------------------------------ listening (聴解)
const listening = CHOUKAI.map((h) => ({
  id: h.id, script: h.script, prompt: h.q,
  choices: h.opts.map((t, i) => ({ text: t, correct: i === h.a })),
  level: { jlpt: 2 }, tags: [N2, SRC],
}));

// ------------------------------------------------------------ exam questions (問題)
const SECTION = { m1: "kanji_reading", m2: "orthography", m3: "word_formation", m4: "context",
  m5: "paraphrase", m7: "grammar_form", m8: "sentence_order" };
const sections = [];
const exam = [];
for (const m of MONDAI) {
  const section = SECTION[m.key];
  if (!section) throw new Error(`unknown exam section ${m.key}`);
  sections.push({ id: section, label: m.label, instructions: m.instr, jlpt: 2 });
  m.items.forEach((it, i) => {
    const q = { id: `${m.key}_${i}`, section, jlpt: 2, explanation: it.exp || "", tags: [N2, SRC] };
    if (section === "sentence_order") {
      const ordered = it.order.map((x) => it.parts[x]);
      q.stem = { before: it.before, after: it.after, blank: true };
      q.parts = it.parts;
      q.order = it.order;
      q.star = it.star;
      q.choices = it.parts.map((p) => ({ text: p, correct: p === ordered[it.star] }));
    } else {
      const target = it.word ?? it.kana ?? null;          // underlined part
      q.stem = target ? { before: it.pre, target, after: it.post } : { before: it.pre, after: it.post, blank: true };
      q.choices = it.opts.map((t, ci) => ({ text: t, correct: ci === 0 }));  // n2-dojo stores the answer first
      const tested = section === "orthography" ? it.opts[0] : target;
      const wid = tested && wordByText.get(tested);
      const gid = section === "grammar_form" && grammar.find((g) => g.pattern.replace(/[～〜]/g, "").startsWith(it.opts[0]))?.id;
      q.tests = [...(wid ? [{ kind: "word", id: wid }] : []), ...(gid ? [{ kind: "grammar", id: gid }] : [])];
    }
    exam.push(q);
  });
}

// ------------------------------------------------------------ deck
const decks = [{
  id: "n2-dojo", title: "N2 道場", description: "JLPT N2 vocabulary, kanji, grammar, reading, listening and exam drills (from n2-dojo).",
  items: [
    ...words.map((w) => ({ kind: "word", id: w.id })),
    ...kanji.map((k) => ({ kind: "kanji", id: k.id })),
    ...grammar.map((g) => ({ kind: "grammar", id: g.id })),
  ],
  tags: [N2],
}];

// ------------------------------------------------------------ write
fs.mkdirSync(outDir, { recursive: true });
const write = (name, data) => {
  fs.writeFileSync(path.join(outDir, name), JSON.stringify(data, null, 1) + "\n", "utf8");
  console.log(`${name.padEnd(16)} ${Array.isArray(data) ? data.length : Object.keys(data).length}`);
};
write("words.json", words);
write("kanji.json", kanji);
write("grammar.json", grammar);
write("readings.json", readings);
write("listening.json", listening);
write("exam.json", exam);
write("exam_sections.json", sections);
write("tags.json", tags);
write("decks.json", decks);
const linked = exam.filter((q) => q.tests && q.tests.length).length;
console.log(`exam questions linked to a word/grammar point: ${linked}/${exam.length}`);
