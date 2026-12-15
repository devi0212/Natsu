import { useEffect, useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { Furi } from '../components/Furi'
import * as I from '../components/Icons'
import { LangButton } from '../components/LangButton'
import { ErrorBox } from '../components/Shell'
import { useApp } from '../lib/app'
import { useContent, type Lookup } from '../lib/content'
import { db } from '../lib/db'
import { addCards, cardIdFor, dueQueue } from '../lib/srs'
import { speak } from '../lib/tts'
import type { JLPT, MyText } from '../types'

const LEVELS: JLPT[] = [5, 4, 3, 2]

/** Same pick for everyone on the same day; rotates through proverbs and beautiful words. */
function wordOfTheDay(c: Lookup) {
  const pool = [
    ...c.bundle.kotowaza.map((k) => ({ kind: 'kotowaza' as const, id: k.id, text: k.text, meaning: k.meaning, ex: k.example })),
    ...c.allWords.filter((w) => w.tags.includes('theme:beautiful'))
      .map((w) => ({ kind: 'word' as const, id: w.id, text: `${w.word}`, reading: w.reading, meaning: w.meaning, ex: w.examples[0] })),
  ]
  if (!pool.length) return null
  const day = Math.floor((Date.now() - new Date().getTimezoneOffset() * 60000) / 86400000)
  return pool[(day * 7) % pool.length]
}

export default function Home() {
  const { stats, settings, t, toast } = useApp()
  const { data, error } = useContent()
  const [due, setDue] = useState<{ dueCount: number; newCount: number } | null>(null)
  const [lastText, setLastText] = useState<MyText | null>(null)
  const [cardIds, setCardIds] = useState<Set<string>>(new Set())

  useEffect(() => {
    dueQueue(settings.newPerDay).then(setDue)
    db().then(async (d) => {
      const texts = await d.getAllFromIndex('texts', 'lastOpened')
      setLastText(texts.at(-1) ?? null)
      setCardIds(new Set(await d.getAllKeys('cards')))
    })
  }, [settings.newPerDay])

  const levelWords = useMemo(() => {
    const m = new Map<JLPT, string[]>()
    for (const lv of LEVELS) m.set(lv, [])
    data?.allWords.forEach((w) => { if (w.jlpt && m.has(w.jlpt)) m.get(w.jlpt)!.push(w.id) })
    return m
  }, [data])
  const wotd = useMemo(() => (data ? wordOfTheDay(data) : null), [data])

  async function startLevel(lv: JLPT) {
    const ids = levelWords.get(lv) ?? []
    const n = await addCards(ids.map((id) => ({ kind: 'word' as const, id })))
    const d = await db()
    setCardIds(new Set(await d.getAllKeys('cards')))
    setDue(await dueQueue(settings.newPerDay))
    toast(n ? t('common.addedN', { n }) : t('common.alreadyAdded'))
  }

  const goal = settings.dailyGoal
  const pct = Math.min(1, stats.today / goal)
  const [hi, sub] =
    stats.today >= goal ? [t('home.goalDone'), t('home.goalDoneSub')]
    : stats.today === 0 && stats.streak > 0 ? [t('home.welcomeBack'), t('home.streakSub', { n: stats.streak })]
    : stats.today === 0 ? [t('home.start'), t('home.startSub')]
    : [t('home.going'), t('home.goingSub', { n: goal - stats.today })]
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
        <div className="row" style={{ gap: 6 }}>
          <LangButton />
          <span className="chip" style={{ minHeight: 36, cursor: 'default', padding: '0 10px' }} aria-label={`${stats.streak} day streak`}><I.Flame />{stats.streak}</span>
          <span className="badge" style={{ padding: '6px 10px', fontSize: 13 }}>Lv.{stats.level}</span>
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

      {error && !data && <ErrorBox>{t('common.contentError', { e: error })}</ErrorBox>}
      {data?.offline && <ErrorBox>{t('common.offline')}</ErrorBox>}

      <Link to="/review" className="btn primary" style={{ justifyContent: 'space-between', padding: '16px 18px', minHeight: 0, boxShadow: 'var(--pop)' }}>
        <span className="stack" style={{ gap: 2, textAlign: 'left' }}>
          <span style={{ fontSize: 12, letterSpacing: '.14em', opacity: 0.92 }}>{t('home.reviewToday')}</span>
          <span style={{ fontSize: 26, lineHeight: 1.1 }}>{due ? t('home.cards', { n: reviewCount }) : '…'}</span>
          <span style={{ fontSize: 12, fontWeight: 700, opacity: 0.92 }}>
            {due ? (reviewCount ? t('home.dueNew', { d: due.dueCount, n: due.newCount }) : t('home.addToStart')) : ''}
          </span>
        </span>
        <span className="chip" style={{ color: 'var(--rose)' }}>{t('home.begin')} <I.Next size={14} /></span>
      </Link>

      {data && (
        <section className="stack" style={{ gap: 8 }}>
          <div>
            <h2 style={{ fontSize: 16 }}>{t('home.pickLevel')}</h2>
            <p className="small muted">{t('home.pickLevelSub')}</p>
          </div>
          <div className="level-grid">
            {LEVELS.map((lv) => {
              const ids = levelWords.get(lv) ?? []
              const have = ids.filter((id) => cardIds.has(cardIdFor({ type: 'content', ref: { kind: 'word', id } }))).length
              const p = ids.length ? have / ids.length : 0
              return (
                <button key={lv} className="level-btn" onClick={() => startLevel(lv)} aria-label={`N${lv}: ${have} / ${ids.length}`}>
                  <b>N{lv}</b>
                  <span className="bar" aria-hidden="true"><i style={{ width: `${p * 100}%` }} /></span>
                  <small>{have}/{ids.length}</small>
                </button>
              )
            })}
          </div>
        </section>
      )}

      {wotd && (
        <section className="panel tone" style={{ padding: 6 }}>
          <div style={{ background: '#fff', padding: '12px 14px' }} className="stack">
            <div className="row" style={{ justifyContent: 'space-between' }}>
              <span className="eyebrow" style={{ color: 'var(--rose)' }}>{t('home.daily')}</span>
              <button className="icon-btn" style={{ width: 38, height: 38 }} aria-label={t('common.listen')}
                onClick={() => speak(wotd.text, settings.tts.rate)}><I.Speaker size={16} /></button>
            </div>
            <p lang="ja" style={{ fontFamily: 'var(--display)', fontSize: 24, fontWeight: 700, lineHeight: 1.8 }}>
              <Furi text={wotd.text} />{'reading' in wotd && wotd.reading && <span className="small muted" style={{ fontFamily: 'var(--font)', marginLeft: 8 }}>{wotd.reading}</span>}
            </p>
            <p style={{ fontWeight: 700 }}>{wotd.meaning}</p>
            {wotd.ex && <p lang="ja" className="small" style={{ lineHeight: 2 }}><Furi text={wotd.ex.jp} mode={settings.furigana === 'off' ? 'off' : 'all'} /> <span className="muted">{wotd.ex.en}</span></p>}
          </div>
        </section>
      )}

      <Link to={lastText ? `/read/${lastText.id}` : '/read'} className="card list-item">
        <span className="tone-lav" style={{ width: 52, height: 64, flexShrink: 0, border: '2px solid var(--ink)', borderRadius: 6, backgroundColor: 'var(--lav)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'var(--display)', fontSize: 22, fontWeight: 700 }}>読</span>
        <span className="stack grow" style={{ gap: 4 }}>
          <span className="eyebrow" style={{ color: 'var(--violet)' }}>{lastText ? t('home.continue') : t('home.readSomething')}</span>
          <span style={{ fontSize: 15, fontWeight: 900, lineHeight: 1.3 }}>{lastText ? lastText.title : t('home.readHint')}</span>
        </span>
        <I.Next />
      </Link>

      <nav className="tiles" aria-label="Study">
        <Link className="tile" to="/browse/word" style={{ background: 'var(--pink)' }}><b>単語</b><span>{data ? `${data.allWords.length} ${t('tile.words')}` : ' '}</span></Link>
        <Link className="tile" to="/browse/kanji"><b>漢字</b><span>{data ? `${data.allKanji.length} ${t('tile.kanji')}` : ' '}</span></Link>
        <Link className="tile" to="/browse/grammar" style={{ background: 'var(--lav)' }}><b>文法</b><span>{data ? `${data.allGrammar.length} ${t('tile.grammar')}` : ' '}</span></Link>
        <Link className="tile" to="/library?tab=kotowaza"><b>諺</b><span>{t('tile.kotowaza')}</span></Link>
        <Link className="tile" to="/library" style={{ background: 'var(--butter)' }}><b>物語</b><span>{t('tile.stories')}</span></Link>
        <Link className="tile" to="/quiz"><b>問題</b><span>{t('tile.quiz')}</span></Link>
      </nav>
      <Link to="/library?tab=phrases" className="card list-item">
        <span style={{ fontFamily: 'var(--display)', fontSize: 22, fontWeight: 700 }}>話</span>
        <span className="grow"><b>{t('lib.phrases')}</b><span className="small muted" style={{ display: 'block' }}>{data ? `${data.phrases.length} ${t('tile.phrases')}` : ''}</span></span>
        <I.Next />
      </Link>
    </div>
  )
}
