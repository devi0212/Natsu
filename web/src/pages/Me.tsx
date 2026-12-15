import { useEffect, useRef, useState } from 'react'
import { PageHead } from '../components/Shell'
import { useApp } from '../lib/app'
import { db, exportAll, importAll } from '../lib/db'
import { levelProgress } from '../lib/stats'
import type { FuriMode } from '../types'

export default function Me() {
  const { settings, setSettings, stats, refreshStats, toast } = useApp()
  const [counts, setCounts] = useState({ cards: 0, reviews: 0, texts: 0 })
  const file = useRef<HTMLInputElement>(null)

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
      toast(`${n}枚のカードを読み込みました`)
      refreshStats()
    } catch (e) { toast((e as Error).message) }
  }

  return (
    <div className="page">
      <PageHead title="わたし" back={false} />
      <section className="panel" style={{ padding: 16 }}>
        <div className="row" style={{ justifyContent: 'space-between' }}>
          <span style={{ fontFamily: 'var(--display)', fontSize: 28, fontWeight: 700 }}>Lv.{stats.level}</span>
          <span className="small muted">{stats.xp} XP · {stats.streak}日連続</span>
        </div>
        <div className="progress" style={{ marginTop: 10 }}><div style={{ width: `${levelProgress(stats.xp) * 100}%` }} /></div>
        <p className="small muted" style={{ marginTop: 10 }}>カード {counts.cards} · 復習 {counts.reviews}回 · 読んだ文章 {counts.texts}</p>
      </section>

      <section className="stack">
        <h2 style={{ fontSize: 17 }}>設定</h2>
        <div className="field">ふりがな
          <div className="seg" role="group" aria-label="Furigana">
            {([['all', 'ぜんぶ'], ['unknown', '知らない語だけ'], ['off', 'なし']] as [FuriMode, string][]).map(([m, l]) => (
              <button key={m} aria-pressed={settings.furigana === m} onClick={() => setSettings({ ...settings, furigana: m })}>{l}</button>
            ))}
          </div>
        </div>
        <label className="field">1日の目標（問）
          <input type="number" min={5} max={300} value={settings.dailyGoal}
            onChange={(e) => setSettings({ ...settings, dailyGoal: Math.max(5, Number(e.target.value) || 30) })} />
        </label>
        <label className="field">1日の新しいカード
          <input type="number" min={0} max={100} value={settings.newPerDay}
            onChange={(e) => setSettings({ ...settings, newPerDay: Math.max(0, Number(e.target.value) || 0) })} />
        </label>
        <label className="field">読み上げの速さ（{settings.tts.rate.toFixed(2)}）
          <input type="range" min={0.6} max={1.3} step={0.05} value={settings.tts.rate}
            onChange={(e) => setSettings({ ...settings, tts: { rate: Number(e.target.value) } })} />
        </label>
      </section>

      <section className="stack">
        <h2 style={{ fontSize: 17 }}>データ</h2>
        <p className="small muted">データはこの端末のブラウザだけに保存されます。機種変更の前にバックアップしてね。</p>
        <div className="row wrap">
          <button className="btn" onClick={doExport}>バックアップを保存</button>
          <button className="btn" onClick={() => file.current?.click()}>バックアップを読み込む</button>
          <input ref={file} type="file" accept="application/json" hidden
            onChange={(e) => { const f = e.target.files?.[0]; if (f) doImport(f); e.target.value = '' }} />
        </div>
      </section>

      <p className="small muted center">Natsu 夏 · open source · 辞書: Jisho.org · 形態素解析: UniDic</p>
    </div>
  )
}
