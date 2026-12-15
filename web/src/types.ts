// Mirrors docs/data-model.md. Content types match content/*.json;
// learner types are what we keep in IndexedDB.
import type { Card as FsrsCard } from 'ts-fsrs'

export type Furi = string // 漢字[かんじ] markup
export type JLPT = 5 | 4 | 3 | 2 | 1

export interface Example { jp: Furi; en: string }
export interface Choice { text: Furi; correct: boolean; why?: string }

export type RefKind = 'word' | 'kanji' | 'grammar' | 'kotowaza' | 'reading' | 'listening'
export interface ContentRef { kind: RefKind; id: string }

export interface Word {
  id: string; word: string; reading: string; meaning: string
  kind: 'word' | 'connector' | 'affix' | 'compound'
  jlpt?: JLPT; tags: string[]; note?: string; examples: Example[]
}
export interface Kanji {
  id: string; char: string; on: string[]; kun: string[]; meaning: string; jlpt?: JLPT
  keyWord: { word: string; reading: string; meaning: string; wordId: string | null }
  examples: Example[]; tags: string[]
}
export interface Grammar {
  id: string; pattern: string; meaning: string; group: string; jlpt?: JLPT
  examples: Example[]; tags: string[]
}
export interface Kotowaza {
  id: string; text: Furi; literal: string; meaning: string; equivalent?: string
  example: Example; tags: string[]
}
export interface Question { id: string; prompt: Furi; choices: Choice[]; explanation?: string }
export interface Reading {
  id: string; kind: 'story' | 'exam' | 'article'; title: Furi; titleEn?: string
  level: { stage?: string; jlpt?: JLPT }
  paragraphs: Furi[]; questions: Question[]; related?: ContentRef[]; tags: string[]
}
export interface Listening { id: string; script: Furi; prompt: Furi; choices: Choice[]; tags: string[] }
export interface ExamQuestion {
  id: string; section: string; jlpt: JLPT; explanation: string
  stem: { before: string; target?: string; after: string; blank?: boolean }
  choices: Choice[]; parts?: string[]; order?: number[]; star?: number
  tests?: ContentRef[]; tags: string[]
}
export interface ExamSection { id: string; label: string; instructions: string; jlpt: JLPT }
export interface Phrase { id: string; jp: Furi; kana: string; en: string; note?: string; scene: string; tags: string[] }
export interface Deck { id: string; title: string; description: string; items: ContentRef[]; tags: string[] }
export interface TagInfo { jp: string; en: string; note?: string }

export interface ContentBundle {
  version: string
  words: Word[]; words_more: Word[]; vocab: Word[]
  kanji: Kanji[]; kanji_jlpt: Kanji[]; grammar: Grammar[]; grammar_more: Grammar[]
  phrases: Phrase[]
  readings: Reading[]; stories: Reading[]; listening: Listening[]
  exam: ExamQuestion[]; exam_sections: ExamSection[]; kotowaza: Kotowaza[]
  tags: Record<string, TagInfo>; decks: Deck[]
}

// ---------- analysis (from the API) ----------
export interface Token {
  surface: string; lemma: string; reading: string; lemmaReading: string
  pos: string; posDetail: string[]; conj: string; furi: Furi
  start: number; end: number; contentId: string | null
}
export interface GrammarHit { grammarId: string; start: number; end: number; tokenStart: number; tokenEnd: number }
export interface Analysis {
  textHash: string; coreVersion: string; tokens: Token[]; grammar: GrammarHit[]
  grammarInfo: Record<string, { pattern: string; meaning: string; group: string; jlpt?: JLPT }>
  kanji: string[]; furi: Furi; level: { jlpt?: Record<string, number>; unknown?: number }
}
export interface DictEntry {
  word: string; reading: string; otherForms: string[]; common: boolean; jlpt: string[]
  senses: { meanings: string[]; pos: string[] }[]
}

// ---------- learner data (IndexedDB) ----------
export type CardSource =
  | { type: 'content'; ref: ContentRef }
  | { type: 'mined'; word: string; reading: string; meaning: string; context: Furi; textId: string }

export interface StudyCard {
  id: string
  source: CardSource
  direction: 'recognise' | 'recall'
  fsrs: FsrsCard
  suspended: boolean
  createdAt: Date
}
export interface ReviewRecord {
  id: string; cardId: string; at: Date; rating: 1 | 2 | 3 | 4
  elapsedDays: number; scheduledDays: number; durationMs: number
}
export interface AnswerRecord {
  id: string; at: Date; itemId: string; correct: boolean; chosen: string; tests?: ContentRef[]
}
export interface MyText {
  id: string; title: string; source: 'paste' | 'content'; body: string
  contentRef?: ContentRef
  createdAt: Date; lastOpened: Date
}
export type FuriMode = 'all' | 'unknown' | 'off'
export interface Settings {
  lang: 'en' | 'ja'
  furigana: FuriMode
  dailyGoal: number
  newPerDay: number
  examDate?: string
  targetLevel?: JLPT
  tts: { rate: number }
}
