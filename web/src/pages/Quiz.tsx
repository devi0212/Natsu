import { useMemo, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import * as I from '../components/Icons'
import { shuffle } from '../components/QuestionBlock'
import { Furi } from '../components/Furi'
import { Loading, PageHead } from '../components/Shell'
import { useApp } from '../lib/app'
import { useContent } from '../lib/content'
import { recordAnswer } from '../lib/stats'
import type { ExamQuestion } from '../types'

const PER_ROUND = 10

export function QuizHome() {
  const { data } = useContent()
  const { t } = useApp()
  if (!data) return <div className="page"><PageHead title={t('quiz.title')} /><Loading /></div>
  const counts = new Map<string, number>()
  data.bundle.exam.forEach((q) => counts.set(q.section, (counts.get(q.section) ?? 0) + 1))
  return (
    <div className="page">
      <PageHead title={t('quiz.title')} eyebrow="JLPT" back="/" />
      <Link to="/quiz/mix" className="btn primary" style={{ boxShadow: 'var(--pop)' }}>{t('quiz.mix')}</Link>
      <div className="list">
        {data.bundle.exam_sections.map((s) => (
          <Link key={s.id} to={`/quiz/${s.id}`} className="card list-item">
            <span className="grow"><b>{s.label}</b><span className="small muted" style={{ display: 'block' }}>{t('quiz.count', { n: counts.get(s.id) ?? 0 })} · N{s.jlpt}</span></span>
            <I.Next />
          </Link>
        ))}
      </div>
    </div>
  )
}

function Stem({ q }: { q: ExamQuestion }) {
  const blank = <span style={{ display: 'inline-block', minWidth: 48, borderBottom: '2px solid var(--ink)', margin: '0 4px', textAlign: 'center' }}>（　）</span>
  if (q.section === 'sentence_order' && q.parts) {
    const slots = q.parts.map((_, i) => (
      <span key={i} style={{ display: 'inline-block', minWidth: 40, borderBottom: '2px solid var(--ink)', margin: '0 3px', textAlign: 'center', color: 'var(--rose)' }}>
        {i === q.star ? '★' : '　'}
      </span>
    ))
    return <>{q.stem.before}{slots}{q.stem.after}</>
  }
  return (
    <>
      {q.stem.before}
      {q.stem.target
        ? <span style={{ textDecoration: 'underline', textDecorationThickness: 3, textUnderlineOffset: 7, color: 'var(--rose)', fontWeight: 900 }}>{q.stem.target}</span>
        : blank}
      {q.stem.after}
    </>
  )
}

export default function Quiz() {
  const { section = 'mix' } = useParams()
  const { data } = useContent()
  const { refreshStats, t } = useApp()
  const [round, setRound] = useState(0)
  const questions = useMemo(() => {
    if (!data) return []
    const pool = section === 'mix' ? data.bundle.exam : data.bundle.exam.filter((q) => q.section === section)
    return shuffle(pool).slice(0, PER_ROUND).map((q) => ({ ...q, choices: shuffle(q.choices) }))
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [data, section, round])
  const [i, setI] = useState(0)
  const [picked, setPicked] = useState<number | null>(null)
  const [score, setScore] = useState(0)

  if (!data) return <div className="page"><Loading /></div>
  const info = data.bundle.exam_sections.find((s) => s.id === section)
  const q = questions[i]

  if (!q) {
    return (
      <div className="page">
        <PageHead title={t('quiz.result')} back="/quiz" />
        <div className="panel burst center stack" style={{ padding: '40px 20px', alignItems: 'center' }}>
          <span className="kira pop">{score >= questions.length * 0.8 ? 'きらっ！' : t('review.done')}</span>
          <p style={{ fontSize: 22, fontWeight: 900 }}>{score} / {questions.length}</p>
          <p className="small muted">{t('quiz.mistakesSaved')}</p>
          <div className="row wrap" style={{ justifyContent: 'center' }}>
            <button className="btn primary" onClick={() => { setRound((r) => r + 1); setI(0); setScore(0); setPicked(null) }}>{t('quiz.again')}</button>
            <Link className="btn" to="/review">{t('quiz.toReview')}</Link>
          </div>
        </div>
      </div>
    )
  }

  async function pick(idx: number) {
    if (picked !== null) return
    setPicked(idx)
    const c = q.choices[idx]
    if (c.correct) setScore((s) => s + 1)
    await recordAnswer(q.id, c.correct, c.text, q.tests)
    refreshStats()
  }
  const right = picked !== null && q.choices[picked].correct
  const answer = q.choices.find((c) => c.correct)?.text

  return (
    <div className="page" style={{ position: 'relative' }}>
      <header className="row">
        <Link to="/quiz" className="icon-btn" aria-label={t('common.close')}><I.Close size={18} /></Link>
        <div className="grow row" style={{ gap: 5 }} aria-label={`Question ${i + 1} of ${questions.length}`}>
          {questions.map((_, k) => (
            <span key={k} style={{ flex: 1, height: 10, borderRadius: 99, border: '2px solid var(--ink)', background: k < i ? 'var(--rose)' : k === i ? 'var(--pink-2)' : '#fff' }} />
          ))}
        </div>
        <span style={{ fontWeight: 900, fontSize: 13 }}>{i + 1}/{questions.length}</span>
      </header>

      <div>
        <p style={{ fontFamily: 'var(--display)', fontSize: 22, fontWeight: 700 }}>{info?.label ?? data.bundle.exam_sections.find((s) => s.id === q.section)?.label}</p>
        <p className="small muted" style={{ marginTop: 4, lineHeight: 1.5 }}>{data.bundle.exam_sections.find((s) => s.id === q.section)?.instructions}</p>
      </div>

      <div className="panel tone" style={{ padding: 6 }}>
        <p lang="ja" style={{ background: '#fff', padding: '22px 12px', fontSize: 21, fontWeight: 700, lineHeight: 1.7, textAlign: 'center' }}><Stem q={q} /></p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, minmax(0, 1fr))', gap: 10 }}>
        {q.choices.map((c, k) => {
          const st = picked === null ? { boxShadow: '4px 4px 0 var(--ink)' }
            : c.correct ? { background: 'var(--rose)', color: '#fff', boxShadow: '4px 4px 0 var(--ink)' }
            : picked === k ? { background: '#e9e1e6', color: 'var(--ink-soft)', textDecoration: 'line-through' }
            : { opacity: 0.55 }
          return <button key={k} className="btn" lang="ja" style={{ minHeight: 64, fontSize: 18, ...st }} onClick={() => pick(k)}>{c.text}</button>
        })}
      </div>

      {right && <div className="center" aria-hidden="true"><span className="kira pop">きらっ！
        <I.Sparkle size={30} className="twinkle" style={{ position: 'absolute', top: -20, left: -12 }} />
        <I.Sparkle size={24} color="#F6B3C9" className="twinkle" style={{ position: 'absolute', bottom: -14, right: -16 }} /></span></div>}

      {picked !== null && (
        <div className="card stack" style={{ gap: 8, background: right ? 'var(--pink)' : '#fff' }} role="status">
          <p style={{ fontSize: 19, fontWeight: 900 }}>{right ? t('quiz.right') : t('quiz.wrong', { a: answer ?? '' })}</p>
          {q.explanation && <p style={{ lineHeight: 1.9 }}><Furi text={q.explanation} /></p>}
          {!right && q.tests && q.tests.length > 0 && <p className="small muted">{t('quiz.addedToReview')}</p>}
          <button className="btn dark" onClick={() => { setI(i + 1); setPicked(null) }}>{t('common.next')}</button>
        </div>
      )}
    </div>
  )
}
