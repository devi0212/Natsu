import streamlit as st
import pykakasi
import fugashi
import requests
import os
from collections import Counter, defaultdict
from datetime import datetime


st.set_page_config(
    page_title="Natsu · 夏",
    page_icon="🌸",
    layout="wide",
    initial_sidebar_state="expanded"
)


_CSS = """
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+JP:wght@300;400;600&family=Noto+Sans+JP:wght@300;400;500&family=Space+Mono:wght@400;700&display=swap" rel="stylesheet">
<style>
:root {
    --ink:        #1a1410;
    --ink-soft:   #3d3530;
    --ink-muted:  #7a6e68;
    --paper:      #f7f3ee;
    --paper-alt:  #ede8e0;
    --paper-warm: #e8e0d4;
    --red:        #c0392b;
    --amber:      #d4750a;
    --teal:       #1a6b6b;
    --border:     #d4cdc4;
    --radius:     4px;
    --sidebar-bg: #171210;
}
.stApp { background: var(--paper); font-family: 'Noto Sans JP', sans-serif; color: var(--ink); }
.stApp > header { background: transparent !important; }
.block-container { padding-top: 1.5rem; max-width: 1120px; }
section[data-testid="stSidebar"] { background: var(--sidebar-bg) !important; }
section[data-testid="stSidebar"] * { color: #e8e0d4 !important; }
section[data-testid="stSidebar"] input { background: #2a2420 !important; border: 1px solid #3a3430 !important; color: #e8e0d4 !important; }
section[data-testid="stSidebar"] [data-testid="stMetric"] { background: #2a2420; border-radius: var(--radius); padding: 10px; }
section[data-testid="stSidebar"] [data-testid="stMetricValue"] { font-family: 'Space Mono', monospace !important; }
h1,h2,h3 { font-family: 'Noto Serif JP', serif; color: var(--ink); }
.natsu-header { display: flex; align-items: flex-end; gap: 1.2rem; padding: 1.5rem 0 1.2rem; border-bottom: 2px solid var(--ink); margin-bottom: 1.8rem; }
.natsu-logo { font-family: 'Noto Serif JP', serif; font-size: 2.4rem; font-weight: 300; color: var(--ink); line-height: 1; }
.natsu-logo em { color: var(--red); font-style: normal; }
.natsu-sub { font-family: 'Space Mono', monospace; font-size: 0.68rem; letter-spacing: 0.18em; text-transform: uppercase; color: var(--ink-muted); }
.sec-label { font-family: 'Space Mono', monospace; font-size: 0.66rem; letter-spacing: 0.2em; text-transform: uppercase; color: var(--ink-muted); border-left: 3px solid var(--red); padding-left: 10px; margin: 1.6rem 0 0.9rem; }
.stTextArea textarea { background: white !important; border: 1px solid var(--border) !important; border-radius: var(--radius) !important; font-family: 'Noto Serif JP', serif !important; font-size: 1.1rem !important; line-height: 1.9 !important; color: var(--ink) !important; padding: 1rem !important; }
.stTextArea textarea:focus { border-color: var(--ink) !important; }
.stButton > button { font-family: 'Space Mono', monospace !important; font-size: 0.72rem !important; letter-spacing: 0.08em !important; border-radius: var(--radius) !important; border: 1px solid var(--border) !important; background: white !important; color: var(--ink) !important; transition: all 0.15s ease !important; }
.stButton > button:hover { background: var(--ink) !important; color: var(--paper) !important; border-color: var(--ink) !important; }
.stButton > button[kind="primary"] { background: var(--ink) !important; color: var(--paper) !important; border-color: var(--ink) !important; font-size: 0.8rem !important; }
.stButton > button[kind="primary"]:hover { background: var(--red) !important; border-color: var(--red) !important; }
section[data-testid="stSidebar"] .stButton > button { background: transparent !important; border: 1px solid #2e2a28 !important; color: #e8e0d4 !important; font-size: 0.8rem !important; }
section[data-testid="stSidebar"] .stButton > button:hover { background: #2a2420 !important; }
.stat-strip { display: flex; border: 1px solid var(--border); background: white; border-radius: var(--radius); overflow: hidden; margin: 1.2rem 0; }
.stat-item { flex: 1; padding: 1rem; text-align: center; border-right: 1px solid var(--border); }
.stat-item:last-child { border-right: none; }
.stat-val { font-family: 'Space Mono', monospace; font-size: 1.7rem; font-weight: 700; color: var(--ink); line-height: 1; }
.stat-lbl { font-size: 0.62rem; letter-spacing: 0.1em; text-transform: uppercase; color: var(--ink-muted); margin-top: 3px; }
.furi-panel { background: white; border: 1px solid var(--border); border-radius: var(--radius); padding: 1.8rem 2.2rem; margin: 0.8rem 0; }
.furi-text { font-family: 'Noto Serif JP', serif; font-size: 1.5rem; line-height: 3.4; color: var(--ink); }
ruby { ruby-align: center; }
rt { font-family: 'Noto Sans JP', sans-serif; font-size: 0.72rem; color: var(--red); }
.word-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(175px, 1fr)); gap: 0.75rem; margin: 0.8rem 0; }
.word-tile { background: white; border: 1px solid var(--border); border-radius: var(--radius); padding: 0.9rem 1rem; position: relative; transition: all 0.15s; }
.word-tile:hover { border-color: var(--ink); box-shadow: 0 3px 10px rgba(0,0,0,0.08); transform: translateY(-2px); }
.word-tile.saved { background: var(--paper-alt); border-color: var(--teal); }
.w-kanji { font-family: 'Noto Serif JP', serif; font-size: 1.35rem; color: var(--ink); }
.w-read  { font-size: 0.78rem; color: var(--red); margin: 2px 0 3px; }
.w-romaji { font-family: 'Space Mono', monospace; font-size: 0.65rem; color: var(--ink-muted); margin-bottom: 4px; }
.w-def { font-size: 0.74rem; color: var(--ink-soft); margin: 5px 0 5px; border-top: 1px solid var(--border); padding-top: 5px; line-height: 1.45; }
.w-pos { display: inline-block; font-family: 'Space Mono', monospace; font-size: 0.56rem; letter-spacing: 0.06em; text-transform: uppercase; background: var(--paper-warm); color: var(--ink-muted); padding: 2px 5px; border-radius: 2px; }
.saved-dot { position: absolute; top: 7px; right: 8px; color: var(--teal); font-size: 0.65rem; }
.word-table { width: 100%; border-collapse: collapse; font-size: 0.88rem; }
.word-table th { font-family: 'Space Mono', monospace; font-size: 0.62rem; letter-spacing: 0.15em; text-transform: uppercase; color: var(--ink-muted); border-bottom: 2px solid var(--ink); padding: 0.5rem 0.7rem; text-align: left; }
.word-table td { padding: 0.5rem 0.7rem; border-bottom: 1px solid var(--border); color: var(--ink-soft); }
.word-table tr:hover td { background: var(--paper-alt); }
.td-kanji { font-family: 'Noto Serif JP', serif; font-size: 1.05rem; color: var(--ink); }
.td-read  { color: var(--red); font-size: 0.82rem; }
.td-romaji { font-family: 'Space Mono', monospace; font-size: 0.74rem; color: var(--ink-muted); }
.pos-tile { text-align: center; padding: 0.85rem 0.5rem; background: white; border: 1px solid var(--border); border-radius: var(--radius); }
.pos-pct { font-family: 'Space Mono', monospace; font-size: 1.4rem; font-weight: 700; color: var(--ink); }
.pos-name { font-size: 0.66rem; text-transform: uppercase; letter-spacing: 0.1em; color: var(--ink-muted); margin-top: 2px; }
.pos-count { font-size: 0.66rem; color: var(--border); }
.dict-card { background: white; border: 1px solid var(--border); border-radius: var(--radius); padding: 1.2rem 1.4rem; margin: 0.5rem 0; }
.dict-word { font-family: 'Noto Serif JP', serif; font-size: 1.8rem; color: var(--ink); }
.dict-read { font-size: 1rem; color: var(--red); margin: 4px 0; }
.dict-sense { margin: 6px 0; padding-left: 12px; border-left: 2px solid var(--paper-warm); }
.dict-sense-num { font-family: 'Space Mono', monospace; font-size: 0.65rem; color: var(--ink-muted); }
.dict-def { font-size: 0.92rem; color: var(--ink-soft); }
.dict-pos-tag { display: inline-block; background: var(--paper-warm); color: var(--ink-muted); font-family: 'Space Mono', monospace; font-size: 0.6rem; padding: 2px 6px; border-radius: 2px; margin-right: 4px; text-transform: uppercase; }
.grammar-item { background: white; border: 1px solid var(--border); border-left: 3px solid var(--amber); border-radius: var(--radius); padding: 0.9rem 1rem; margin: 0.5rem 0; }
.grammar-label { font-family: 'Space Mono', monospace; font-size: 0.65rem; color: var(--amber); text-transform: uppercase; letter-spacing: 0.1em; }
.grammar-desc { font-size: 0.84rem; color: var(--ink-muted); margin-top: 5px; line-height: 1.5; }
.flashcard { background: white; border: 1px solid var(--border); border-radius: 8px; padding: 2.5rem 2rem; text-align: center; min-height: 220px; display: flex; flex-direction: column; justify-content: center; align-items: center; box-shadow: 0 4px 20px rgba(0,0,0,0.06); transition: all 0.2s; position: relative; }
.flashcard:hover { box-shadow: 0 8px 28px rgba(0,0,0,0.1); }
.fc-front { font-family: 'Noto Serif JP', serif; font-size: 2.5rem; color: var(--ink); }
.fc-hint  { font-size: 0.75rem; color: var(--ink-muted); font-family: 'Space Mono', monospace; margin-top: 1rem; text-transform: uppercase; letter-spacing: 0.1em; }
.fc-back-read  { font-size: 1.2rem; color: var(--red); margin-bottom: 4px; }
.fc-back-romaji { font-family: 'Space Mono', monospace; font-size: 0.85rem; color: var(--ink-muted); margin-bottom: 8px; }
.fc-back-def  { font-size: 0.95rem; color: var(--ink-soft); max-width: 340px; line-height: 1.5; }
.fc-pos-badge { position: absolute; top: 12px; right: 12px; background: var(--paper-warm); color: var(--ink-muted); font-family: 'Space Mono', monospace; font-size: 0.58rem; padding: 3px 7px; border-radius: 2px; text-transform: uppercase; }
.fc-counter { font-family: 'Space Mono', monospace; font-size: 0.7rem; color: var(--ink-muted); text-align: center; margin-top: 0.5rem; }
.ai-panel { background: white; border: 1px solid var(--border); border-radius: var(--radius); padding: 1.4rem 1.6rem; margin: 0.8rem 0; }
.ai-panel p { font-size: 0.92rem; color: var(--ink-soft); line-height: 1.75; }
.sv-row { display: flex; align-items: center; padding: 0.4rem 0; border-bottom: 1px solid #2a2420; }
.sv-kanji { font-family: 'Noto Serif JP', serif; font-size: 0.95rem; flex: 1; color: #e8e0d4; }
.sv-read  { font-family: 'Space Mono', monospace; font-size: 0.7rem; color: #6a5e58; flex: 1; }
.hist-row { display: flex; justify-content: space-between; padding: 0.35rem 0; border-bottom: 1px solid #2a2420; }
.hist-text { font-family: 'Noto Serif JP', serif; font-size: 0.82rem; color: #c8c0b8; }
.hist-time { font-family: 'Space Mono', monospace; font-size: 0.68rem; color: #5a4e48; }
.sb-label { font-family: 'Space Mono', monospace; font-size: 0.58rem; letter-spacing: 0.2em; text-transform: uppercase; color: #5a4e48 !important; margin: 1.2rem 0 0.5rem; }
.stTabs [data-baseweb="tab-list"] { gap: 0; border-bottom: 2px solid var(--border); }
.stTabs [data-baseweb="tab"] { font-family: 'Space Mono', monospace !important; font-size: 0.67rem !important; letter-spacing: 0.1em !important; text-transform: uppercase !important; color: var(--ink-muted) !important; padding: 0.55rem 1.1rem !important; background: transparent !important; border-radius: 0 !important; border-bottom: 2px solid transparent !important; margin-bottom: -2px; }
.stTabs [aria-selected="true"] { color: var(--ink) !important; border-bottom: 2px solid var(--ink) !important; }
.stToggle span { font-size: 0.8rem !important; }
.stSelectbox > div > div { background: white !important; border: 1px solid var(--border) !important; }
</style>
"""
try:
    st.html(_CSS)
