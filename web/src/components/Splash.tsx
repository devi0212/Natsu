// Opening screen: shown while study material loads, and at least briefly so it doesn't flash.
import { useEffect, useState } from 'react'
import { useApp } from '../lib/app'
import { Sparkle } from './Icons'

const MIN_MS = 1100

export function Splash({ ready }: { ready: boolean }) {
  const { t } = useApp()
  const [minDone, setMinDone] = useState(false)
  const [gone, setGone] = useState(false)
  useEffect(() => { const id = window.setTimeout(() => setMinDone(true), MIN_MS); return () => window.clearTimeout(id) }, [])
  const leaving = ready && minDone
  useEffect(() => {
    if (!leaving) return
    const id = window.setTimeout(() => setGone(true), 450)
    return () => window.clearTimeout(id)
  }, [leaving])
  if (gone) return null

  return (
    <div className={`splash ${leaving ? 'leaving' : ''}`} role="status" aria-live="polite" aria-label="Natsu">
      <div className="splash-burst" aria-hidden="true" />
      <div className="splash-card">
        <Sparkle size={34} className="twinkle" style={{ position: 'absolute', top: -18, left: -14 }} />
        <Sparkle size={24} color="#F6B3C9" className="twinkle" style={{ position: 'absolute', bottom: -10, right: -12, animationDelay: '.5s' }} />
        <Sparkle size={18} color="#CDBDF5" className="twinkle" style={{ position: 'absolute', top: 8, right: -22, animationDelay: '.9s' }} />
        <span className="splash-kanji">夏</span>
      </div>
      <p className="splash-name">NATSU</p>
      <p className="splash-tag">{t('splash.tagline')}</p>
      <div className="splash-dots" aria-hidden="true"><span /><span /><span /></div>
    </div>
  )
}
