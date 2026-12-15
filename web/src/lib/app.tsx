// App-wide state: settings, stats and the toast.
import { createContext, useCallback, useContext, useEffect, useRef, useState, type ReactNode } from 'react'
import type { Settings } from '../types'
import { DEFAULT_SETTINGS, getSettings, saveSettings } from './db'
import { translate, type Key } from './i18n'
import { computeStats, type Stats } from './stats'

interface AppState {
  settings: Settings
  setSettings: (s: Settings) => void
  stats: Stats
  refreshStats: () => void
  toast: (msg: string) => void
  t: (key: Key, vars?: Record<string, string | number>) => string
}

const empty: Stats = { xp: 0, level: 1, streak: 0, today: 0, studiedToday: false }
const Ctx = createContext<AppState>({
  settings: DEFAULT_SETTINGS, setSettings: () => {}, stats: empty, refreshStats: () => {}, toast: () => {},
  t: (key) => key,
})

export function AppProvider({ children }: { children: ReactNode }) {
  const [settings, setLocal] = useState<Settings>(DEFAULT_SETTINGS)
  const [stats, setStats] = useState<Stats>(empty)
  const [message, setMessage] = useState<string | null>(null)
  const timer = useRef<number | undefined>(undefined)

  useEffect(() => { getSettings().then(setLocal) }, [])
  const refreshStats = useCallback(() => { computeStats().then(setStats) }, [])
  useEffect(refreshStats, [refreshStats])

  const setSettings = useCallback((s: Settings) => { setLocal(s); saveSettings(s) }, [])
  const toast = useCallback((msg: string) => {
    setMessage(msg)
    window.clearTimeout(timer.current)
    timer.current = window.setTimeout(() => setMessage(null), 1800)
  }, [])

  const t = useCallback((key: Key, vars?: Record<string, string | number>) => translate(settings.lang, key, vars),
    [settings.lang])
  useEffect(() => { document.documentElement.lang = settings.lang }, [settings.lang])

  return (
    <Ctx.Provider value={{ settings, setSettings, stats, refreshStats, toast, t }}>
      {children}
      {message && <div className="toast" role="status">{message}</div>}
    </Ctx.Provider>
  )
}

export const useApp = () => useContext(Ctx)