except AttributeError:
    st.markdown(_CSS, unsafe_allow_html=True)

DEFAULTS = {
    'saved_vocab':    {},
    'history':        [],
    'segments':       [],
    'analysis_count': 0,
    'current_text':   '',
    'fc_index':       0,
    'fc_flipped':     False,
    'fc_mastered':    set(),
    'dict_query':     '',
    'dict_results':   [],
    'ai_result':      '',
    'ai_text_used':   '',
    'translation':    '',
    'translation_src':'',
    'card_defs':      {},
}
for k, v in DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ============================================================================
# POS & punctuation
# ============================================================================
POS_MAP = {
    '名詞': 'Noun', '動詞': 'Verb', '形容詞': 'Adj', '形容動詞': 'Adj',
    '副詞': 'Adv', '助詞': 'Particle', '助動詞': 'Aux Verb',
    '感動詞': 'Interj', '接続詞': 'Conj', '記号': 'Symbol',
    '接頭辞': 'Prefix', '接尾辞': 'Suffix', '代名詞': 'Pronoun',
    '数詞': 'Numeral',
}
PUNCT = set('、。！？.,!?()「」『』:;・…—～〜　\n\r\t ')

# ============================================================================
# Grammar patterns
# ============================================================================
GRAMMAR_PATTERNS = [
    {"pattern": r"ている|でいる",                   "label": "て-form + いる",         "desc": "Ongoing action or resultant state. e.g. 食べている = is eating"},
    {"pattern": r"てください",                       "label": "て-form + ください",      "desc": "Polite request. e.g. 来てください = Please come"},
    {"pattern": r"てもいい",                         "label": "〜てもいい",              "desc": "Asking/giving permission. e.g. 食べてもいい = Is it okay to eat?"},
    {"pattern": r"なければならない|なければいけない", "label": "〜なければならない",     "desc": "Must / have to. e.g. 行かなければならない = must go"},
    {"pattern": r"ことができる",                     "label": "〜ことができる",          "desc": "Can / is able to. e.g. 泳ぐことができる = can swim"},
    {"pattern": r"と思う|と思います",                "label": "〜と思う",                "desc": "I think that ~. Expressing personal opinion"},
    {"pattern": r"たことがある",                     "label": "〜たことがある",          "desc": "Have experienced ~ before. e.g. 行ったことがある = have been there"},
    {"pattern": r"てから",                           "label": "〜てから",                "desc": "After doing ~. e.g. 食べてから = after eating"},
    {"pattern": r"ために",                           "label": "〜ために",                "desc": "In order to. e.g. 勉強するために = in order to study"},
    {"pattern": r"ながら",                           "label": "〜ながら",                "desc": "While doing ~ simultaneously. e.g. 歩きながら = while walking"},
    {"pattern": r"てしまう|でしまう",                "label": "〜てしまう",              "desc": "Completion with regret or finality. e.g. 食べてしまった = ended up eating it all"},
    {"pattern": r"かもしれない",                     "label": "〜かもしれない",          "desc": "Might / maybe. Expressing uncertainty"},
    {"pattern": r"はずだ|はずです",                  "label": "〜はずだ",                "desc": "Should be / expected to be. Based on reasoning"},
    {"pattern": r"そうだ|そうです",                  "label": "〜そうだ",                "desc": "Looks like / I heard that ~. Hearsay or appearance"},
    {"pattern": r"ように",                           "label": "〜ように",                "desc": "So that / in order to. e.g. 分かるように = so that you understand"},
    {"pattern": r"によって",                         "label": "〜によって",              "desc": "By means of / depending on / due to"},
    {"pattern": r"に対して",                         "label": "〜に対して",              "desc": "Towards / against / in contrast to"},
    {"pattern": r"だけでなく",                       "label": "〜だけでなく",            "desc": "Not only ~ but also."},
    {"pattern": r"ば.*のに|たら.*のに",              "label": "〜のに",                  "desc": "Even though / despite. Expresses unexpectedness or regret"},
]

