// Spaced repetition with FSRS (ts-fsrs). Cards are keyed so the same content
// item never gets two cards; mistakes and reading both feed cards in here.
import { createEmptyCard, fsrs, generatorParameters, Rating, State, type Grade } from 'ts-fsrs'
import type { CardSource, ContentRef, ReviewRecord, StudyCard } from '../types'
import { db, uid } from './db'

const scheduler = fsrs(generatorParameters({ enable_fuzz: true }))

export const cardIdFor = (source: CardSource, direction: StudyCard['direction'] = 'recognise') =>
  source.type === 'content'
    ? `c:${source.ref.kind}:${source.ref.id}:${direction}`
    : `m:${source.word}:${direction}`

export async function getCard(id: string) { return (await db()).get('cards', id) }

/** Add a card if it doesn't exist yet. Returns the card and whether it was new. */
export async function addCard(source: CardSource, now = new Date()) {
  const id = cardIdFor(source)
  const d = await db()
  const existing = await d.get('cards', id)
  if (existing) return { card: existing, created: false }
  const card: StudyCard = {
    id, source, direction: 'recognise', fsrs: createEmptyCard(now), suspended: false, createdAt: now,
  }
  await d.put('cards', card)
  return { card, created: true }
}

/** Add many content cards in one transaction (a whole JLPT level is ~700). Returns how many were new. */
export async function addCards(refs: ContentRef[], now = new Date()): Promise<number> {
  const d = await db()
  const tx = d.transaction('cards', 'readwrite')
  const have = new Set(await tx.store.getAllKeys())
  let n = 0
  // stagger createdAt so new cards are introduced in list order
  for (const ref of refs) {
    const source: CardSource = { type: 'content', ref }
    const id = cardIdFor(source)
    if (have.has(id)) continue
    have.add(id)
    const at = new Date(now.getTime() + n)
    await tx.store.put({ id, source, direction: 'recognise', fsrs: createEmptyCard(at), suspended: false, createdAt: at })
    n++
  }
  await tx.done
  return n
}

export async function removeCard(id: string) { await (await db()).delete('cards', id) }

/** A wrong answer: make the tested item come up for review now. */
export async function boost(refs: ContentRef[], now = new Date()) {
  const d = await db()
  for (const ref of refs) {
    const { card, created } = await addCard({ type: 'content', ref }, now)
    if (!created && card.fsrs.due > now) {
      card.fsrs = { ...card.fsrs, due: now }
      await d.put('cards', card)
    }
  }
}

export async function grade(card: StudyCard, rating: Grade, durationMs: number, now = new Date()) {
  const { card: next, log } = scheduler.next(card.fsrs, now, rating)
  const updated: StudyCard = { ...card, fsrs: next }
  const review: ReviewRecord = {
    id: uid(), cardId: card.id, at: now, rating: rating as 1 | 2 | 3 | 4,
    elapsedDays: log.elapsed_days, scheduledDays: next.scheduled_days, durationMs,
  }
  const d = await db()
  const tx = d.transaction(['cards', 'reviews'], 'readwrite')
  await tx.objectStore('cards').put(updated)
  await tx.objectStore('reviews').put(review)
  await tx.done
  return updated
}

/** When each rating would bring the card back. */
export function preview(card: StudyCard, now = new Date()): Record<Grade, Date> {
  const p = scheduler.repeat(card.fsrs, now)
  return {
    [Rating.Again]: p[Rating.Again].card.due,
    [Rating.Hard]: p[Rating.Hard].card.due,
    [Rating.Good]: p[Rating.Good].card.due,
    [Rating.Easy]: p[Rating.Easy].card.due,
  } as Record<Grade, Date>
}

export function formatWait(due: Date, now = new Date()): string {
  const min = Math.max(1, Math.round((due.getTime() - now.getTime()) / 60000))
  if (min < 60) return `${min}分`
  const h = Math.round(min / 60)
  if (h < 24) return `${h}時間`
  const days = Math.round(h / 24)
  if (days < 31) return `${days}日`
  const months = Math.round(days / 30)
  return months < 12 ? `${months}か月` : `${Math.round(days / 365)}年`
}

/** Today's queue: due review cards first, then up to `newLimit` new cards. */
export async function dueQueue(newLimit: number, now = new Date()) {
  const all = await (await db()).getAll('cards')
  const active = all.filter((c) => !c.suspended)
  const due = active
    .filter((c) => c.fsrs.state !== State.New && c.fsrs.due <= now)
    .sort((a, b) => a.fsrs.due.getTime() - b.fsrs.due.getTime())
  const newOnes = active
    .filter((c) => c.fsrs.state === State.New)
    .sort((a, b) => a.createdAt.getTime() - b.createdAt.getTime())
    .slice(0, Math.max(0, newLimit))
  return { queue: [...due, ...newOnes], dueCount: due.length, newCount: newOnes.length, total: active.length }
}

export { Rating, State }
