// Browse words / kanji / grammar by level or theme, search everything, add to review.
import { useEffect, useMemo, useState } from 'react'
import { useParams } from 'react-router-dom'
import { Furi } from '../components/Furi'
import * as I from '../components/Icons'
import { Loading, PageHead } from '../components/Shell'
import { useApp } from '../lib/app'
import { useContent, type Lookup } from '../lib/content'
import { db } from '../lib/db'
import type { Key } from '../lib/i18n'
import { addCards, cardIdFor } from '../lib/srs'
import { speak } from '../lib/tts'
import type { ContentRef, Example, JLPT } from '../types'

interface Row { ref: ContentRef; head: string; reading: string; meaning: string; note?: string; examples: Example[]; jlpt?: JLPT; group: string }
type Filter = 'all' | `n${JLPT}` | 'themes'

const PAGE = 40
const EXTRA_TAGS: Record<string, { jp: string; en: string }> = {
  'theme:beautiful': { jp: '美しい言葉', en: 'Beautiful words' },
  'theme:food-labels': { jp: '食品表示', en: 'Food labels' },
}
const TITLES: Record<string, Key> = { word: 'browse.word', kanji: 'browse.kanji', grammar: 'browse.grammar' }

function rowsFor(kind: string, c: Lookup): Row[] {
  if (kind === 'word') {
    return c.allWords.map((w) => ({
      ref: { kind: 'word', id: w.id }, head: w.word, reading: w.reading === w.word ? '' : w.reading,
      meaning: w.meaning, note: w.note, examples: w.examples, jlpt: w.jlpt,
      group: w.tags.find((t) => /^(theme|connector|affix|compound)/.test(t)) ?? '',
    }))
  }
  if (kind === 'kanji') {
    return c.allKanji.map((k) => ({
      ref: { kind: 'kanji', id: k.id }, head: k.char, reading: [...k.on, ...k.kun].join('・'),
      meaning: k.keyWord.word ? `${k.meaning} · ${k.keyWord.word}（${k.keyWord.reading}）` : k.meaning,
      examples: k.examples, jlpt: k.jlpt, group: '',
    }))
  }
  return c.allGrammar.map((g) => ({
    ref: { kind: 'grammar', id: g.id }, head: g.pattern, reading: '', meaning: g.meaning,
    examples: g.examples, jlpt: g.jlpt, group: g.group,
  }))
}

