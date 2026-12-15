// Furigana markup: 漢字[かんじ] — same rules as natsu_core/furi.py
const KANJI = '\\u3400-\\u4DBF\\u4E00-\\u9FFF\\uF900-\\uFAFF々〆ヶ'
const MARKUP = new RegExp(`([${KANJI}]+)\\[([^\\]]+)\\]`, 'g')

export interface Seg { text: string; rt?: string }

export function parseFuri(markup: string): Seg[] {
  const out: Seg[] = []
  let last = 0
  for (const m of markup.matchAll(MARKUP)) {
    const i = m.index ?? 0
    if (i > last) out.push({ text: markup.slice(last, i) })
    out.push({ text: m[1], rt: m[2] })
    last = i + m[0].length
  }
  if (last < markup.length) out.push({ text: markup.slice(last) })
  return out
}

export const stripFuri = (markup: string) => markup.replace(MARKUP, '$1')
export const readingOf = (markup: string) => parseFuri(markup).map((s) => s.rt ?? s.text).join('')