# ============================================================================
# Japanese Analyzer
# ============================================================================
class JapaneseAnalyzer:
    def __init__(self):
        self.kks = pykakasi.kakasi()
        try:
            self.tagger = fugashi.Tagger()
        except RuntimeError:
            import subprocess
            subprocess.check_call(["pip", "install", "unidic-lite", "-q"])
            self.tagger = fugashi.Tagger()

    def _pos(self, token):
        try:
            return token.feature.pos1
        except AttributeError:
            try:
                return token.feature.split(',')[0]
            except:
                return 'Unknown'

    def _reading(self, token, word):
        """
        Get contextual reading from MeCab features (fixes にっぽん→にほん, のち→あと etc.)
        MeCab knows the correct reading in context; pykakasi only knows dictionary defaults.
        """
        # Primary: structured feature .kana (unidic)
        try:
            kana = token.feature.kana
            if kana and kana != '*':
                hira = ''.join(
                    chr(ord(c) - 0x60) if '\u30A1' <= c <= '\u30F6' else c
                    for c in kana
                )
                parts  = self.kks.convert(hira)
                romaji = ' '.join(p['hepburn'] for p in parts)
                return hira, romaji
        except AttributeError:
            pass

        # Secondary: string feature index 7 (ipadic reading field)
        try:
            feats = token.feature.split(',')
            if len(feats) > 7 and feats[7] != '*':
                kana = feats[7]
                hira = ''.join(
                    chr(ord(c) - 0x60) if '\u30A1' <= c <= '\u30F6' else c
                    for c in kana
                )
                parts  = self.kks.convert(hira)
                romaji = ' '.join(p['hepburn'] for p in parts)
                return hira, romaji
        except Exception:
            pass

        # Fallback: pykakasi on surface form
        try:
            parts = self.kks.convert(word)
            return ''.join(p['hira'] for p in parts), ' '.join(p['hepburn'] for p in parts)
        except:
            return word, word

    def analyze(self, text):
        if not text or not text.strip():
            return []
        results = []
        for token in self.tagger(text):
            w = token.surface
            if not w:
                continue
            if w in PUNCT or w.isspace():
                results.append({'word': w, 'is_punct': True})
                continue
            raw_pos = self._pos(token)
            pos     = POS_MAP.get(raw_pos, raw_pos)
            hira, romaji = self._reading(token, w)
            results.append({
                'word':      w,
                'hiragana':  hira,
                'romaji':    romaji,
                'pos':       pos,
                'has_kanji': any('\u4e00' <= c <= '\u9fff' for c in w),
                'is_punct':  False,
            })
        return results

    def furigana_html(self, segments):
        parts = []
        for s in segments:
            w, h = s['word'], s.get('hiragana', s['word'])
            if s['is_punct']:
                parts.append(w)
            elif s.get('has_kanji') and w != h:
                parts.append(f'<ruby>{w}<rt>{h}</rt></ruby>')
            else:
                parts.append(w)
        return ''.join(parts)

    def stats(self, segments):
        words = [s for s in segments if not s['is_punct']]
        if not words:
            return {}
        kanji = [s for s in words if s['has_kanji']]
        seen  = {}
        for s in words:
            if len(s['word']) > 1 and s['word'] not in seen:
                seen[s['word']] = s
        return {
            'total':        len(words),
            'kanji_count':  len(kanji),
            'kanji_pct':    round(len(kanji) / len(words) * 100, 1),
            'unique_count': len(seen),
            'pos_counts':   dict(Counter(s['pos'] for s in words)),
            'unique_vocab': seen,
        }

    def detect_grammar(self, text):
        import re
        return [p for p in GRAMMAR_PATTERNS if re.search(p["pattern"], text)]


