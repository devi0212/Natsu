import { useApp } from '../lib/app'

/** One tap switches the app's labels between English and Japanese. */
export function LangButton() {
  const { settings, setSettings } = useApp()
  const next = settings.lang === 'en' ? 'ja' : 'en'
  return (
    <button className="chip lang-btn" onClick={() => setSettings({ ...settings, lang: next })}
      aria-label={next === 'ja' ? 'Switch app to Japanese' : '英語に切り替える'}>
      <span aria-hidden="true" className={settings.lang === 'en' ? 'on' : ''}>EN</span>
      <span aria-hidden="true" className={settings.lang === 'ja' ? 'on' : ''}>日本語</span>
    </button>
  )
}
