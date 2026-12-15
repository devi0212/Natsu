import type { ReactNode } from 'react'
import { NavLink, useNavigate } from 'react-router-dom'
import { useApp } from '../lib/app'
import type { Key } from '../lib/i18n'
import * as I from './Icons'

const LINKS: { to: string; label: Key; icon: typeof I.Home; end?: boolean }[] = [
  { to: '/', label: 'nav.home', icon: I.Home, end: true },
  { to: '/read', label: 'nav.read', icon: I.Book },
  { to: '/review', label: 'nav.review', icon: I.Cards },
  { to: '/library', label: 'nav.library', icon: I.Shelf },
  { to: '/me', label: 'nav.me', icon: I.Me },
]

export function Shell({ children }: { children: ReactNode }) {
  const { t } = useApp()
  return (
    <div className="shell">
      <nav className="nav" aria-label="Main">
        <span className="brand" aria-hidden="true">夏</span>
        {LINKS.map(({ to, label, icon: Icon, end }) => (
          <NavLink key={to} to={to} end={end} className={({ isActive }) => (isActive ? 'active' : '')}>
            <Icon />{t(label)}
          </NavLink>
        ))}
      </nav>
      <div className="main">{children}</div>
    </div>
  )
}

export function PageHead({ title, eyebrow, back = true, right }: {
  title: ReactNode; eyebrow?: string; back?: boolean | string; right?: ReactNode
}) {
  const nav = useNavigate()
  const { t } = useApp()
  return (
    <header className="page-head">
      {back && (
        <button className="icon-btn" aria-label={t('common.back')}
          onClick={() => (typeof back === 'string' ? nav(back) : nav(-1))}><I.Back size={18} /></button>
      )}
      <div className="grow">
        {eyebrow && <p className="eyebrow">{eyebrow}</p>}
        <h1>{title}</h1>
      </div>
      {right}
    </header>
  )
}

export function Loading() {
  const { t } = useApp()
  return <div className="empty"><I.Sparkle className="twinkle" size={28} /><p>{t('common.loading')}</p></div>
}

export function ErrorBox({ children }: { children: ReactNode }) {
  return <div className="error" role="alert">{children}</div>
}