@st.cache_resource(show_spinner=False)
def load_analyzer():
    return JapaneseAnalyzer()

@st.cache_resource(show_spinner=False)
def _load_translator():
    """Helsinki-NLP Japanese→English translation pipeline (cached, ~300MB download once)."""
    from transformers import pipeline as hf_pipeline
    return hf_pipeline(
        "translation",
        model="Helsinki-NLP/opus-mt-ja-en",
        tokenizer="Helsinki-NLP/opus-mt-ja-en",
    )


# ============================================================================
# Jisho API
# ============================================================================
def jisho_lookup(word):
    try:
        r = requests.get(
            "https://jisho.org/api/v1/search/words",
            params={"keyword": word},
            timeout=6
        )
        if r.status_code == 200:
            return r.json().get("data", [])[:3]
    except Exception:
        pass
    return []

def jisho_short_def(word):
    """Return a short 1-line English definition for embedding in word cards."""
    results = jisho_lookup(word)
    if not results:
        return ""
    senses = results[0].get("senses", [])
    if not senses:
        return ""
    defs = senses[0].get("english_definitions", [])
    return "; ".join(defs[:2])

def render_jisho_card(entry):
    japanese = entry.get("japanese", [{}])[0]
    word     = japanese.get("word", "")
    read     = japanese.get("reading", "")
    senses   = entry.get("senses", [])
    s_html   = ""
    for i, sense in enumerate(senses[:4]):
        defs  = "; ".join(sense.get("english_definitions", []))
        parts = ", ".join(sense.get("parts_of_speech", []))
        s_html += (
            f'<div class="dict-sense">'
            f'<div class="dict-sense-num">{i+1}. <span class="dict-pos-tag">{parts}</span></div>'
            f'<div class="dict-def">{defs}</div></div>'
        )
    return (
        f'<div class="dict-card">'
        f'<div class="dict-word">{word or read}</div>'
        f'<div class="dict-read">{read if word else ""}</div>'
        f'{s_html}</div>'
    )


