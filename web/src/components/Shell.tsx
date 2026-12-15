import type { ReactNode } from 'react'
import { NavLink, useNavigate } from 'react-router-dom'
import * as I from './Icons'

const LINKS = [
  { to: '/', label: '稽古', icon: I.Home, end: true },
  { to: '/read', label: '読む', icon: I.Book },
  { to: '/review', label: '復習', icon: I.Cards },
  { to: '/library', label: '本棚', icon: I.Shelf },
  { to: '/me', label: 'わたし', icon: I.Me },
]

export function Shell({ children }: { children: ReactNode }) {
  return (
    <div className="shell">
      <nav className="nav" aria-label="Main">
        <span className="brand" aria-hidden="true">夏</span>
        {LINKS.map(({ to, label, icon: Icon, end }) => (
          <NavLink key={to} to={to} end={end} className={({ isActive }) => (isActive ? 'active' : '')}>
            <Icon />{label}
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
  return (
    <header className="page-head">
      {back && (
        <button className="icon-btn" aria-label="Back"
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
  return <div className="empty"><I.Sparkle className="twinkle" size={28} /><p>よみこみ中…</p></div>
}

export function ErrorBox({ children }: { children: ReactNode }) {
  return <div className="error" role="alert">{children}</div>
}
