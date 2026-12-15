import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import * as I from '../components/Icons'
import { ErrorBox } from '../components/Shell'
import { useApp } from '../lib/app'
import { useContent } from '../lib/content'
import { db } from '../lib/db'
import { dueQueue } from '../lib/srs'
import type { MyText } from '../types'

function greeting(today: number, goal: number, streak: number) {
  if (today >= goal) return ['今日の目標クリア！', 'すごい！ この調子で明日も。']
  if (today === 0 && streak > 0) return ['おかえり！', `${streak}日連続中。今日もつなげよう。`]
  if (today === 0) return ['今日もがんばろう！', '少しずつでいいよ。']
  return ['いい感じ！', `あと${goal - today}問で今日の目標クリア`]
}

export default function Home() {
  const { stats, settings } = useApp()
  const { data, error } = useContent()
  const [due, setDue] = useState<{ dueCount: number; newCount: number } | null>(null)
  const [lastText, setLastText] = useState<MyText | null>(null)

  useEffect(() => {
    dueQueue(settings.newPerDay).then(setDue)
    db().then((d) => d.getAllFromIndex('texts', 'lastOpened')).then((t) => setLastText(t.at(-1) ?? null))
  }, [settings.newPerDay])

  const goal = settings.dailyGoal
  const pct = Math.min(1, stats.today / goal)
  const [hi, sub] = greeting(stats.today, goal, stats.streak)
  const C = 2 * Math.PI * 40
  const reviewCount = (due?.dueCount ?? 0) + (due?.newCount ?? 0)

  return (
    <div className="page" style={{ position: 'relative' }}>
      <div className="tone" aria-hidden="true" style={{ position: 'absolute', top: -40, right: -60, width: 240, height: 240, borderRadius: '50%', opacity: 0.8, zIndex: -1 }} />

      <header className="row" style={{ justifyContent: 'space-between' }}>
        <div className="row" style={{ alignItems: 'baseline', gap: 8 }}>
          <span style={{ fontFamily: 'var(--display)', fontSize: 34, fontWeight: 700, lineHeight: 1 }}>夏</span>
          <span style={{ fontSize: 15, fontWeight: 900, letterSpacing: '.12em' }}>NATSU</span>
        </div>
        <div className="row" style={{ gap: 8 }}>
          <span className="chip" style={{ minHeight: 32, cursor: 'default' }} aria-label={`${stats.streak} day streak`}><I.Flame />{stats.streak}日</span>
          <span className="badge" style={{ padding: '6px 11px', fontSize: 13 }}>Lv.{stats.level}</span>
        </div>
      </header>

      <section className="row" style={{ gap: 16 }}>
        <div style={{ position: 'relative', width: 96, height: 96, flexShrink: 0 }}>
          <svg width="96" height="96" viewBox="0 0 96 96" aria-hidden="true">
            <circle cx="48" cy="48" r="40" fill="#fff" stroke="var(--pink-2)" strokeWidth="10" />
            <circle cx="48" cy="48" r="40" fill="none" stroke="var(--rose)" strokeWidth="10" strokeLinecap="round"
              strokeDasharray={C} strokeDashoffset={C * (1 - pct)} transform="rotate(-90 48 48)" style={{ transition: 'stroke-dashoffset .6s' }} />
          </svg>
          <div style={{ position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}>
            <span style={{ fontSize: 24, fontWeight: 900, lineHeight: 1 }}>{stats.today}</span>
            <span className="small muted">/ {goal}</span>
          </div>
          <I.Sparkle className="twinkle" style={{ position: 'absolute', top: -6, right: -4 }} />
        </div>
        <div className="bubble grow">
          <p style={{ fontSize: 17, fontWeight: 900 }}>{hi}</p>
          <p className="small muted" style={{ marginTop: 4 }}>{sub}</p>
        </div>
      </section>

      {error && !data && <ErrorBox>教材を読み込めませんでした：{error}</ErrorBox>}
      {data?.offline && <ErrorBox>オフライン中：保存した教材を使っています。</ErrorBox>}

      <Link to="/review" className="btn primary" style={{ justifyContent: 'space-between', padding: '16px 18px', minHeight: 0, boxShadow: 'var(--pop)' }}>
        <span className="stack" style={{ gap: 2, textAlign: 'left' }}>
          <span style={{ fontSize: 12, letterSpacing: '.14em', opacity: 0.92 }}>今日の復習</span>
          <span style={{ fontSize: 26, lineHeight: 1.1 }}>{due ? `${reviewCount} 枚` : '…'}</span>
          <span style={{ fontSize: 12, fontWeight: 700, opacity: 0.92 }}>
            {due ? (reviewCount ? `復習 ${due.dueCount} · 新しい ${due.newCount}` : 'カードを追加してはじめよう') : ''}
          </span>
        </span>
        <span className="chip" style={{ color: 'var(--rose)' }}>はじめる <I.Next size={14} /></span>
      </Link>

      <Link to={lastText ? `/read/${lastText.id}` : '/read'} className="card list-item">
        <span className="tone-lav" style={{ width: 52, height: 64, flexShrink: 0, border: '2px solid var(--ink)', borderRadius: 6, backgroundColor: 'var(--lav)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'var(--display)', fontSize: 22, fontWeight: 700 }}>読</span>
        <span className="stack grow" style={{ gap: 4 }}>
          <span className="eyebrow" style={{ color: 'var(--violet)' }}>{lastText ? 'つづきを読む' : '日本語を読もう'}</span>
          <span style={{ fontSize: 15, fontWeight: 900, lineHeight: 1.3 }}>{lastText ? lastText.title : '好きな文章をはりつけて、ふりがな付きで読む'}</span>
        </span>
        <I.Next />
      </Link>

      <nav className="tiles" aria-label="Study">
        <Link className="tile" to="/browse/word" style={{ background: 'var(--pink)' }}><b>単語</b><span>{data ? `${data.bundle.words.length} words` : ' '}</span></Link>
        <Link className="tile" to="/browse/kanji"><b>漢字</b><span>{data ? `${data.bundle.kanji.length} kanji` : ' '}</span></Link>
        <Link className="tile" to="/browse/grammar" style={{ background: 'var(--lav)' }}><b>文法</b><span>{data ? `${data.allGrammar.length} points` : ' '}</span></Link>
        <Link className="tile" to="/library?tab=kotowaza"><b>諺</b><span>ことわざ</span></Link>
        <Link className="tile" to="/library" style={{ background: 'var(--butter)' }}><b>物語</b><span>stories</span></Link>
        <Link className="tile" to="/quiz"><b>問題</b><span>JLPT style</span></Link>
      </nav>
    </div>
  )
}
