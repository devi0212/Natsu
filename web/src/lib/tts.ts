// Text-to-speech with the browser's own Japanese voice (free, works offline on most phones).
import { stripFuri } from './furi'

export const canSpeak = () => typeof window !== 'undefined' && 'speechSynthesis' in window

export function speak(markup: string, rate = 0.95) {
  if (!canSpeak()) return
  const synth = window.speechSynthesis
  synth.cancel()
  const u = new SpeechSynthesisUtterance(stripFuri(markup))
  u.lang = 'ja-JP'
  u.rate = rate
  const voice = synth.getVoices().find((v) => v.lang.replace('_', '-').startsWith('ja'))
  if (voice) u.voice = voice
  synth.speak(u)
}
