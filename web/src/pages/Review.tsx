import { useCallback, useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import type { Grade } from 'ts-fsrs'
import { Furi } from '../components/Furi'
import * as I from '../components/Icons'
import { Loading, PageHead } from '../components/Shell'
import { useApp } from '../lib/app'
import { faceOf, splitAround, useContent, type Face } from '../lib/content'
import { dueQueue, formatWait, grade, preview, Rating } from '../lib/srs'
import { speak } from '../lib/tts'
import type { StudyCard } from '../types'

const RATINGS: { r: Grade; label: string; style: React.CSSProperties }[] = [
  { r: Rating.Again, label: 'もう一回', style: { background: '#fff' } },
  { r: Rating.Hard, label: 'むずい', style: { background: 'var(--butter)' } },
  { r: Rating.Good, label: 'できた', style: { background: 'var(--rose)', color: '#fff' } },
  { r: Rating.Easy, label: 'かんたん', style: { background: 'var(--violet-deep)', color: '#fff' } },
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
  const { settings, refreshStats } = useApp()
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

  if (!data || !queue) return <div className="page"><PageHead title="復習" /><Loading /></div>

  const card = queue[i]
  if (!card) {
    return (
      <div className="page">
        <PageHead title="復習" back="/" />
        <div className="panel burst center stack" style={{ padding: '40px 20px', alignItems: 'center' }}>
          {doneCount > 0 ? <span className="kira pop">おつかれ！</span> : <I.Sparkle size={40} className="twinkle" />}
          <p style={{ fontWeight: 900, fontSize: 18 }}>{doneCount > 0 ? `${doneCount}枚 復習しました` : '今は復習するカードがありません'}</p>
          <p className="muted small">単語・漢字・文法を追加するか、文章を読んで知らない言葉を追加しよう。</p>
          <div className="row wrap" style={{ justifyContent: 'center' }}>
            <Link className="btn primary" to="/browse/word">単語を追加</Link>
            <Link className="btn" to="/read">読む</Link>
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
        <Link to="/" className="icon-btn" aria-label="Close"><I.Close size={18} /></Link>
        <div className="grow stack" style={{ gap: 6 }}>
          <div className="row small" style={{ justifyContent: 'space-between', fontWeight: 700 }}><span>復習</span><span>{i + 1} / {total}</span></div>
          <div className="progress"><div style={{ width: `${Math.round((i / total) * 100)}%` }} /></div>
        </div>
      </header>

      {!face ? (
        <div className="card">このカードの教材が見つかりません（教材が更新された可能性があります）。
          <button className="btn" style={{ marginTop: 10 }} onClick={() => setI(i + 1)}>スキップ</button></div>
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
            {flipped && <button className="chip" onClick={() => speak(face.reading || face.front, settings.tts.rate)}><I.Speaker size={16} />聞く</button>}
          </div>
          <Example face={face} flipped={flipped} />
        </div>
      )}

      {!flipped ? (
        <button className="btn primary block" style={{ minHeight: 56, fontSize: 17, boxShadow: 'var(--pop)' }} onClick={() => setFlipped(true)}>答えを見る</button>
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, minmax(0, 1fr))', gap: 8 }}>
          {RATINGS.map(({ r, label, style }) => (
            <button key={r} className="btn" onClick={() => rate(r)}
              style={{ flexDirection: 'column', gap: 2, minHeight: 62, padding: 0, boxShadow: '3px 3px 0 var(--ink)', ...style }}>
              <span>{label}</span><span style={{ fontSize: 11, opacity: 0.9 }}>{formatWait(times[r])}</span>
            </button>
          ))}
        </div>
      )}
    </div>
  )
}
