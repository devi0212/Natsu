import { useEffect, useMemo, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { Furi } from '../components/Furi'
import * as I from '../components/Icons'
import { ErrorBox, Loading, PageHead } from '../components/Shell'
import { QuestionBlock } from '../components/QuestionBlock'
import { api, ApiError } from '../lib/api'
import { useApp } from '../lib/app'
import { useContent } from '../lib/content'
import { db, uid } from '../lib/db'
import { parseFuri, stripFuri } from '../lib/furi'
import { showReading, useKnown } from '../lib/known'
import { addCard } from '../lib/srs'
import { speak } from '../lib/tts'
import type { Analysis, DictEntry, FuriMode, MyText, Reading, Token } from '../types'

const PLAIN_POS = new Set(['Punctuation', 'Symbol', 'Space'])

/** The sentence around a token, as furigana markup (for a card's context). */
function sentenceAround(text: string, a: Analysis, tokenIndex: number) {
  const t = a.tokens[tokenIndex]
  let s = t.start, e = t.end
  while (s > 0 && !/[。！？!?\n]/.test(text[s - 1])) s--
  while (e < text.length && !/[。！？!?\n]/.test(text[e])) e++
  if (e < text.length && text[e] !== '\n') e++
  let out = '', pos = s
  for (const tok of a.tokens) {
    if (tok.end <= s || tok.start >= e) continue
    out += text.slice(pos, tok.start) + tok.furi
    pos = tok.end
  }
  return (out + text.slice(pos, e)).trim()
}

// ---------------------------------------------------------------- start screen
function ReaderHome() {
  const nav = useNavigate()
  const { t } = useApp()
  const [text, setText] = useState('')
  const [texts, setTexts] = useState<MyText[]>([])
  useEffect(() => { db().then((d) => d.getAllFromIndex('texts', 'lastOpened')).then((t) => setTexts(t.reverse())) }, [])

  async function start() {
    const body = text.trim()
    if (!body) return
    const firstLine = body.split('\n')[0]
    const entry: MyText = { id: uid(), title: firstLine.length > 24 ? firstLine.slice(0, 24) + '…' : firstLine,
      source: 'paste', body, createdAt: new Date(), lastOpened: new Date() }
    await (await db()).put('texts', entry)
    nav(`/read/${entry.id}`)
  }

  return (
    <div className="page">
      <PageHead title={t('reader.title')} back={false} />
      <div className="panel tone" style={{ padding: 6 }}>
        <div style={{ background: '#fff', padding: 14 }} className="stack">
          <label className="field">
            {t('reader.paste')}
            <textarea value={text} onChange={(e) => setText(e.target.value)} lang="ja"
              placeholder="例：近年、地球温暖化をはじめとする環境問題が深刻になっている。" />
          </label>
          <button className="btn primary" disabled={!text.trim()} onClick={start}>{t('reader.go')}</button>
        </div>
      </div>
      <Link to="/library" className="card list-item">
        <span className="grow"><b>{t('reader.fromLibrary')}</b><span className="small muted" style={{ display: 'block' }}>{t('reader.fromLibrarySub')}</span></span><I.Next />
      </Link>
      {texts.length > 0 && (
        <section className="stack">
          <h2 style={{ fontSize: 15 }}>{t('reader.recent')}</h2>
          <div className="list">
            {texts.map((t) => (
              <Link key={t.id} to={`/read/${t.id}`} className="card list-item">
                <span className="grow">{t.title}</span>
                <span className="small muted">{t.lastOpened.toLocaleDateString()}</span>
              </Link>
            ))}
          </div>
        </section>
      )}
    </div>
  )
}

// ---------------------------------------------------------------- reading view
type Sel = { kind: 'token'; index: number } | { kind: 'grammar'; id: string } | null

function ReaderView({ title, eyebrow, text, reading, textId }: {
  title: string; eyebrow: string; text: string; reading?: Reading; textId: string
}) {
  const { data } = useContent()
  const { settings, setSettings, toast, refreshStats, t } = useApp()
  const known = useKnown(data)
  const [analysis, setAnalysis] = useState<Analysis | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [sel, setSel] = useState<Sel>(null)
  const [dict, setDict] = useState<{ q: string; results: DictEntry[] | null; error?: string } | null>(null)
  const mode = settings.furigana

  useEffect(() => {
    setAnalysis(null); setError(null)
    api.analyze(text).then(setAnalysis).catch((e: ApiError) => setError(e.message))
  }, [text])

  const grammarTokens = useMemo(() => {
    const s = new Set<number>()
    analysis?.grammar.forEach((h) => { for (let i = h.tokenStart; i < h.tokenEnd; i++) s.add(i) })
    return s
  }, [analysis])

  const selTok: Token | null = sel?.kind === 'token' && analysis ? analysis.tokens[sel.index] : null
  const contentWord = selTok?.contentId ? data?.word.get(selTok.contentId) : undefined

  useEffect(() => {
    if (!selTok || contentWord) { setDict(null); return }
    const q = selTok.lemma
    setDict({ q, results: null })
    api.dict(q).then((r) => setDict({ q, results: r.results }))
      .catch((e: ApiError) => setDict({ q, results: [], error: e.message }))
  }, [selTok, contentWord])

  async function addSelected() {
    if (!analysis || !sel) return
    let created = false
    if (sel.kind === 'grammar') {
      created = (await addCard({ type: 'content', ref: { kind: 'grammar', id: sel.id } })).created
    } else if (contentWord) {
      created = (await addCard({ type: 'content', ref: { kind: 'word', id: contentWord.id } })).created
    } else if (selTok) {
      const entry = dict?.results?.[0]
      const meaning = entry?.senses[0]?.meanings.join(', ') ?? ''
      created = (await addCard({ type: 'mined', word: selTok.lemma, reading: selTok.lemmaReading,
        meaning, context: sentenceAround(text, analysis, sel.index), textId })).created
    }
    toast(created ? t('common.added') : t('common.alreadyAdded'))
    refreshStats()
  }

  const setMode = (m: FuriMode) => setSettings({ ...settings, furigana: m })

  function renderToken(t: Token, i: number) {
    if (PLAIN_POS.has(t.pos)) return <span key={i}>{t.surface}</span>
    const segs = parseFuri(t.furi)
    const cls = ['tok', grammarTokens.has(i) ? 'gram' : '',
      sel?.kind === 'token' && sel.index === i ? 'sel' : ''].join(' ')
    return (
      <button key={i} className={cls} onClick={() => setSel({ kind: 'token', index: i })}>
        {segs.map((s, j) => s.rt && showReading(s.text, mode, known, t.lemma)
          ? <ruby key={j}>{s.text}<rt>{s.rt}</rt></ruby> : <span key={j}>{s.text}</span>)}
      </button>
    )
  }

  function renderText(a: Analysis) {
    const out: React.ReactNode[] = []
    let pos = 0
    a.tokens.forEach((t, i) => {
      if (t.start > pos) out.push(<span key={`g${i}`}>{text.slice(pos, t.start)}</span>)
      out.push(renderToken(t, i))
      pos = t.end
    })
    if (pos < text.length) out.push(<span key="end">{text.slice(pos)}</span>)
    return out
  }

  const g = sel?.kind === 'grammar' ? data?.grammar.get(sel.id) : undefined
  const hitIds = [...new Set(analysis?.grammar.map((h) => h.grammarId) ?? [])]

  return (
    <div className="page">
      <PageHead title={title} eyebrow={eyebrow} />
      <div className="seg" role="group" aria-label={t('furi.label')}>
        {(['all', 'unknown', 'off'] as const).map((m) => (
          <button key={m} aria-pressed={mode === m} onClick={() => setMode(m)}>{t(`furi.${m}`)}</button>
        ))}
      </div>

      <article className="panel tone" style={{ padding: 6 }}>
        <div className="reading" lang="ja" style={{ background: '#fff', padding: '12px 14px', whiteSpace: 'pre-wrap' }}>
          {error ? <ErrorBox>{error}</ErrorBox> : analysis ? renderText(analysis) : <Loading />}
        </div>
      </article>

      <div className="row wrap">
        <button className="chip" onClick={() => speak(text, settings.tts.rate)}><I.Speaker size={16} />{t('reader.readAloud')}</button>
        {analysis && analysis.kanji.length > 0 && <span className="small muted">{t('reader.kanjiCount', { n: analysis.kanji.length })}</span>}
      </div>

      {hitIds.length > 0 && analysis && (
        <section className="stack" style={{ gap: 8 }}>
          <p className="eyebrow">{t('reader.grammarHere')}</p>
          <div className="row wrap" style={{ gap: 8 }}>
            {hitIds.map((id) => {
              const info = analysis.grammarInfo[id]
              return (
                <button key={id} className={`chip ${sel?.kind === 'grammar' && sel.id === id ? 'on' : ''}`}
                  onClick={() => setSel({ kind: 'grammar', id })}>
                  {info?.pattern ?? id}{info?.jlpt && <span className="badge">N{info.jlpt}</span>}
                </button>
              )
            })}
          </div>
        </section>
      )}

      {reading && reading.questions.length > 0 && (
        <section className="stack">
          <h2 style={{ fontSize: 17 }}>{t('reader.questions')}</h2>
          {reading.questions.map((q) => <QuestionBlock key={q.id} q={q} mode={mode} known={known} />)}
        </section>
      )}

      {sel && (
        <>
          <div className="scrim" onClick={() => setSel(null)} aria-hidden="true" />
          <div className="sheet" role="dialog" aria-label="Details">
            <div className="grab" aria-hidden="true" />
            {sel.kind === 'token' && selTok && (
              <>
                <div className="row" style={{ alignItems: 'flex-end', justifyContent: 'space-between' }}>
                  <div>
                    <p className="small" style={{ fontWeight: 700, color: 'var(--ink-faint)' }}>{selTok.lemmaReading}</p>
                    <p style={{ fontFamily: 'var(--display)', fontSize: 34, fontWeight: 700, lineHeight: 1.1 }}>{selTok.lemma}</p>
                  </div>
                  <span className="badge soft">{contentWord?.jlpt ? `N${contentWord.jlpt}` : selTok.pos}</span>
                </div>
                {contentWord ? <p>{contentWord.meaning}</p>
                  : !dict || dict.results === null ? <p className="muted">{t('reader.searching')}</p>
                  : dict.error ? <p className="muted">{dict.error}</p>
                  : dict.results.length === 0 ? <p className="muted">{t('reader.notInDict')}</p>
                  : dict.results.slice(0, 2).map((e, i) => (
                    <div key={i}>
                      {i > 0 && <p className="small muted">{e.word}（{e.reading}）</p>}
                      <p>{e.senses.slice(0, 2).map((s) => s.meanings.join(', ')).join(' / ')}</p>
                    </div>
                  ))}
                {selTok.surface !== selTok.lemma && <p className="small muted">{t('reader.inThisText', { s: selTok.surface, c: selTok.conj || selTok.pos })}</p>}
              </>
            )}
            {sel.kind === 'grammar' && (
              <>
                <p style={{ fontFamily: 'var(--display)', fontSize: 30, fontWeight: 700 }}>{g?.pattern ?? analysis?.grammarInfo[sel.id]?.pattern}</p>
                <p>{g?.meaning ?? analysis?.grammarInfo[sel.id]?.meaning}</p>
                {g?.examples[0] && <p style={{ fontSize: 17, lineHeight: 2 }}><Furi text={g.examples[0].jp} />{g.examples[0].en && <span className="small muted" style={{ display: 'block', lineHeight: 1.4 }}>{g.examples[0].en}</span>}</p>}
              </>
            )}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, minmax(0, 1fr))', gap: 10 }}>
              <button className="btn primary" onClick={addSelected}><I.Plus size={16} />{t('common.add')}</button>
              <button className="btn violet" onClick={() => speak(sel.kind === 'token' && selTok ? selTok.lemma : stripFuri(g?.examples[0]?.jp ?? ''), settings.tts.rate)}><I.Speaker size={16} />{t('common.listen')}</button>
            </div>
          </div>
        </>
      )}
    </div>
  )
}

