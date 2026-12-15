// Hand-drawn stroke icons (no emoji, no icon font). Decorative unless given a label.
import type { CSSProperties, SVGProps } from 'react'

type P = SVGProps<SVGSVGElement> & { size?: number }
const base = (size = 20): SVGProps<SVGSVGElement> => ({
  width: size, height: size, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor',
  strokeWidth: 2.2, strokeLinecap: 'round', strokeLinejoin: 'round', 'aria-hidden': true,
})

export const Home = ({ size, ...p }: P) => <svg {...base(size)} {...p}><path d="M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6h-6v6H4a1 1 0 0 1-1-1z" /></svg>
export const Book = ({ size, ...p }: P) => <svg {...base(size)} {...p}><path d="M2 5h7a3 3 0 0 1 3 3v12a2 2 0 0 0-2-2H2zM22 5h-7a3 3 0 0 0-3 3v12a2 2 0 0 1 2-2h8z" /></svg>
export const Cards = ({ size, ...p }: P) => <svg {...base(size)} {...p}><rect x="3" y="5" width="14" height="16" rx="2" /><path d="M7 3h12a2 2 0 0 1 2 2v14" /></svg>
export const Shelf = ({ size, ...p }: P) => <svg {...base(size)} {...p}><path d="M4 4v16M9 4v16M14 5l4 15M3 20h18" /></svg>
export const Me = ({ size, ...p }: P) => <svg {...base(size)} {...p}><circle cx="12" cy="8" r="4" /><path d="M4 21a8 8 0 0 1 16 0" /></svg>
export const Back = ({ size, ...p }: P) => <svg {...base(size)} strokeWidth={3} {...p}><path d="M15 6l-6 6 6 6" /></svg>
export const Close = ({ size, ...p }: P) => <svg {...base(size)} strokeWidth={3} {...p}><path d="M6 6l12 12M18 6L6 18" /></svg>
export const Next = ({ size, ...p }: P) => <svg {...base(size)} strokeWidth={3} {...p}><path d="M9 6l6 6-6 6" /></svg>
export const Speaker = ({ size, ...p }: P) => <svg {...base(size)} {...p}><path d="M4 9v6h4l5 4V5L8 9zM17 8a5 5 0 0 1 0 8M19.5 5.5a9 9 0 0 1 0 13" /></svg>
export const Plus = ({ size, ...p }: P) => <svg {...base(size)} strokeWidth={3} {...p}><path d="M12 5v14M5 12h14" /></svg>
export const Check = ({ size, ...p }: P) => <svg {...base(size)} strokeWidth={3} {...p}><path d="M5 12l5 5 9-10" /></svg>
export const Flame = ({ size = 14 }: { size?: number }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden="true">
    <path d="M12 2c1 4 6 6 6 12a6 6 0 0 1-12 0c0-3 2-5 3-6 0 2 1 3 2 3 0-3-1-6 1-9z" fill="#F08C3A" stroke="#3B1F3A" strokeWidth="1.6" strokeLinejoin="round" />
  </svg>
)
export const Sparkle = ({ size = 22, color = '#F5B700', className, style }: { size?: number; color?: string; className?: string; style?: CSSProperties }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden="true" className={className} style={style}>
    <path d="M12 0C13 8 16 11 24 12 16 13 13 16 12 24 11 16 8 13 0 12 8 11 11 8 12 0Z" fill={color} stroke="#3B1F3A" strokeWidth="1" />
  </svg>
)