# ============================================================================
# SIDEBAR
# ============================================================================
with st.sidebar:
    st.markdown(
        '<div style="font-family:\'Noto Serif JP\',serif;font-size:1.5rem;font-weight:300;'
        'padding-bottom:0.6rem;border-bottom:1px solid #2a2420;color:#e8e0d4;">'
        '夏 <em style="color:#c0392b;font-style:normal;">Natsu</em></div>',
        unsafe_allow_html=True
    )

    st.markdown('<div class="sb-label">Display</div>', unsafe_allow_html=True)
    show_romaji = st.toggle("Romaji", value=True)
    show_pos    = st.toggle("Part of speech", value=True)

    st.markdown('<div class="sb-label">Session</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    c1.metric("Analyses", st.session_state.analysis_count)
    c2.metric("Vocab", len(st.session_state.saved_vocab))

    st.markdown('<div class="sb-label">Quick texts</div>', unsafe_allow_html=True)
    examples = [
        ("日常会話", "今日は天気がいいので、公園で散歩しました。"),
        ("古文",     "そして、畳の表は、すでに幾年前に換えられたのか分らなかった。"),
        ("ニュース", "日本の経済は緩やかな回復傾向にあるが、依然として課題が多い。"),
        ("文学",     "吾輩は猫である。名前はまだない。どこで生れたかとんと見当がつかぬ。"),
        ("会話",     "すみません、この近くにコンビニはありますか？どこで買えますか？"),
        ("N4文法",   "毎日運動しなければならないと思っていますが、忙しくてできないことがあります。"),
    ]
    for label, txt in examples:
        if st.button(label, key=f"ex_{label}", use_container_width=True):
            st.session_state.current_text = txt
            st.rerun()

    st.markdown('<div class="sb-label">My Vocabulary</div>', unsafe_allow_html=True)
    if st.session_state.saved_vocab:
        filt = st.text_input("filter", placeholder="search…", label_visibility="collapsed", key="vocab_filter")
        items = list(st.session_state.saved_vocab.items())
        if filt:
            items = [(w, d) for w, d in items if filt in w or filt in d.get('hiragana', '')]
        for w, d in items[:12]:
            st.markdown(
                f'<div class="sv-row"><span class="sv-kanji">{w}</span>'
                f'<span class="sv-read">{d.get("hiragana","")}</span></div>',
                unsafe_allow_html=True
            )
        if st.button("Clear all vocab", use_container_width=True, key="clear_vocab"):
            st.session_state.saved_vocab = {}
            st.session_state.fc_index    = 0
            st.session_state.fc_mastered = set()
            st.rerun()
    else:
        st.caption("Save words during analysis.")

    if st.session_state.history:
        st.markdown('<div class="sb-label">History</div>', unsafe_allow_html=True)
        for e in reversed(st.session_state.history[-5:]):
            st.markdown(
                f'<div class="hist-row"><span class="hist-text">{e["preview"]}</span>'
                f'<span class="hist-time">{e["time"]}</span></div>',
                unsafe_allow_html=True
            )


# ============================================================================
# MAIN
# ============================================================================
st.markdown("""
<div class="natsu-header">
  <div class="natsu-logo">夏<em>·</em>Natsu</div>
  <div>
    <div class="natsu-sub">Japanese Learning Assistant</div>
    <div style="font-size:0.82rem;color:#7a6e68;margin-top:3px;">
      Paste any text · furigana · grammar · dictionary · AI explanations · flashcards
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

with st.spinner("Loading Japanese language models…"):
    try:
        analyzer = load_analyzer()
    except Exception as e:
        st.error(f"Model load failed: {e}")
        st.info("Run: `pip install fugashi unidic-lite pykakasi requests`")
        st.stop()

# ── Input ──
st.markdown('<div class="sec-label">Input Text</div>', unsafe_allow_html=True)
text = st.text_area(
    "input",
    value=st.session_state.current_text,
    height=120,
    placeholder="日本語のテキストをここに貼り付けてください…",
    label_visibility="collapsed",
    key="main_input"
)

bc1, bc2, _ = st.columns([2, 2, 4])
with bc1:
    run = st.button("Analyze →", type="primary", use_container_width=True)
with bc2:
    if text.strip():
        st.caption(f"{len(text.replace(' ',''))} characters")

# ── Analyze on button click only ──
if run and text.strip():
    st.session_state.analysis_count += 1
    st.session_state.current_text    = text
    st.session_state.history.append({
        'preview': text[:26] + ('…' if len(text) > 26 else ''),
        'time':    datetime.now().strftime("%H:%M"),
    })
    st.session_state.fc_index      = 0
    st.session_state.fc_flipped    = False
    st.session_state.dict_results  = []
    st.session_state.dict_query    = ''
    st.session_state.ai_result     = ''
    st.session_state.ai_text_used  = ''
    st.session_state.card_defs     = {}
    st.session_state.segments      = analyzer.analyze(text)

elif run:
    st.warning("Please enter some Japanese text above.")

# ── Render if we have segments (persists across reruns / tab switches) ──
if st.session_state.segments:
    segments      = st.session_state.segments
    analyzed_text = st.session_state.current_text
    stats         = analyzer.stats(segments)
    grammar       = analyzer.detect_grammar(analyzed_text)

    if not stats:
        st.error("No Japanese text detected.")
        st.stop()

    # Stats strip
    st.markdown(f"""
    <div class="stat-strip">
      <div class="stat-item"><div class="stat-val">{stats['total']}</div><div class="stat-lbl">Words</div></div>
      <div class="stat-item"><div class="stat-val">{stats['kanji_count']}</div><div class="stat-lbl">Kanji words</div></div>
      <div class="stat-item"><div class="stat-val">{stats['kanji_pct']}%</div><div class="stat-lbl">Kanji density</div></div>
      <div class="stat-item"><div class="stat-val">{stats['unique_count']}</div><div class="stat-lbl">Unique vocab</div></div>
      <div class="stat-item"><div class="stat-val">{len(grammar)}</div><div class="stat-lbl">Grammar pts</div></div>
      <div class="stat-item"><div class="stat-val">{len(st.session_state.saved_vocab)}</div><div class="stat-lbl">Saved total</div></div>
    </div>
    """, unsafe_allow_html=True)

    # POS breakdown
    st.markdown('<div class="sec-label">Part of Speech</div>', unsafe_allow_html=True)
    pos_items = sorted(stats['pos_counts'].items(), key=lambda x: -x[1])
    ncols     = min(len(pos_items), 6)
    pos_cols  = st.columns(ncols)
    for i, (pos, cnt) in enumerate(pos_items[:ncols]):
        pct = round(cnt / stats['total'] * 100)
        pos_cols[i].markdown(
            f'<div class="pos-tile"><div class="pos-pct">{pct}%</div>'
            f'<div class="pos-name">{pos}</div><div class="pos-count">{cnt}w</div></div>',
            unsafe_allow_html=True
        )

    # Furigana
    st.markdown('<div class="sec-label">Furigana Reading</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="furi-panel"><div class="furi-text">{analyzer.furigana_html(segments)}</div></div>',
        unsafe_allow_html=True
    )

    # Tabs
    tab_words, tab_grammar, tab_dict, tab_ai, tab_flash, tab_export = st.tabs([
        "Word Cards", "Grammar", "Dictionary", "AI Explainer", "Flashcards", "Export"
    ])

    # ── TAB 1: WORD CARDS ──────────────────────────────────────────────────
    with tab_words:
        # Deduplicate — first occurrence wins
        seen_words     = set()
        unique_content = []
        for s in segments:
            if not s['is_punct'] and s['word'].strip() and s['word'] not in seen_words:
                seen_words.add(s['word'])
                unique_content.append(s)

        # Batch-fetch Jisho definitions for kanji words (cached per session)
        to_fetch = [
            s['word'] for s in unique_content
            if s['has_kanji'] and len(s['word']) > 1
            and s['word'] not in st.session_state.card_defs
        ]
        if to_fetch:
            with st.spinner(f"Fetching definitions for {len(to_fetch)} words…"):
                for w in to_fetch:
                    st.session_state.card_defs[w] = jisho_short_def(w)

        # Render grid as one HTML block
        grid_html = '<div class="word-grid">'
        for s in unique_content:
            saved    = s['word'] in st.session_state.saved_vocab
            sc       = ' saved' if saved else ''
            dot      = '<span class="saved-dot">✓</span>' if saved else ''
            rom      = f'<div class="w-romaji">{s["romaji"]}</div>' if show_romaji else ''
            pos_tag  = f'<span class="w-pos">{s["pos"]}</span>' if show_pos else ''
            defn     = st.session_state.card_defs.get(s['word'], '')
            def_html = f'<div class="w-def">{defn}</div>' if defn else ''
            grid_html += (
                f'<div class="word-tile{sc}">{dot}'
                f'<div class="w-kanji">{s["word"]}</div>'
                f'<div class="w-read">{s["hiragana"]}</div>'
                f'{rom}{def_html}{pos_tag}</div>'
            )
        grid_html += '</div>'
        st.markdown(grid_html, unsafe_allow_html=True)

        st.markdown('<div class="sec-label">Save to Vocabulary</div>', unsafe_allow_html=True)
        unsaved = [s for s in unique_content if s['word'] not in st.session_state.saved_vocab and len(s['word']) > 1]
        if unsaved:
            btn_cols = st.columns(min(len(unsaved), 7))
            for i, s in enumerate(unsaved[:14]):
                if btn_cols[i % 7].button(s['word'], key=f"sv_{s['word']}_{i}"):
                    st.session_state.saved_vocab[s['word']] = {
                        'hiragana':   s['hiragana'],
                        'romaji':     s['romaji'],
                        'pos':        s['pos'],
                        'definition': st.session_state.card_defs.get(s['word'], ''),
                        'added':      datetime.now().strftime("%Y-%m-%d"),
                        'streak':     0,
                    }
                    st.rerun()
        else:
            st.caption("All content words already saved. ✓")

        with st.expander("Full word table"):
            rows_html = ""
            for s in [x for x in segments if not x['is_punct']]:
                rom_td = f'<td class="td-romaji">{s["romaji"]}</td>' if show_romaji else ''
                pos_td = f'<td>{s["pos"]}</td>'                       if show_pos    else ''
                rows_html += (
                    f'<tr><td class="td-kanji">{s["word"]}</td>'
                    f'<td class="td-read">{s["hiragana"]}</td>'
                    f'{rom_td}{pos_td}</tr>'
                )
            rom_th = '<th>Romaji</th>' if show_romaji else ''
            pos_th = '<th>POS</th>'    if show_pos    else ''
            st.markdown(
                f'<table class="word-table"><thead><tr><th>Word</th><th>Reading</th>'
                f'{rom_th}{pos_th}</tr></thead><tbody>{rows_html}</tbody></table>',
                unsafe_allow_html=True
            )

    # ── TAB 2: GRAMMAR ─────────────────────────────────────────────────────
    with tab_grammar:
        if grammar:
            st.markdown(
                f'<div class="sec-label">{len(grammar)} pattern{"s" if len(grammar)!=1 else ""} detected</div>',
                unsafe_allow_html=True
            )
            for g in grammar:
                st.markdown(
                    f'<div class="grammar-item">'
                    f'<div class="grammar-label">{g["label"]}</div>'
                    f'<div class="grammar-desc">{g["desc"]}</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )
        else:
            st.info("No common grammar patterns detected. Try the N4文法 example from the sidebar.")

    # ── TAB 3: DICTIONARY ──────────────────────────────────────────────────
    # Results stored in session_state — no rerun/scroll on lookup
    with tab_dict:
        st.markdown('<div class="sec-label">Jisho Dictionary Lookup</div>', unsafe_allow_html=True)

        kanji_words = list(dict.fromkeys(
            s['word'] for s in segments
            if not s['is_punct'] and s['has_kanji'] and len(s['word']) > 1
        ))[:16]

        if kanji_words:
            st.caption("Click a word to look it up instantly:")
            q_cols = st.columns(min(len(kanji_words), 8))
            for i, w in enumerate(kanji_words):
                if q_cols[i % 8].button(w, key=f"ql_{w}_{i}"):
                    with st.spinner(f"Looking up {w}…"):
                        st.session_state.dict_query   = w
                        st.session_state.dict_results = jisho_lookup(w)

        manual = st.text_input(
            "Search",
            value=st.session_state.dict_query,
            placeholder="Type a word or English meaning…",
            key="dict_manual"
        )
        if st.button("Search →", key="dict_search_btn"):
            if manual.strip():
                with st.spinner(f"Looking up {manual.strip()}…"):
                    st.session_state.dict_query   = manual.strip()
                    st.session_state.dict_results = jisho_lookup(manual.strip())

        if st.session_state.dict_results:
            st.markdown(
                f'<div class="sec-label">Results for: {st.session_state.dict_query}</div>',
                unsafe_allow_html=True
            )
            for entry in st.session_state.dict_results:
                st.markdown(render_jisho_card(entry), unsafe_allow_html=True)
            st.caption(f"[Open on jisho.org ↗](https://jisho.org/search/{st.session_state.dict_query})")
        elif st.session_state.dict_query:
            st.warning("No results. Check internet connection or try another word.")

    # ── TAB 4: AI EXPLAINER ────────────────────────────────────────────────
    # Translation: Helsinki-NLP (local, no key needed)
    # Explanation: Groq API (free tier, llama-3.3-70b)
    with tab_ai:
        st.markdown('<div class="sec-label">AI Sentence Explainer</div>', unsafe_allow_html=True)

        groq_key = st.text_input(
            "Groq API key",
            value=st.session_state.get('groq_key', os.environ.get('GROQ_API_KEY', '')),
            type="password",
            placeholder="gsk_…  get a free key at console.groq.com",
            key="groq_key_input"
        )
        if groq_key:
            st.session_state['groq_key'] = groq_key

        st.caption(
            "**Translate** uses Helsinki-NLP locally (no key needed). "
            "**Explain** uses Groq (free API key from [console.groq.com](https://console.groq.com))."
        )

        col_tr, col_ex = st.columns(2)

        with col_tr:
            if st.button("Translate (local) →", key="btn_translate", use_container_width=True):
                with st.spinner("Loading Helsinki-NLP model (first run downloads ~300MB)…"):
                    try:
                        from transformers import pipeline as hf_pipeline
                        translator = _load_translator()
                        result = translator(analyzed_text, max_length=512)
                        st.session_state['translation']     = result[0]['translation_text']
                        st.session_state['translation_src'] = analyzed_text
                    except Exception as e:
                        st.session_state['translation']     = f"Error: {e}"
                        st.session_state['translation_src'] = analyzed_text

        with col_ex:
            if st.button("Explain with Groq →", key="ai_explain_btn", type="primary", use_container_width=True):
                if not st.session_state.get('groq_key'):
                    st.error("Enter your Groq API key above first.")
                else:
                    prompt = (
                        "You are Natsu, a warm and expert Japanese language tutor.\n\n"
                        "Analyze this Japanese text for a learner:\n"
                        + analyzed_text + "\n\n"
                        "Provide a structured explanation:\n"
                        "1. **Translation** - natural English meaning\n"
                        "2. **Sentence structure** - break down the grammatical pieces simply\n"
                        "3. **Key vocabulary** - 3-5 important words with readings and meanings\n"
                        "4. **Grammar points** - explain notable patterns (particles, verb forms, etc.)\n"
                        "5. **Nuance and context** - formality level, cultural notes, anything interesting\n\n"
                        "Be warm, educational, and conversational."
                    )
                    with st.spinner("Groq is thinking…"):
                        try:
                            resp = requests.post(
                                "https://api.groq.com/openai/v1/chat/completions",
                                headers={
                                    "Authorization": f"Bearer {st.session_state['groq_key']}",
                                    "Content-Type": "application/json",
                                },
                                json={
                                    "model": "llama-3.3-70b-versatile",
                                    "messages": [{"role": "user", "content": prompt}],
                                    "max_tokens": 1024,
                                    "temperature": 0.4,
                                },
                                timeout=30
                            )
                            if resp.status_code == 200:
                                st.session_state.ai_result    = resp.json()["choices"][0]["message"]["content"]
                                st.session_state.ai_text_used = analyzed_text
                            elif resp.status_code == 401:
                                st.error("Invalid Groq API key — check it at console.groq.com.")
                            else:
                                st.error(f"Groq error {resp.status_code}: {resp.text[:200]}")
                        except Exception as e:
                            st.error(f"Request failed: {e}")

        if st.session_state.get('translation'):
            stale = st.session_state.get('translation_src') != analyzed_text
            if stale:
                st.info("Translation is from a previous text.")
            st.markdown(
                '<div class="ai-panel">' +
                '<div class="sec-label" style="margin-top:0">Translation</div>' +
                '<p style="font-size:1.05rem;color:var(--ink);line-height:1.8;">' +
                st.session_state['translation'] + '</p></div>',
                unsafe_allow_html=True
            )

        if st.session_state.ai_result:
            if st.session_state.ai_text_used != analyzed_text:
                st.info("Showing explanation for a previous text. Re-click to update.")
            st.markdown('<div class="ai-panel">', unsafe_allow_html=True)
            st.markdown(st.session_state.ai_result)
            st.markdown('</div>', unsafe_allow_html=True)
    # ── TAB 5: FLASHCARDS ──────────────────────────────────────────────────
    with tab_flash:
        st.markdown('<div class="sec-label">Flashcard Drill</div>', unsafe_allow_html=True)

        vocab_list = [
            (w, d) for w, d in st.session_state.saved_vocab.items()
            if w not in st.session_state.fc_mastered
        ]

        if not vocab_list:
            if st.session_state.saved_vocab:
                st.success("🎉 You've mastered all saved words!")
                if st.button("Reset mastered", key="reset_mastered"):
                    st.session_state.fc_mastered = set()
                    st.session_state.fc_index    = 0
                    st.session_state.fc_flipped  = False
                    st.rerun()
            else:
                st.info("Save words from Word Cards to start drilling.")
        else:
            idx        = st.session_state.fc_index % len(vocab_list)
            word, data = vocab_list[idx]

            st.markdown(
                f'<div class="fc-counter">{idx+1} / {len(vocab_list)} remaining · '
                f'{len(st.session_state.fc_mastered)} mastered</div>',
                unsafe_allow_html=True
            )

            flipped = st.session_state.fc_flipped

            if not flipped:
                st.markdown(f"""
                <div class="flashcard">
                    <span class="fc-pos-badge">{data.get('pos','')}</span>
                    <div class="fc-front">{word}</div>
                    <div class="fc-hint">click Reveal to see reading &amp; meaning</div>
                </div>""", unsafe_allow_html=True)
            else:
                if not data.get('definition'):
                    with st.spinner("Fetching definition…"):
                        defn = jisho_short_def(word)
                        data['definition'] = defn
                        st.session_state.saved_vocab[word]['definition'] = defn
                st.markdown(f"""
                <div class="flashcard" style="border-color:var(--teal);">
                    <span class="fc-pos-badge">{data.get('pos','')}</span>
                    <div class="fc-front">{word}</div>
                    <div class="fc-back-read">{data.get('hiragana','')}</div>
                    <div class="fc-back-romaji">{data.get('romaji','')}</div>
                    <div class="fc-back-def">{data.get('definition','—')}</div>
                </div>""", unsafe_allow_html=True)

            fc1, fc2, fc3, fc4 = st.columns(4)
            with fc1:
                if st.button("Reveal" if not flipped else "Hide", key="fc_flip", use_container_width=True):
                    st.session_state.fc_flipped = not flipped
                    st.rerun()
            with fc2:
                if st.button("← Prev", key="fc_prev", use_container_width=True):
                    st.session_state.fc_index   = max(0, idx - 1)
                    st.session_state.fc_flipped = False
                    st.rerun()
            with fc3:
                if st.button("Next →", key="fc_next", use_container_width=True):
                    st.session_state.fc_index   = idx + 1
                    st.session_state.fc_flipped = False
                    st.rerun()
            with fc4:
                if st.button("✓ Mastered", key="fc_master", use_container_width=True):
                    st.session_state.fc_mastered.add(word)
                    st.session_state.saved_vocab[word]['streak'] = data.get('streak', 0) + 1
                    st.session_state.fc_index   = idx
                    st.session_state.fc_flipped = False
                    st.rerun()

    # ── TAB 6: EXPORT ──────────────────────────────────────────────────────
    with tab_export:
        st.markdown('<div class="sec-label">Export</div>', unsafe_allow_html=True)
        ecol1, ecol2 = st.columns(2)

        with ecol1:
            st.markdown("**Vocabulary CSV**")
            st.caption("All saved words with readings, romaji, definitions, POS, and streak.")
            if st.session_state.saved_vocab:
                csv_rows = "word,reading,romaji,pos,definition,streak,added\n"
                for w, d in st.session_state.saved_vocab.items():
                    csv_rows += (
                        f'"{w}","{d.get("hiragana","")}","{d.get("romaji","")}","'
                        f'{d.get("pos","")}","{d.get("definition","")}",{d.get("streak",0)},'
                        f'"{d.get("added","")}"\n'
                    )
                st.download_button("Download CSV", csv_rows, "natsu_vocab.csv", "text/csv", use_container_width=True)
            else:
                st.caption("No saved vocabulary yet.")

        with ecol2:
            st.markdown("**Anki-format TSV**")
            st.caption("Import into Anki as a Basic deck (Front: kanji · Back: reading + definition).")
            if st.session_state.saved_vocab:
                tsv_rows = ""
                for w, d in st.session_state.saved_vocab.items():
                    back = f'{d.get("hiragana","")} ({d.get("romaji","")}) — {d.get("definition","")}'
                    tsv_rows += f"{w}\t{back}\n"
                st.download_button("Download Anki TSV", tsv_rows, "natsu_anki.tsv", "text/plain", use_container_width=True)
            else:
                st.caption("No saved vocabulary yet.")

        st.markdown("**Current Analysis Text**")
        if analyzed_text:
            st.download_button("Download text", analyzed_text, "natsu_text.txt", "text/plain", use_container_width=True)
