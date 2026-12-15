import { useEffect, useMemo, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { Furi } from '../components/Furi'
import * as I from '../components/Icons'
import { QuestionBlock } from '../components/QuestionBlock'
import { Loading, PageHead } from '../components/Shell'
import { useApp } from '../lib/app'
import { useContent } from '../lib/content'
import { db } from '../lib/db'
import { stripFuri } from '../lib/furi'
import type { Key } from '../lib/i18n'
import { useKnown } from '../lib/known'
import { addCard, cardIdFor } from '../lib/srs'
import { canSpeak, speak } from '../lib/tts'

const TABS: [string, Key][] = [['stories', 'lib.stories'], ['phrases', 'lib.phrases'], ['kotowaza', 'lib.kotowaza'],
  ['exam', 'lib.exam'], ['listening', 'lib.listening']]

export default function Library() {
  const [params, setParams] = useSearchParams()
  const tab = params.get('tab') || 'stories'
  const { data } = useContent()
  const { settings, toast, t } = useApp()
  const known = useKnown(data)
  const [have, setHave] = useState<Set<string>>(new Set())
  const [open, setOpen] = useState<string | null>(null)
  const [showScript, setShowScript] = useState<Set<string>>(new Set())
  useEffect(() => { db().then((d) => d.getAllKeys('cards')).then((k) => setHave(new Set(k))) }, [])

  const scenes = useMemo(() => {
    const m = new Map<string, NonNullable<typeof data>['phrases']>()
    data?.phrases.forEach((p) => { if (!m.has(p.scene)) m.set(p.scene, []); m.get(p.scene)!.push(p) })
    return [...m.entries()]
  }, [data])

  if (!data) return <div className="page"><PageHead title={t('lib.title')} back={false} /><Loading /></div>
  // easiest first: N5 → N2
  const stories = [...(data.bundle.stories ?? [])].sort((a, b) => (b.level.jlpt ?? 0) - (a.level.jlpt ?? 0))
  const exams = data.bundle.readings ?? []

  return (
    <div className="page">
      <PageHead title={t('lib.title')} back={false} />
      <div className="filters" role="tablist" aria-label={t('lib.title')}>
        {TABS.map(([id, label]) => (
          <button key={id} role="tab" aria-selected={tab === id} className={`chip ${tab === id ? 'on' : ''}`}
            onClick={() => setParams({ tab: id })}>{t(label)}</button>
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
                <b lang="ja" style={{ fontSize: 16 }}>{stripFuri(r.title)}</b>
                {r.titleEn && <span className="small muted">{r.titleEn}</span>}
                <span className="row" style={{ gap: 6 }}>
                  {r.level.jlpt && <span className="badge">N{r.level.jlpt}</span>}
                  <span className="small muted">{t('quiz.count', { n: r.questions.length })}</span>
                </span>
              </span>
              <I.Next />
            </Link>
          ))}
          {tab === 'stories' && <p className="small muted center">{t('lib.moreStories')}</p>}
        </div>
      )}

      {tab === 'phrases' && scenes.map(([scene, list]) => (
        <section key={scene} className="stack" style={{ gap: 8 }}>
          <h2 style={{ fontSize: 16 }}>{scene}</h2>
          {list.map((p) => (
            <div key={p.id} className="card row" style={{ alignItems: 'flex-start' }}>
              <div className="grow stack" style={{ gap: 4 }}>
                <p lang="ja" style={{ fontSize: 18, fontWeight: 700, lineHeight: 2 }}><Furi text={p.jp} mode={settings.furigana} known={known} /></p>
                <p className="small">{p.en}</p>
                {p.note && <p className="small muted">{p.note}</p>}
              </div>
              <button className="icon-btn" aria-label={t('common.listen')} onClick={() => speak(p.jp, settings.tts.rate)}><I.Speaker size={18} /></button>
            </div>
          ))}
        </section>
      ))}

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
                  <button className="icon-btn" disabled={have.has(id)} aria-label={have.has(id) ? t('common.alreadyAdded') : t('common.add')}
                    style={have.has(id) ? { background: 'var(--pink)', color: 'var(--rose)' } : undefined}
                    onClick={async () => {
                      await addCard({ type: 'content', ref: { kind: 'kotowaza', id: k.id } })
                      setHave(new Set([...have, id])); toast(t('common.added'))
                    }}>{have.has(id) ? <I.Check size={18} /> : <I.Plus size={18} />}</button>
                </div>
                {isOpen && (
                  <div className="stack" style={{ gap: 6 }}>
                    <p className="small"><b>{t('lib.literal')}</b> {k.literal}</p>
                    {k.equivalent && <p className="small"><b>{t('lib.equivalent')}</b> {k.equivalent}</p>}
                    <div className="bubble up row" style={{ alignItems: 'flex-start' }}>
                      <div className="grow">
                        <p lang="ja" style={{ fontSize: 16, lineHeight: 2 }}><Furi text={k.example.jp} mode={settings.furigana} known={known} /></p>
                        <p className="small muted">{k.example.en}</p>
                      </div>
                      <button className="icon-btn" aria-label={t('common.listen')} onClick={() => speak(k.example.jp, settings.tts.rate)}><I.Speaker size={18} /></button>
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
          {!canSpeak() && <div className="error">{t('lib.noTts')}</div>}
          {data.bundle.listening.map((h) => (
            <div key={h.id} className="stack" style={{ gap: 8 }}>
              <div className="row">
                <button className="btn violet" onClick={() => speak(h.script, settings.tts.rate)}><I.Speaker size={18} />{t('common.listen')}</button>
                <button className="chip" aria-pressed={showScript.has(h.id)} onClick={() => {
                  const s = new Set(showScript); if (s.has(h.id)) s.delete(h.id); else s.add(h.id); setShowScript(s)
                }}>{t('lib.script')}</button>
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
