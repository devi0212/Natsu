// Everything the learner owns lives here, in the browser. Nothing is sent to a server.
import { openDB, type DBSchema, type IDBPDatabase } from 'idb'
import type { AnswerRecord, MyText, ReviewRecord, Settings, StudyCard } from '../types'
import { defaultLang } from './i18n'

export const SCHEMA_VERSION = 1

interface NatsuDB extends DBSchema {
  cards: { key: string; value: StudyCard; indexes: { due: Date } }
  reviews: { key: string; value: ReviewRecord; indexes: { at: Date; cardId: string } }
  answers: { key: string; value: AnswerRecord; indexes: { at: Date } }
  texts: { key: string; value: MyText; indexes: { lastOpened: Date } }
  kv: { key: string; value: unknown }
}

let dbp: Promise<IDBPDatabase<NatsuDB>> | null = null

export function db() {
  dbp ??= openDB<NatsuDB>('natsu', SCHEMA_VERSION, {
    upgrade(d) {
      const cards = d.createObjectStore('cards', { keyPath: 'id' })
      cards.createIndex('due', 'fsrs.due')
      const reviews = d.createObjectStore('reviews', { keyPath: 'id' })
      reviews.createIndex('at', 'at')
      reviews.createIndex('cardId', 'cardId')
      d.createObjectStore('answers', { keyPath: 'id' }).createIndex('at', 'at')
      d.createObjectStore('texts', { keyPath: 'id' }).createIndex('lastOpened', 'lastOpened')
      d.createObjectStore('kv')
    },
  })
  return dbp
}

// crypto.randomUUID only exists on https/localhost; on a LAN address (phone testing
// over http://192.168.x.x) fall back to getRandomValues, which works everywhere.
export const uid = (): string => {
  if (typeof crypto.randomUUID === 'function') return crypto.randomUUID()
  const b = crypto.getRandomValues(new Uint8Array(16))
  b[6] = (b[6] & 0x0f) | 0x40
  b[8] = (b[8] & 0x3f) | 0x80
  const h = [...b].map((x) => x.toString(16).padStart(2, '0')).join('')
  return `${h.slice(0, 8)}-${h.slice(8, 12)}-${h.slice(12, 16)}-${h.slice(16, 20)}-${h.slice(20)}`
}

// ---------- settings ----------
export const DEFAULT_SETTINGS: Settings = {
  lang: defaultLang(),
  furigana: 'unknown', dailyGoal: 30, newPerDay: 10, tts: { rate: 0.95 },
}

export async function getSettings(): Promise<Settings> {
  const s = (await (await db()).get('kv', 'settings')) as Partial<Settings> | undefined
  return { ...DEFAULT_SETTINGS, ...s, tts: { ...DEFAULT_SETTINGS.tts, ...s?.tts } }
}
export async function saveSettings(s: Settings) { await (await db()).put('kv', s, 'settings') }

// ---------- export / import: one JSON file with everything ----------
export async function exportAll() {
  const d = await db()
  return {
    app: 'natsu', schemaVersion: SCHEMA_VERSION, exportedAt: new Date().toISOString(),
    cards: await d.getAll('cards'), reviews: await d.getAll('reviews'),
    answers: await d.getAll('answers'), texts: await d.getAll('texts'),
    settings: await getSettings(),
  }
}

const reviveDates = (o: unknown): unknown => {
  if (Array.isArray(o)) return o.map(reviveDates)
  if (o && typeof o === 'object') {
    const out: Record<string, unknown> = {}
    for (const [k, v] of Object.entries(o)) {
      out[k] = typeof v === 'string' && /^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d/.test(v) ? new Date(v) : reviveDates(v)
    }
    return out
  }
  return o
}

export async function importAll(json: string): Promise<number> {
  const data = reviveDates(JSON.parse(json)) as Awaited<ReturnType<typeof exportAll>>
  if ((data as { app?: string }).app !== 'natsu') throw new Error('This file is not a Natsu export.')
  const d = await db()
  const tx = d.transaction(['cards', 'reviews', 'answers', 'texts', 'kv'], 'readwrite')
  let n = 0
  for (const c of data.cards ?? []) { await tx.objectStore('cards').put(c); n++ }
  for (const r of data.reviews ?? []) await tx.objectStore('reviews').put(r)
  for (const a of data.answers ?? []) await tx.objectStore('answers').put(a)
  for (const t of data.texts ?? []) await tx.objectStore('texts').put(t)
  if (data.settings) await tx.objectStore('kv').put(data.settings, 'settings')
  await tx.done
  return n
}
