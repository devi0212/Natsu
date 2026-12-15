import { useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { Furi } from '../components/Furi'
import * as I from '../components/Icons'
import { QuestionBlock } from '../components/QuestionBlock'
import { Loading, PageHead } from '../components/Shell'
import { useApp } from '../lib/app'
import { useContent } from '../lib/content'
import { db } from '../lib/db'
import { stripFuri } from '../lib/furi'
import { useKnown } from '../lib/known'
import { addCard, cardIdFor } from '../lib/srs'
import { canSpeak, speak } from '../lib/tts'

const TABS = [['stories', '物語'], ['exam', '読解'], ['kotowaza', 'ことわざ'], ['listening', '聴解']] as const
type Tab = (typeof TABS)[number][0]

export default function Library() {
  const [params, setParams] = useSearchParams()
  const tab = (params.get('tab') as Tab) || 'stories'
  const { data } = useContent()
  const { settings, toast } = useApp()
  const known = useKnown(data)
  const [have, setHave] = useState<Set<string>>(new Set())
  const [open, setOpen] = useState<string | null>(null)
  const [showScript, setShowScript] = useState<Set<string>>(new Set())
  useEffect(() => { db().then((d) => d.getAllKeys('cards')).then((k) => setHave(new Set(k))) }, [])

  if (!data) return <div className="page"><PageHead title="本棚" back={false} /><Loading /></div>
  const stories = data.bundle.stories ?? []
  const exams = data.bundle.readings ?? []

  return (
    <div className="page">
      <PageHead title="本棚" eyebrow="Library" back={false} />
      <div className="seg" role="tablist" aria-label="Library sections">
        {TABS.map(([id, label]) => (
          <button key={id} role="tab" aria-selected={tab === id} aria-pressed={tab === id}
            onClick={() => setParams({ tab: id })}>{label}</button>
        ))}
      </div>

      {(tab === 'stories' || tab === 'exam') && (
        <div className="list">
          {(tab === 'stories' ? stories : exams).map((r) => (
            <Link key={r.id} to={`/read/content/${r.id}`} className="card list-item">
              <span className="tone" style={{ width: 52, height: 64, flexShrink: 0, border: '2px solid var(--ink)', borderRadius: 6, backgroundColor: tab === 'stories' ? 'var(--butter)' : 'var(--pink)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'var(--display)', fontSize: 22, fontWeight: 700 }}>
                {tab === 'stories' ? '話' : '読'}
              </span>
              <span className="grow stack" style={{ gap: 3 }}>
                <b style={{ fontSize: 16 }}>{stripFuri(r.title)}</b>
                {r.titleEn && <span className="small muted">{r.titleEn}</span>}
                <span className="row" style={{ gap: 6 }}>
                  {r.level.jlpt && <span className="badge">N{r.level.jlpt}</span>}
                  <span className="small muted">{r.questions.length}問</span>
                </span>
              </span>
              <I.Next />
            </Link>
          ))}
          {tab === 'stories' && <p className="small muted center">物語はこれから増えるよ。書いてみたい人は GitHub で教えてね。</p>}
        </div>
      )}

      {tab === 'kotowaza' && (
        <div className="list">
          {data.bundle.kotowaza.map((k) => {
            const id = cardIdFor({ type: 'content', ref: { kind: 'kotowaza', id: k.id } })
            const isOpen = open === k.id
            return (
              <div key={k.id} className="card stack" style={{ gap: 8 }}>
                <div className="row" style={{ alignItems: 'flex-start' }}>
                  <button className="grow" style={{ background: 'none', border: 0, padding: 0, textAlign: 'left', cursor: 'pointer' }}
                    aria-expanded={isOpen} onClick={() => setOpen(isOpen ? null : k.id)}>
                    <p lang="ja" style={{ fontFamily: 'var(--display)', fontSize: 21, fontWeight: 700, lineHeight: 2 }}><Furi text={k.text} /></p>
                    <p style={{ fontSize: 14 }}>{k.meaning}</p>
                  </button>
                  <button className="icon-btn" disabled={have.has(id)} aria-label={have.has(id) ? 'In review' : 'Add to review'}
                    style={have.has(id) ? { background: 'var(--pink)', color: 'var(--rose)' } : undefined}
                    onClick={async () => {
                      await addCard({ type: 'content', ref: { kind: 'kotowaza', id: k.id } })
                      setHave(new Set([...have, id])); toast('復習に追加しました')
                    }}>{have.has(id) ? <I.Check size={18} /> : <I.Plus size={18} />}</button>
                </div>
                {isOpen && (
                  <div className="stack" style={{ gap: 6 }}>
                    <p className="small"><b>直訳</b> {k.literal}</p>
                    {k.equivalent && <p className="small"><b>English</b> {k.equivalent}</p>}
                    <div className="bubble up row" style={{ alignItems: 'flex-start' }}>
                      <div className="grow">
                        <p lang="ja" style={{ fontSize: 16, lineHeight: 2 }}><Furi text={k.example.jp} mode={settings.furigana} known={known} /></p>
                        <p className="small muted">{k.example.en}</p>
                      </div>
                      <button className="icon-btn" aria-label="Listen" onClick={() => speak(k.example.jp, settings.tts.rate)}><I.Speaker size={18} /></button>
                    </div>
                  </div>
                )}
              </div>
            )
          })}
        </div>
      )}

      {tab === 'listening' && (
        <div className="stack">
          {!canSpeak() && <div className="error">このブラウザは読み上げに対応していません。</div>}
          {data.bundle.listening.map((h) => (
            <div key={h.id} className="stack" style={{ gap: 8 }}>
              <div className="row">
                <button className="btn violet" onClick={() => speak(h.script, settings.tts.rate)}><I.Speaker size={18} />聞く</button>
                <button className="chip" aria-pressed={showScript.has(h.id)} onClick={() => {
                  const s = new Set(showScript); if (s.has(h.id)) s.delete(h.id); else s.add(h.id); setShowScript(s)
                }}>スクリプト</button>
              </div>
              {showScript.has(h.id) && <div className="bubble up"><p lang="ja" style={{ lineHeight: 2 }}><Furi text={h.script} mode={settings.furigana} known={known} /></p></div>}
              <QuestionBlock q={{ id: h.id, prompt: h.prompt, choices: h.choices }} mode={settings.furigana} known={known} />
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
