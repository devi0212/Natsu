// Loads study content from the API once, caches it in IndexedDB by version,
// and falls back to the cache when offline.
import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from 'react'
import type { CardSource, ContentBundle, ContentRef, Example, Furi, Grammar, Kanji, Kotowaza, Phrase, Reading, StudyCard, Word } from '../types'
import { api } from './api'
import { db } from './db'

const FILES = ['words', 'words_more', 'vocab', 'kanji', 'kanji_jlpt', 'grammar', 'grammar_more', 'readings',
  'stories', 'listening', 'exam', 'exam_sections', 'kotowaza', 'phrases', 'tags', 'decks'] as const

async function loadBundle(): Promise<{ bundle: ContentBundle; offline: boolean }> {
  const d = await db()
  const cached = (await d.get('kv', 'content')) as ContentBundle | undefined
  try {
    const { version } = await api.contentIndex()
    if (cached?.version === version) return { bundle: cached, offline: false }
    const parts = await Promise.all(FILES.map((f) => api.contentFile<unknown>(f).catch(() => [])))
    const bundle = Object.fromEntries(FILES.map((f, i) => [f, parts[i]])) as unknown as ContentBundle
    bundle.version = version
    await d.put('kv', bundle, 'content')
    return { bundle, offline: false }
  } catch (e) {
    if (cached) return { bundle: cached, offline: true }
    throw e
  }
}

export interface Lookup {
  bundle: ContentBundle
  offline: boolean
  word: Map<string, Word>
  kanji: Map<string, Kanji>
  grammar: Map<string, Grammar>
  kotowaza: Map<string, Kotowaza>
  reading: Map<string, Reading>
  allGrammar: Grammar[]
  allReadings: Reading[]
  allWords: Word[]
  allKanji: Kanji[]
  phrases: Phrase[]
}

const Ctx = createContext<{ data: Lookup | null; error: string | null }>({ data: null, error: null })

export function ContentProvider({ children }: { children: ReactNode }) {
  const [state, setState] = useState<{ bundle: ContentBundle; offline: boolean } | null>(null)
  const [error, setError] = useState<string | null>(null)
  useEffect(() => {
    loadBundle().then(setState).catch((e: Error) => setError(e.message))
  }, [])
  const data = useMemo<Lookup | null>(() => {
    if (!state) return null
    const b = state.bundle
    const allGrammar = [...(b.grammar_more ?? []), ...(b.grammar ?? [])]
    const allReadings = [...(b.stories ?? []), ...(b.readings ?? [])]
    const allWords = [...(b.vocab ?? []), ...(b.words ?? []), ...(b.words_more ?? [])]
    const allKanji = [...(b.kanji_jlpt ?? []), ...(b.kanji ?? [])]
    return {
      bundle: b, offline: state.offline, allWords, allKanji, phrases: b.phrases ?? [],
      word: new Map(allWords.map((x) => [x.id, x])),
      kanji: new Map(allKanji.map((x) => [x.id, x])),
      grammar: new Map(allGrammar.map((x) => [x.id, x])),
      kotowaza: new Map((b.kotowaza ?? []).map((x) => [x.id, x])),
      reading: new Map(allReadings.map((x) => [x.id, x])),
      allGrammar, allReadings,
    }
  }, [state])
  return <Ctx.Provider value={{ data, error }}>{children}</Ctx.Provider>
}

export const useContent = () => useContext(Ctx)

// ---------- what a card shows ----------
export interface Face {
  kindLabel: string
  source: string
  front: string          // what you see first
  reading: string
  meaning: string
  example?: Example
  keyText?: string       // the part of the example to highlight
}

export function faceOf(card: StudyCard | { source: CardSource }, c: Lookup): Face | null {
  const s = card.source
  if (s.type === 'mined') {
    return { kindLabel: '単語', source: '読んだ文から', front: s.word, reading: s.reading, meaning: s.meaning,
      example: s.context ? { jp: s.context, en: '' } : undefined, keyText: s.word }
  }
  return faceOfRef(s.ref, c)
}

export function faceOfRef(ref: ContentRef, c: Lookup): Face | null {
  switch (ref.kind) {
    case 'word': {
      const w = c.word.get(ref.id); if (!w) return null
      const label = { word: '単語', connector: '接続詞', affix: '接頭・接尾', compound: '複合動詞' }[w.kind]
      return { kindLabel: label, source: w.jlpt ? `N${w.jlpt}` : '', front: w.word, reading: w.reading,
        meaning: w.meaning, example: w.examples[0], keyText: w.word }
    }
    case 'kanji': {
      const k = c.kanji.get(ref.id); if (!k) return null
      return { kindLabel: '漢字', source: k.jlpt ? `N${k.jlpt}` : '', front: k.char,
        reading: [...k.on, ...k.kun].join('・'),
        meaning: k.keyWord.word ? `${k.meaning} — ${k.keyWord.word}（${k.keyWord.reading}）${k.keyWord.meaning}` : k.meaning,
        example: k.examples[0], keyText: k.char }
    }
    case 'grammar': {
      const g = c.grammar.get(ref.id); if (!g) return null
      return { kindLabel: '文法', source: g.jlpt ? `N${g.jlpt}` : '', front: g.pattern, reading: '',
        meaning: g.meaning, example: g.examples[0], keyText: g.pattern.replace(/[～〜]/g, '').split(/[（(／]/)[0] }
    }
    case 'kotowaza': {
      const k = c.kotowaza.get(ref.id); if (!k) return null
      return { kindLabel: 'ことわざ', source: k.equivalent ?? '', front: k.text, reading: '',
        meaning: `${k.meaning}（${k.literal}）`, example: k.example }
    }
    default:
      return null
  }
}

/** Highlight `key` inside furigana markup by splitting the segments around it. */
export function splitAround(markup: Furi, key?: string): { before: Furi; key: Furi; after: Furi } | null {
  if (!key) return null
  // work on plain text positions, then cut the markup at segment boundaries
  const re = /([㐀-鿿々〆ヶ]+)\[([^\]]+)\]/g
  const plain = markup.replace(re, '$1')
  const at = plain.indexOf(key)
  if (at < 0) return null
  let pos = 0, out = ['', '', '']
  let i = 0
  const parts: { text: string; raw: string }[] = []
  let last = 0
  for (const m of markup.matchAll(re)) {
    const idx = m.index ?? 0
    for (const ch of markup.slice(last, idx)) parts.push({ text: ch, raw: ch })
    parts.push({ text: m[1], raw: m[0] })
    last = idx + m[0].length
  }
  for (const ch of markup.slice(last)) parts.push({ text: ch, raw: ch })
  for (const p of parts) {
    const end = pos + p.text.length
    i = end <= at ? 0 : pos >= at + key.length ? 2 : 1
    out[i] += p.raw
    pos = end
  }
  return { before: out[0], key: out[1], after: out[2] }
}
