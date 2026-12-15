// "Known" words drive the furigana-fades-as-you-learn mode: a word counts as
// known once its card is in review with a stability of at least a week.
import { useEffect, useState } from 'react'
import { State } from 'ts-fsrs'
import { stripFuri } from './furi'
import { db } from './db'
import type { Lookup } from './content'
import { faceOf } from './content'

export interface Known { words: Set<string>; chars: Set<string> }
const KNOWN_STABILITY_DAYS = 7

export async function loadKnown(c: Lookup): Promise<Known> {
  const cards = await (await db()).getAll('cards')
  const words = new Set<string>()
  for (const card of cards) {
    if (card.fsrs.state !== State.Review || card.fsrs.stability < KNOWN_STABILITY_DAYS) continue
    const isWord = card.source.type === 'mined' || card.source.ref.kind === 'word'
    if (!isWord) continue
    const f = faceOf(card, c)
    if (f) words.add(stripFuri(f.front))
  }
  const chars = new Set<string>()
  for (const w of words) for (const ch of w) chars.add(ch)
  return { words, chars }
}

export function useKnown(c: Lookup | null): Known {
  const [known, setKnown] = useState<Known>({ words: new Set(), chars: new Set() })
  useEffect(() => { if (c) loadKnown(c).then(setKnown) }, [c])
  return known
}

/** Should this kanji run keep its reading under the current mode? */
export function showReading(text: string, mode: 'all' | 'unknown' | 'off', known: Known, word?: string) {
  if (mode === 'all') return true
  if (mode === 'off') return false
  if (word && known.words.has(word)) return false
  return ![...text].every((ch) => known.chars.has(ch))
}