// ---------------------------------------------------------------- routes
export function ReaderText() {
  const { id = '' } = useParams()
  const { t: tr } = useApp()
  const [t, setT] = useState<MyText | null | undefined>(undefined)
  useEffect(() => {
    db().then(async (d) => {
      const found = await d.get('texts', id)
      if (found) { found.lastOpened = new Date(); await d.put('texts', found) }
      setT(found ?? null)
    })
  }, [id])
  if (t === undefined) return <div className="page"><Loading /></div>
  if (t === null) return <div className="page"><PageHead title={tr('reader.title')} /><ErrorBox>{tr('reader.textMissing')}</ErrorBox></div>
  return <ReaderView title={t.title} eyebrow={tr('reader.title')} text={t.body} textId={t.id} />
}

export function ReaderContent() {
  const { id = '' } = useParams()
  const { data } = useContent()
  const { t } = useApp()
  const r = data?.reading.get(id)
  useEffect(() => {
    if (!r) return
    db().then(async (d) => {
      const tid = `content:${r.id}`
      const existing = await d.get('texts', tid)
      await d.put('texts', { id: tid, title: stripFuri(r.title), source: 'content', body: r.paragraphs.map(stripFuri).join('\n'),
        contentRef: { kind: 'reading', id: r.id }, createdAt: existing?.createdAt ?? new Date(), lastOpened: new Date() })
    })
  }, [r])
  if (!data) return <div className="page"><Loading /></div>
  if (!r) return <div className="page"><PageHead title={t('reader.title')} /><ErrorBox>{t('common.notFound')}</ErrorBox></div>
  const eyebrow = r.kind === 'story' ? `物語${r.level.jlpt ? ` · N${r.level.jlpt}` : ''}` : `読解 · N${r.level.jlpt ?? ''}`
  return <ReaderView title={stripFuri(r.title)} eyebrow={eyebrow} text={r.paragraphs.map(stripFuri).join('\n')}
    reading={r} textId={`content:${r.id}`} />
}

export default ReaderHome
