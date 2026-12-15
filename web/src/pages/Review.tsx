import { useCallback, useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import type { Grade } from 'ts-fsrs'
import { Furi } from '../components/Furi'
import * as I from '../components/Icons'
import { Loading, PageHead } from '../components/Shell'
import { useApp } from '../lib/app'
import type { Key } from '../lib/i18n'
import { faceOf, splitAround, useContent, type Face } from '../lib/content'
import { dueQueue, formatWait, grade, preview, Rating } from '../lib/srs'
import { speak } from '../lib/tts'
import type { StudyCard } from '../types'

const RATINGS: { r: Grade; label: Key; style: React.CSSProperties }[] = [
  { r: Rating.Again, label: 'review.again', style: { background: '#fff' } },
  { r: Rating.Hard, label: 'review.hard', style: { background: 'var(--butter)' } },
  { r: Rating.Good, label: 'review.good', style: { background: 'var(--rose)', color: '#fff' } },
  { r: Rating.Easy, label: 'review.easy', style: { background: 'var(--violet-deep)', color: '#fff' } },
]

function Example({ face, flipped }: { face: Face; flipped: boolean }) {
  if (!face.example) return null
  const parts = splitAround(face.example.jp, face.keyText)
  const mode = flipped ? 'all' : 'off'
  return (
    <div className="bubble up">
      <p style={{ fontSize: 17, lineHeight: 2.1 }} lang="ja">
        {parts ? (
          <>
            <Furi text={parts.before} mode={mode} />
            <Furi text={parts.key} mode={mode} style={{ color: 'var(--rose)', fontWeight: 900, background: flipped ? undefined : 'var(--pink)', borderRadius: 4 }} />
            <Furi text={parts.after} mode={mode} />
          </>
        ) : <Furi text={face.example.jp} mode={mode} />}
      </p>
      {flipped && face.example.en && <p className="small muted">{face.example.en}</p>}
    </div>
  )
}

export default function Review() {
  const { data } = useContent()
  const { settings, refreshStats, t } = useApp()
  const [queue, setQueue] = useState<StudyCard[] | null>(null)
  const [i, setI] = useState(0)
  const [flipped, setFlipped] = useState(false)
  const [doneCount, setDoneCount] = useState(0)
  const shownAt = useRef(0)

  const load = useCallback(() => {
    dueQueue(settings.newPerDay).then(({ queue }) => { setQueue(queue); setI(0); setFlipped(false) })
  }, [settings.newPerDay])
  useEffect(load, [load])
  useEffect(() => { shownAt.current = Date.now() }, [i])

  if (!data || !queue) return <div className="page"><PageHead title={t('review.title')} /><Loading /></div>

  const card = queue[i]
  if (!card) {
    return (
      <div className="page">
        <PageHead title={t('review.title')} back="/" />
        <div className="panel burst center stack" style={{ padding: '40px 20px', alignItems: 'center' }}>
          {doneCount > 0 ? <span className="kira pop">{t('review.done')}</span> : <I.Sparkle size={40} className="twinkle" />}
          <p style={{ fontWeight: 900, fontSize: 18 }}>{doneCount > 0 ? t('review.doneN', { n: doneCount }) : t('review.empty')}</p>
          <p className="muted small">{t('review.emptySub')}</p>
          <div className="row wrap" style={{ justifyContent: 'center' }}>
            <Link className="btn primary" to="/browse/word">{t('review.addWords')}</Link>
            <Link className="btn" to="/read">{t('nav.read')}</Link>
          </div>
        </div>
      </div>
    )
  }

  const face = faceOf(card, data)
  const times = preview(card)
  const total = queue.length

  async function rate(r: Grade) {
    await grade(card, r, Date.now() - shownAt.current)
    setDoneCount((n) => n + 1)
    refreshStats()
    // "again" puts the card back at the end of today's session
    if (r === Rating.Again) setQueue((q) => (q ? [...q, { ...card }] : q))
    setFlipped(false)
    setI((n) => n + 1)
  }

  return (
    <div className="page" style={{ minHeight: '100dvh' }}>
      <header className="row">
        <Link to="/" className="icon-btn" aria-label={t('common.close')}><I.Close size={18} /></Link>
        <div className="grow stack" style={{ gap: 6 }}>
          <div className="row small" style={{ justifyContent: 'space-between', fontWeight: 700 }}><span>{t('review.title')}</span><span>{i + 1} / {total}</span></div>
          <div className="progress"><div style={{ width: `${Math.round((i / total) * 100)}%` }} /></div>
        </div>
      </header>

      {!face ? (
        <div className="card">{t('review.missing')}
          <button className="btn" style={{ marginTop: 10 }} onClick={() => setI(i + 1)}>{t('review.skip')}</button></div>
      ) : (
        <div className={`panel stack ${flipped ? 'burst' : ''}`} style={{ padding: 16, gap: 14, minHeight: 380, boxShadow: '6px 6px 0 var(--ink)' }}>
          <div className="row" style={{ justifyContent: 'space-between' }}>
            <span className="badge" style={{ padding: '4px 11px', fontSize: 12 }}>{face.kindLabel}</span>
            <span className="small muted" style={{ fontWeight: 700 }}>{face.source}</span>
          </div>
          <div className="stack grow center" style={{ alignItems: 'center', justifyContent: 'center', gap: 10, padding: '8px 0' }}>
            {flipped && face.reading && <p className="pop" style={{ fontWeight: 700, fontSize: 17, color: 'var(--ink-faint)' }}>{face.reading}</p>}
            <p lang="ja" style={{ fontFamily: 'var(--display)', fontSize: face.front.length > 6 ? 36 : 56, fontWeight: 700, lineHeight: 1.15 }}>
              <Furi text={face.front} mode={flipped ? 'all' : 'off'} />
            </p>
            {flipped && <p className="pop" style={{ fontWeight: 900, fontSize: 18, lineHeight: 1.45 }}>{face.meaning}</p>}
            {flipped && <button className="chip" onClick={() => speak(face.reading || face.front, settings.tts.rate)}><I.Speaker size={16} />{t('common.listen')}</button>}
          </div>
          <Example face={face} flipped={flipped} />
        </div>
      )}

      {!flipped ? (
        <button className="btn primary block" style={{ minHeight: 56, fontSize: 17, boxShadow: 'var(--pop)' }} onClick={() => setFlipped(true)}>{t('review.show')}</button>
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, minmax(0, 1fr))', gap: 8 }}>
          {RATINGS.map(({ r, label, style }) => (
            <button key={r} className="btn" onClick={() => rate(r)}
              style={{ flexDirection: 'column', gap: 2, minHeight: 62, padding: 0, boxShadow: '3px 3px 0 var(--ink)', ...style }}>
              <span>{t(label)}</span><span style={{ fontSize: 11, opacity: 0.9 }}>{formatWait(times[r])}</span>
            </button>
          ))}
        </div>
      )}
    </div>
  )
}
