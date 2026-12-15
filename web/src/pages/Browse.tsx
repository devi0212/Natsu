// Browse words / kanji / grammar by group, and add them to review.
import { useEffect, useMemo, useState } from 'react'
import { useParams } from 'react-router-dom'
import { Furi } from '../components/Furi'
import * as I from '../components/Icons'
import { Loading, PageHead } from '../components/Shell'
import { useApp } from '../lib/app'
import { useContent, type Lookup } from '../lib/content'
import { db } from '../lib/db'
import { addCard, cardIdFor } from '../lib/srs'
import { speak } from '../lib/tts'
import type { ContentRef, Example } from '../types'

interface Row { ref: ContentRef; head: string; reading: string; meaning: string; examples: Example[]; group: string; groupLabel: string }

function rowsFor(kind: string, c: Lookup): Row[] {
  const tagLabel = (t: string) => { const i = c.bundle.tags[t]; return i ? `${i.jp}${i.en ? ` · ${i.en}` : ''}` : t }
  if (kind === 'word') {
    return c.bundle.words.map((w) => {
      const g = w.tags.find((t) => /^(theme|connector|affix|compound)/.test(t)) ?? 'other'
      return { ref: { kind: 'word', id: w.id }, head: w.word, reading: w.reading === w.word ? '' : w.reading,
        meaning: w.meaning, examples: w.examples, group: g, groupLabel: tagLabel(g) }
    })
  }
  if (kind === 'kanji') {
    return c.bundle.kanji.map((k) => ({ ref: { kind: 'kanji', id: k.id }, head: k.char,
      reading: [...k.on, ...k.kun].join('・'), meaning: `${k.meaning} · ${k.keyWord.word}（${k.keyWord.reading}）`,
      examples: k.examples, group: `N${k.jlpt ?? '?'}`, groupLabel: k.jlpt ? `JLPT N${k.jlpt}` : 'Other' }))
  }
  return c.allGrammar.map((g) => ({ ref: { kind: 'grammar', id: g.id }, head: g.pattern, reading: '',
    meaning: g.meaning, examples: g.examples, group: g.group, groupLabel: `${g.group}${g.jlpt ? ` · N${g.jlpt}` : ''}` }))
}

const TITLES: Record<string, string> = { word: '単語', kanji: '漢字', grammar: '文法' }

export default function Browse() {
  const { kind = 'word' } = useParams()
  const { data } = useContent()
  const { toast, settings } = useApp()
  const [q, setQ] = useState('')
  const [open, setOpen] = useState<string | null>(null)
  const [have, setHave] = useState<Set<string>>(new Set())

  useEffect(() => { db().then((d) => d.getAllKeys('cards')).then((k) => setHave(new Set(k))) }, [])

  const rows = useMemo(() => (data ? rowsFor(kind, data) : []), [data, kind])
  const filtered = useMemo(() => {
    const s = q.trim().toLowerCase()
    return s ? rows.filter((r) => (r.head + r.reading + r.meaning).toLowerCase().includes(s)) : rows
  }, [rows, q])
  const groups = useMemo(() => {
    const m = new Map<string, { label: string; rows: Row[] }>()
    for (const r of filtered) {
      if (!m.has(r.group)) m.set(r.group, { label: r.groupLabel, rows: [] })
      m.get(r.group)!.rows.push(r)
    }
    return [...m.values()]
  }, [filtered])

  if (!data) return <div className="page"><PageHead title={TITLES[kind] ?? kind} /><Loading /></div>

  const idOf = (ref: ContentRef) => cardIdFor({ type: 'content', ref })
  async function add(refs: ContentRef[]) {
    let n = 0
    for (const ref of refs) if ((await addCard({ type: 'content', ref })).created) n++
    setHave(new Set((await (await db()).getAllKeys('cards'))))
    toast(n ? `${n}枚 復習に追加しました` : 'もう追加されています')
  }

  return (
    <div className="page">
      <PageHead title={TITLES[kind] ?? kind} eyebrow={`${rows.length} items`} back="/" />
      <label className="field">
        <span className="sr-only" style={{ position: 'absolute', left: -9999 }}>Search</span>
        <input type="search" placeholder="さがす · search" value={q} onChange={(e) => setQ(e.target.value)} />
      </label>

      {groups.map((g) => {
        const missing = g.rows.filter((r) => !have.has(idOf(r.ref)))
        return (
          <section key={g.label} className="stack" style={{ gap: 8 }}>
            <div className="row" style={{ justifyContent: 'space-between' }}>
              <h2 style={{ fontSize: 15 }}>{g.label} <span className="muted small">{g.rows.length}</span></h2>
              {missing.length > 0 && (
                <button className="chip" onClick={() => add(missing.map((r) => r.ref))}><I.Plus size={14} />全部追加</button>
              )}
            </div>
            <div className="list">
              {g.rows.map((r) => {
                const id = idOf(r.ref), added = have.has(id), isOpen = open === id
                return (
                  <div key={id} className="card" style={{ padding: '10px 12px' }}>
                    <div className="row">
                      <button className="grow row" style={{ background: 'none', border: 0, padding: 0, textAlign: 'left', cursor: 'pointer', gap: 12 }}
                        aria-expanded={isOpen} onClick={() => setOpen(isOpen ? null : id)}>
                        <span style={{ fontFamily: 'var(--display)', fontSize: kind === 'kanji' ? 30 : 20, fontWeight: 700, minWidth: kind === 'kanji' ? 40 : 0 }}>{r.head}</span>
                        <span className="stack grow" style={{ gap: 0 }}>
                          {r.reading && <span className="small muted">{r.reading}</span>}
                          <span style={{ fontSize: 14 }}>{r.meaning}</span>
                        </span>
                      </button>
                      <button className="icon-btn" aria-label={added ? 'In review' : 'Add to review'} disabled={added}
                        style={added ? { background: 'var(--pink)', color: 'var(--rose)' } : undefined}
                        onClick={() => add([r.ref])}>{added ? <I.Check size={18} /> : <I.Plus size={18} />}</button>
                    </div>
                    {isOpen && r.examples.map((ex, i) => (
                      <div key={i} className="row" style={{ marginTop: 8, alignItems: 'flex-start' }}>
                        <div className="grow">
                          <p style={{ fontSize: 17, lineHeight: 2 }}><Furi text={ex.jp} mode={settings.furigana === 'off' ? 'off' : 'all'} /></p>
                          {ex.en && <p className="small muted">{ex.en}</p>}
                        </div>
                        <button className="icon-btn" aria-label="Listen" onClick={() => speak(ex.jp, settings.tts.rate)}><I.Speaker size={18} /></button>
                      </div>
                    ))}
                  </div>
                )
              })}
            </div>
          </section>
        )
      })}
      {groups.length === 0 && <p className="empty">見つかりませんでした</p>}
    </div>
  )
}