export default function Browse() {
  const { kind = 'word' } = useParams()
  const { data } = useContent()
  const { toast, settings, t } = useApp()
  const [q, setQ] = useState('')
  const [filter, setFilter] = useState<Filter>('n5')
  const [shown, setShown] = useState<Record<string, number>>({})
  const [open, setOpen] = useState<string | null>(null)
  const [have, setHave] = useState<Set<string>>(new Set())
  const lang = settings.lang

  useEffect(() => { db().then((d) => d.getAllKeys('cards')).then((k) => setHave(new Set(k))) }, [])

  const rows = useMemo(() => (data ? rowsFor(kind, data) : []), [data, kind])
  const levels = useMemo(() => [...new Set(rows.map((r) => r.jlpt).filter(Boolean))].sort((a, b) => b! - a!) as JLPT[], [rows])
  const hasThemes = kind === 'word'

  const groups = useMemo(() => {
    const s = q.trim().toLowerCase()
    const label = (tag: string) => {
      const info = data?.bundle.tags[tag] ?? EXTRA_TAGS[tag]
      if (!info) return tag
      return lang === 'en' && info.en ? `${info.en} · ${info.jp}` : `${info.jp}${info.en ? ` · ${info.en}` : ''}`
    }
    let pool = rows
    if (s) pool = rows.filter((r) => (r.head + r.reading + r.meaning).toLowerCase().includes(s))
    else if (filter === 'themes') pool = rows.filter((r) => r.group)
    else if (filter !== 'all') pool = rows.filter((r) => r.jlpt === Number(filter.slice(1)))
    const m = new Map<string, { key: string; label: string; rows: Row[] }>()
    for (const r of pool) {
      const key = s ? 'search' : filter === 'themes' || kind === 'grammar' ? r.group || 'other' : `n${r.jlpt ?? '?'}`
      const lab = s ? t('common.search') : filter === 'themes' ? label(key) : kind === 'grammar' ? `${r.group}` : r.jlpt ? `JLPT N${r.jlpt}` : '—'
      if (!m.has(key)) m.set(key, { key, label: lab, rows: [] })
      m.get(key)!.rows.push(r)
    }
    return [...m.values()]
  }, [rows, q, filter, kind, data, lang, t])

  if (!data) return <div className="page"><PageHead title={t(TITLES[kind] ?? 'browse.word')} /><Loading /></div>

  const idOf = (ref: ContentRef) => cardIdFor({ type: 'content', ref })
  async function add(refs: ContentRef[]) {
    const n = await addCards(refs)
    setHave(new Set(await (await db()).getAllKeys('cards')))
    toast(n ? t('common.addedN', { n }) : t('common.alreadyAdded'))
  }
  const filters: Filter[] = ['all', ...levels.map((l) => `n${l}` as Filter), ...(hasThemes ? ['themes' as Filter] : [])]

  return (
    <div className="page">
      <PageHead title={t(TITLES[kind] ?? 'browse.word')} eyebrow={t('common.items', { n: rows.length })} back="/" />
      <label className="field">
        <span style={{ position: 'absolute', left: -9999 }}>{t('common.search')}</span>
        <input type="search" placeholder={`${t('common.search')} · 日本語 / English`} value={q} onChange={(e) => setQ(e.target.value)} />
      </label>
      {!q && (
        <div className="filters" role="group" aria-label="Filter">
          {filters.map((f) => (
            <button key={f} className={`chip ${filter === f ? 'on' : ''}`} aria-pressed={filter === f} onClick={() => setFilter(f)}>
              {f === 'all' ? t('common.all') : f === 'themes' ? t('browse.themes') : f.toUpperCase()}
            </button>
          ))}
        </div>
      )}

      {groups.map((g) => {
        const missing = g.rows.filter((r) => !have.has(idOf(r.ref)))
        const limit = shown[g.key] ?? PAGE
        return (
          <section key={g.key} className="stack" style={{ gap: 8 }}>
            <div className="row" style={{ justifyContent: 'space-between' }}>
              <h2 style={{ fontSize: 15 }}>{g.label} <span className="muted small">{g.rows.length}</span></h2>
              {missing.length > 0 && !q && (
                <button className="chip" onClick={() => add(missing.map((r) => r.ref))}><I.Plus size={14} />{t('common.addAll')}</button>
              )}
            </div>
            <div className="list">
              {g.rows.slice(0, limit).map((r) => {
                const id = idOf(r.ref), added = have.has(id), isOpen = open === id
                return (
                  <div key={id} className="card" style={{ padding: '10px 12px' }}>
                    <div className="row">
                      <button className="grow row" style={{ background: 'none', border: 0, padding: 0, textAlign: 'left', cursor: 'pointer', gap: 12 }}
                        aria-expanded={isOpen} onClick={() => setOpen(isOpen ? null : id)}>
                        <span lang="ja" style={{ fontFamily: 'var(--display)', fontSize: kind === 'kanji' ? 30 : 20, fontWeight: 700, minWidth: kind === 'kanji' ? 40 : 0 }}>{r.head}</span>
                        <span className="stack grow" style={{ gap: 0 }}>
                          {r.reading && <span className="small muted" lang="ja">{r.reading}</span>}
                          <span style={{ fontSize: 14 }}>{r.meaning}</span>
                        </span>
                        {r.jlpt && filter === 'all' && <span className="badge soft">N{r.jlpt}</span>}
                      </button>
                      <button className="icon-btn" aria-label={added ? t('common.alreadyAdded') : t('common.add')} disabled={added}
                        style={added ? { background: 'var(--pink)', color: 'var(--rose)' } : undefined}
                        onClick={() => add([r.ref])}>{added ? <I.Check size={18} /> : <I.Plus size={18} />}</button>
                    </div>
                    {isOpen && (
                      <div className="stack" style={{ gap: 6, marginTop: 8 }}>
                        {r.note && <p className="small muted">{r.note}</p>}
                        <button className="chip" style={{ alignSelf: 'flex-start' }} onClick={() => speak(r.reading || r.head, settings.tts.rate)}><I.Speaker size={14} />{t('common.listen')}</button>
                        {r.examples.map((ex, i) => (
                          <div key={i} className="row" style={{ alignItems: 'flex-start' }}>
                            <div className="grow">
                              <p lang="ja" style={{ fontSize: 17, lineHeight: 2 }}><Furi text={ex.jp} mode={settings.furigana === 'off' ? 'off' : 'all'} /></p>
                              {ex.en && <p className="small muted">{ex.en}</p>}
                            </div>
                            <button className="icon-btn" aria-label={t('common.listen')} onClick={() => speak(ex.jp, settings.tts.rate)}><I.Speaker size={18} /></button>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                )
              })}
            </div>
            {g.rows.length > limit && (
              <button className="btn ghost" onClick={() => setShown({ ...shown, [g.key]: limit + PAGE * 2 })}>
                {t('common.showMore', { n: Math.min(PAGE * 2, g.rows.length - limit) })}
              </button>
            )}
          </section>
        )
      })}
      {groups.length === 0 && <p className="empty">{t('common.notFound')}</p>}
    </div>
  )
}
