// One multiple-choice question with shuffled choices, used by readings and listening.
import { useMemo, useState } from 'react'
import { useApp } from '../lib/app'
import { recordAnswer } from '../lib/stats'
import type { Known } from '../lib/known'
import type { ContentRef, FuriMode, Question } from '../types'
import { Furi } from './Furi'

export function shuffle<T>(xs: T[]): T[] {
  const a = [...xs]
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]] }
  return a
}

export function QuestionBlock({ q, mode, known, tests }: { q: Question; mode: FuriMode; known: Known; tests?: ContentRef[] }) {
  const { refreshStats, t } = useApp()
  const choices = useMemo(() => shuffle(q.choices), [q])
  const [picked, setPicked] = useState<number | null>(null)

  async function pick(i: number) {
    if (picked !== null) return
    setPicked(i)
    await recordAnswer(q.id, choices[i].correct, choices[i].text, tests)
    refreshStats()
  }

  return (
    <div className="card stack" style={{ gap: 10 }}>
      <p style={{ fontWeight: 900, fontSize: 16, lineHeight: 2 }}><Furi text={q.prompt} mode={mode} known={known} /></p>
      <div className="stack" style={{ gap: 8 }}>
        {choices.map((c, i) => {
          const state = picked === null ? '' : c.correct ? 'right' : picked === i ? 'wrong' : 'dim'
          const style: React.CSSProperties =
            state === 'right' ? { background: 'var(--rose)', color: '#fff' }
            : state === 'wrong' ? { background: '#e9e1e6', color: 'var(--ink-soft)', textDecoration: 'line-through' }
            : state === 'dim' ? { opacity: 0.55 } : {}
          return (
            <button key={i} className="btn" style={{ justifyContent: 'flex-start', textAlign: 'left', minHeight: 52, lineHeight: 1.9, fontWeight: 700, ...style }}
              onClick={() => pick(i)} aria-pressed={picked === i}>
              <Furi text={c.text} mode={mode} known={known} />
            </button>
          )
        })}
      </div>
      {picked !== null && (
        <p className="small" style={{ fontWeight: 700 }} role="status">
          {choices[picked].correct ? `${t('quiz.right')} ` : `${t('quiz.wrongShort')} `}
          {q.explanation && <span className="muted" style={{ fontWeight: 500 }}><Furi text={q.explanation} /></span>}
        </p>
      )}
    </div>
  )
}
