// XP, streak and today's count are computed from history, so they can't drift.
import type { AnswerRecord, ContentRef } from '../types'
import { db, uid } from './db'
import { boost } from './srs'

export const XP = { review: 2, reviewGood: 3, answerRight: 10, answerWrong: 2 }
export const levelOf = (xp: number) => Math.floor(xp / 160) + 1
export const levelProgress = (xp: number) => (xp % 160) / 160

const dayKey = (d: Date) => `${d.getFullYear()}-${d.getMonth() + 1}-${d.getDate()}`

export interface Stats { xp: number; level: number; streak: number; today: number; studiedToday: boolean }

export async function computeStats(now = new Date()): Promise<Stats> {
  const d = await db()
  const [reviews, answers] = await Promise.all([d.getAll('reviews'), d.getAll('answers')])
  let xp = 0
  const days = new Set<string>()
  const today = dayKey(now)
  let todayCount = 0
  for (const r of reviews) {
    xp += r.rating >= 3 ? XP.reviewGood : XP.review
    const k = dayKey(r.at); days.add(k); if (k === today) todayCount++
  }
  for (const a of answers) {
    xp += a.correct ? XP.answerRight : XP.answerWrong
    const k = dayKey(a.at); days.add(k); if (k === today) todayCount++
  }
  // streak: consecutive days with activity, ending today (or yesterday if not yet today)
  let streak = 0
  const cursor = new Date(now)
  if (!days.has(today)) cursor.setDate(cursor.getDate() - 1)
  while (days.has(dayKey(cursor))) { streak++; cursor.setDate(cursor.getDate() - 1) }
  return { xp, level: levelOf(xp), streak, today: todayCount, studiedToday: days.has(today) }
}

/** Record a quiz/reading/listening answer. Wrong answers push what they tested into review. */
export async function recordAnswer(itemId: string, correct: boolean, chosen: string, tests?: ContentRef[]) {
  const rec: AnswerRecord = { id: uid(), at: new Date(), itemId, correct, chosen, tests }
  await (await db()).put('answers', rec)
  if (!correct && tests?.length) await boost(tests)
  return rec
}
