import type { Analysis, DictEntry } from '../types'

const BASE = import.meta.env.VITE_API_BASE ?? ''

export class ApiError extends Error {
  status: number
  constructor(status: number, message: string) { super(message); this.status = status }
}

async function call<T>(path: string, init?: RequestInit): Promise<T> {
  let res: Response
  try {
    res = await fetch(BASE + path, init)
  } catch {
    throw new ApiError(0, 'Natsu’s server can’t be reached. Check your connection, or start the API.')
  }
  if (!res.ok) {
    let msg = `Request failed (${res.status})`
    try { const j = await res.json(); if (typeof j.detail === 'string') msg = j.detail } catch { /* not json */ }
    throw new ApiError(res.status, msg)
  }
  return res.json() as Promise<T>
}

const post = <T,>(path: string, body: unknown) =>
  call<T>(path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })

export const api = {
  analyze: (text: string) => post<Analysis>('/api/analyze', { text }),
  dict: (q: string) => call<{ results: DictEntry[] }>(`/api/dict?q=${encodeURIComponent(q)}&limit=3`),
  contentIndex: () => call<{ version: string; files: Record<string, number> }>('/api/content'),
  contentFile: <T,>(name: string) => call<T>(`/api/content/${name}`),
}
