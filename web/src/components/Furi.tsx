import type { CSSProperties } from 'react'
import type { FuriMode } from '../types'
import { parseFuri } from '../lib/furi'
import { showReading, type Known } from '../lib/known'

const NONE: Known = { words: new Set(), chars: new Set() }

/** Renders 漢字[かんじ] markup as ruby. mode 'unknown' hides readings of known kanji. */
export function Furi({ text, mode = 'all', known = NONE, style, className }: {
  text: string; mode?: FuriMode; known?: Known; style?: CSSProperties; className?: string
}) {
  return (
    <span style={style} className={className}>
      {parseFuri(text).map((s, i) =>
        s.rt && showReading(s.text, mode, known)
          ? <ruby key={i}>{s.text}<rt>{s.rt}</rt></ruby>
          : <span key={i}>{s.text}</span>,
      )}
    </span>
  )
}
