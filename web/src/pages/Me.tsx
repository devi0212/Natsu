import { useEffect, useRef, useState } from 'react'
import { PageHead } from '../components/Shell'
import { useApp } from '../lib/app'
import { db, exportAll, importAll } from '../lib/db'
import { levelProgress } from '../lib/stats'
import type { FuriMode } from '../types'

const REPO = 'https://github.com/devi0212/Natsu'

export default function Me() {
  const { settings, setSettings, stats, refreshStats, toast, t } = useApp()
  const [counts, setCounts] = useState({ cards: 0, reviews: 0, texts: 0 })
  const file = useRef<HTMLInputElement>(null)
  const standalone = typeof window !== 'undefined' && window.matchMedia?.('(display-mode: standalone)').matches

  useEffect(() => {
    db().then(async (d) => setCounts({ cards: await d.count('cards'), reviews: await d.count('reviews'), texts: await d.count('texts') }))
  }, [stats])

  async function doExport() {
    const blob = new Blob([JSON.stringify(await exportAll(), null, 1)], { type: 'application/json' })
    const a = document.createElement('a')
    a.href = URL.createObjectURL(blob)
    a.download = `natsu-backup-${new Date().toISOString().slice(0, 10)}.json`
    a.click()
    URL.revokeObjectURL(a.href)
  }
  async function doImport(f: File) {
    try {
      const n = await importAll(await f.text())
      toast(t('me.imported', { n }))
      refreshStats()
    } catch (e) { toast((e as Error).message) }
  }

  return (
    <div className="page">
      <PageHead title={t('me.title')} back={false} />
      <section className="panel" style={{ padding: 16 }}>
        <div className="row" style={{ justifyContent: 'space-between' }}>
          <span style={{ fontFamily: 'var(--display)', fontSize: 28, fontWeight: 700 }}>Lv.{stats.level}</span>
          <span className="small muted">{t('me.stats', { xp: stats.xp, s: stats.streak })}</span>
        </div>
        <div className="progress" style={{ marginTop: 10 }}><div style={{ width: `${levelProgress(stats.xp) * 100}%` }} /></div>
        <p className="small muted" style={{ marginTop: 10 }}>{t('me.counts', { c: counts.cards, r: counts.reviews, t: counts.texts })}</p>
      </section>

      {!standalone && (
        <section className="card tone-lav" style={{ backgroundColor: 'var(--lav)' }}>
          <p style={{ fontWeight: 900 }}>{t('me.install')}</p>
          <p className="small" style={{ marginTop: 4 }}>{t('me.installHint')}</p>
        </section>
      )}

      <section className="stack">
        <h2 style={{ fontSize: 17 }}>{t('me.settings')}</h2>
        <div className="field">{t('me.language')}
          <div className="seg" role="group" aria-label={t('me.language')}>
            <button aria-pressed={settings.lang === 'en'} onClick={() => setSettings({ ...settings, lang: 'en' })}>English</button>
            <button aria-pressed={settings.lang === 'ja'} onClick={() => setSettings({ ...settings, lang: 'ja' })}>日本語</button>
          </div>
        </div>
        <div className="field">{t('furi.label')}
          <div className="seg" role="group" aria-label={t('furi.label')}>
            {(['all', 'unknown', 'off'] as FuriMode[]).map((m) => (
              <button key={m} aria-pressed={settings.furigana === m} onClick={() => setSettings({ ...settings, furigana: m })}>{t(`furi.${m}`)}</button>
            ))}
          </div>
        </div>
        <label className="field">{t('me.goal')}
          <input type="number" min={5} max={300} value={settings.dailyGoal}
            onChange={(e) => setSettings({ ...settings, dailyGoal: Math.max(5, Number(e.target.value) || 30) })} />
        </label>
        <label className="field">{t('me.newPerDay')}
          <input type="number" min={0} max={100} value={settings.newPerDay}
            onChange={(e) => setSettings({ ...settings, newPerDay: Math.max(0, Number(e.target.value) || 0) })} />
        </label>
        <label className="field">{t('me.speed', { v: settings.tts.rate.toFixed(2) })}
          <input type="range" min={0.6} max={1.3} step={0.05} value={settings.tts.rate}
            onChange={(e) => setSettings({ ...settings, tts: { rate: Number(e.target.value) } })} />
        </label>
      </section>

      <section className="stack">
        <h2 style={{ fontSize: 17 }}>{t('me.data')}</h2>
        <p className="small muted">{t('me.dataNote')}</p>
        <div className="row wrap">
          <button className="btn" onClick={doExport}>{t('me.export')}</button>
          <button className="btn" onClick={() => file.current?.click()}>{t('me.import')}</button>
          <input ref={file} type="file" accept="application/json" hidden
            onChange={(e) => { const f = e.target.files?.[0]; if (f) doImport(f); e.target.value = '' }} />
        </div>
      </section>

      <section className="stack small muted" style={{ gap: 4 }}>
        <p>Natsu 夏 · open source · <a href={REPO} target="_blank" rel="noreferrer">GitHub</a></p>
        <p>Vocabulary: Jonathan Waller’s JLPT lists (CC BY) via open-anki-jlpt-decks. Kanji: KANJIDIC2 © EDRDG (CC BY-SA 4.0). Dictionary: Jisho.org / JMdict. Morphology: UniDic.</p>
        <p><a href={`${REPO}/blob/main/content/DATA_LICENSES.md`} target="_blank" rel="noreferrer">{t('me.credits')}</a></p>
      </section>
    </div>
  )
}
