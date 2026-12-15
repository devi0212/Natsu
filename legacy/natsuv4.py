import streamlit as st
import pykakasi
import fugashi
import requests
import os
import base64
import io
import re
from collections import Counter
from datetime import datetime

# ============================================================================
# Page Config
# ============================================================================
st.set_page_config(
    page_title="Natsu · 夏",
    page_icon="🌸",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# CSS (unchanged)
# ============================================================================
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
    --blue:       #1a4a8a;
    --border:     #d4cdc4;
    --radius:     4px;
    --sidebar-bg: #171210;
}
.stApp { 
    background: linear-gradient(145deg, var(--paper) 0%, #faf7f2 100%);
    font-family: 'Noto Sans JP', sans-serif; 
    color: var(--ink); 
}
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
.stButton > button { font-family: 'Space Mono', monospace !important; font-size: 0.72rem !important; letter-spacing: 0.08em !important; border-radius: var(--radius) !important; border: 1px solid var(--border) !important; background: white !important; color: var(--ink) !important; transition: all 0.2s ease !important; }
.stButton > button:hover { background: var(--ink) !important; color: var(--paper) !important; border-color: var(--ink) !important; transform: translateY(-1px); box-shadow: 0 2px 5px rgba(0,0,0,0.05); }
.stButton > button[kind="primary"] { background: var(--ink) !important; color: var(--paper) !important; border-color: var(--ink) !important; font-size: 0.8rem !important; }
.stButton > button[kind="primary"]:hover { background: var(--red) !important; border-color: var(--red) !important; }
section[data-testid="stSidebar"] .stButton > button { background: transparent !important; border: 1px solid #2e2a28 !important; color: #e8e0d4 !important; font-size: 0.8rem !important; }
section[data-testid="stSidebar"] .stButton > button:hover { background: #2a2420 !important; }
.stat-strip { display: flex; border: 1px solid var(--border); background: white; border-radius: var(--radius); overflow: hidden; margin: 1.2rem 0; box-shadow: 0 1px 3px rgba(0,0,0,0.02); }
.stat-item { flex: 1; padding: 1rem; text-align: center; border-right: 1px solid var(--border); }
.stat-item:last-child { border-right: none; }
.stat-val { font-family: 'Space Mono', monospace; font-size: 1.7rem; font-weight: 700; color: var(--ink); line-height: 1; }
.stat-lbl { font-size: 0.62rem; letter-spacing: 0.1em; text-transform: uppercase; color: var(--ink-muted); margin-top: 3px; }
.furi-panel { background: white; border: 1px solid var(--border); border-radius: var(--radius); padding: 1.8rem 2.2rem; margin: 0.8rem 0; box-shadow: 0 2px 6px rgba(0,0,0,0.02); }
.furi-text { font-family: 'Noto Serif JP', serif; font-size: 1.5rem; line-height: 3.4; color: var(--ink); }
ruby { ruby-align: center; }
rt { font-family: 'Noto Sans JP', sans-serif; font-size: 0.72rem; color: var(--red); }
.word-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(175px, 1fr)); gap: 0.75rem; margin: 0.8rem 0; }
.word-tile { background: white; border: 1px solid var(--border); border-radius: var(--radius); padding: 0.9rem 1rem; position: relative; transition: all 0.2s ease; }
.word-tile:hover { border-color: var(--ink); box-shadow: 0 4px 12px rgba(0,0,0,0.08); transform: translateY(-2px); }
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
.pos-tile { text-align: center; padding: 0.85rem 0.5rem; background: white; border: 1px solid var(--border); border-radius: var(--radius); transition: all 0.1s; }
.pos-tile:hover { background: var(--paper-alt); transform: translateY(-1px); }
.pos-pct { font-family: 'Space Mono', monospace; font-size: 1.4rem; font-weight: 700; color: var(--ink); }
.pos-name { font-size: 0.66rem; text-transform: uppercase; letter-spacing: 0.1em; color: var(--ink-muted); margin-top: 2px; }
.pos-count { font-size: 0.66rem; color: var(--border); }
.dict-card { background: white; border: 1px solid var(--border); border-radius: var(--radius); padding: 1.2rem 1.4rem; margin: 0.5rem 0; transition: 0.1s; }
.dict-card:hover { box-shadow: 0 2px 8px rgba(0,0,0,0.04); }
.dict-word { font-family: 'Noto Serif JP', serif; font-size: 1.8rem; color: var(--ink); }
.dict-read { font-size: 1rem; color: var(--red); margin: 4px 0; }
.dict-sense { margin: 6px 0; padding-left: 12px; border-left: 2px solid var(--paper-warm); }
.dict-sense-num { font-family: 'Space Mono', monospace; font-size: 0.65rem; color: var(--ink-muted); }
.dict-def { font-size: 0.92rem; color: var(--ink-soft); }
.dict-pos-tag { display: inline-block; background: var(--paper-warm); color: var(--ink-muted); font-family: 'Space Mono', monospace; font-size: 0.6rem; padding: 2px 6px; border-radius: 2px; margin-right: 4px; text-transform: uppercase; }
.grammar-item { background: white; border: 1px solid var(--border); border-left: 3px solid var(--amber); border-radius: var(--radius); padding: 0.9rem 1rem; margin: 0.5rem 0; }
.grammar-label { font-family: 'Space Mono', monospace; font-size: 0.65rem; color: var(--amber); text-transform: uppercase; letter-spacing: 0.1em; }
.grammar-desc { font-size: 0.84rem; color: var(--ink-muted); margin-top: 5px; line-height: 1.5; }
.flashcard { background: white; border: 1px solid var(--border); border-radius: 12px; padding: 2.5rem 2rem; text-align: center; min-height: 220px; display: flex; flex-direction: column; justify-content: center; align-items: center; box-shadow: 0 6px 20px rgba(0,0,0,0.04); transition: all 0.2s; position: relative; }
.flashcard:hover { box-shadow: 0 12px 28px rgba(0,0,0,0.08); transform: translateY(-2px); }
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
.kanji-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 0.75rem; margin: 0.8rem 0; }
.kanji-card { background: white; border: 1px solid var(--border); border-left: 3px solid var(--blue); border-radius: var(--radius); padding: 1rem 1.1rem; transition: 0.1s; }
.kanji-card:hover { background: var(--paper-alt); }
.kanji-char { font-family: 'Noto Serif JP', serif; font-size: 2.2rem; color: var(--ink); line-height: 1; }
.kanji-readings { font-size: 0.72rem; color: var(--ink-muted); margin-top: 6px; }
.kanji-readings .on  { color: var(--blue); font-family: 'Space Mono', monospace; }
.kanji-readings .kun { color: var(--red); }
.kanji-meaning { font-size: 0.82rem; color: var(--ink-soft); margin-top: 6px; border-top: 1px solid var(--border); padding-top: 6px; }
.upload-note { font-family: 'Space Mono', monospace; font-size: 0.68rem; color: var(--ink-muted); letter-spacing: 0.05em; margin: 0.5rem 0; }
.source-badge { display: inline-block; font-family: 'Space Mono', monospace; font-size: 0.6rem; letter-spacing: 0.08em; text-transform: uppercase; padding: 3px 8px; border-radius: 2px; margin-bottom: 0.6rem; }
.badge-text { background: var(--paper-warm); color: var(--ink-muted); }
.badge-pdf  { background: #fde8e8; color: var(--red); }
.badge-img  { background: #e8f0fd; color: var(--blue); }

/* Word separator pill style */
.word-pill {
    display: inline-block;
    background-color: #f0ece8;
    padding: 2px 6px;
    border-radius: 16px;
    margin-right: 8px;
    margin-bottom: 4px;
    font-family: 'Noto Sans JP', sans-serif;
    font-size: 1.1rem;
    line-height: 1.8;
    transition: all 0.1s;
}
.word-pill:hover {
    background-color: #e0dad4;
    transform: scale(1.02);
}
</style>
"""
try:
    st.html(_CSS)
except AttributeError:
    st.markdown(_CSS, unsafe_allow_html=True)

# ============================================================================
# Session state
# ============================================================================
DEFAULTS = {
    'saved_vocab':      {},
    'history':          [],
    'segments':         [],
    'analysis_count':   0,
    'current_text':     '',
    'fc_index':         0,
    'fc_flipped':       False,
    'fc_mastered':      set(),
    'dict_query':       '',
    'dict_results':     [],
    'ai_result':        '',
    'ai_text_used':     '',
    'translation':      '',
    'translation_src':  '',
    'card_defs':        {},
    'kanji_details':    {},
    'kanji_ai_result':  '',
    'input_source':     'text',
    'groq_key':         os.environ.get('GROQ_API_KEY', ''),
    'furigana_translation': '',
    'furigana_translation_source': '',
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
        return [p for p in GRAMMAR_PATTERNS if re.search(p["pattern"], text)]

    def extract_unique_kanji(self, text):
        seen = []
        for c in text:
            if '\u4e00' <= c <= '\u9fff' and c not in seen:
                seen.append(c)
        return seen


@st.cache_resource(show_spinner=False)
def load_analyzer():
    return JapaneseAnalyzer()


# ============================================================================
# PDF / Image extraction (multi-engine fallback)
# ============================================================================
def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    # Method 1: pdfplumber
    try:
        import pdfplumber
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            text = "\n".join(page.extract_text() or "" for page in pdf.pages)
        if text.strip():
            return text.strip()
    except ImportError:
        pass
    except Exception:
        pass

    # Method 2: pypdf
    try:
        import pypdf
        reader = pypdf.PdfReader(io.BytesIO(pdf_bytes))
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        if text.strip():
            return text.strip()
    except ImportError:
        pass
    except Exception:
        pass

    # Method 3: raw decode
    try:
        raw = pdf_bytes.decode('utf-8', errors='ignore')
        if raw.strip():
            return raw.strip()
    except Exception:
        pass

    return "__ERROR__No text extracted. This PDF may be image-based. Use Image OCR tab."


def extract_text_from_image_groq(image_bytes: bytes, mime_type: str, groq_key: str) -> str:
    b64 = base64.b64encode(image_bytes).decode()
    payload = {
        "model": "meta-llama/llama-4-scout-17b-16e-instruct",
        "messages": [{
            "role": "user",
            "content": [
                {"type": "image_url", "image_url": {"url": f"data:{mime_type};base64,{b64}"}},
                {"type": "text", "text": (
                    "This image contains Japanese text — it may be manga dialogue, "
                    "a scan, handwriting, or a printed passage. "
                    "Transcribe ALL Japanese text exactly as it appears, preserving "
                    "kanji, hiragana, katakana, and punctuation. "
                    "Output ONLY the raw Japanese text. No commentary, no translation. "
                    "If there are multiple speech bubbles or panels, list them in "
                    "reading order separated by newlines."
                )}
            ]
        }],
        "max_tokens": 2048,
        "temperature": 0.1,
    }
    try:
        resp = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {groq_key}", "Content-Type": "application/json"},
            json=payload,
            timeout=45
        )
        if resp.status_code == 200:
            return resp.json()["choices"][0]["message"]["content"].strip()
        elif resp.status_code == 401:
            return "__AUTH_ERROR__"
        else:
            return f"__ERROR__Groq {resp.status_code}: {resp.text[:200]}"
    except Exception as e:
        return f"__ERROR__{e}"


# ============================================================================
# Jisho API
# ============================================================================
def jisho_lookup(word):
    try:
        r = requests.get(
            "https://jisho.org/api/v1/search/words",
            params={"keyword": word}, timeout=6
        )
        if r.status_code == 200:
            return r.json().get("data", [])[:3]
    except Exception:
        pass
    return []

def jisho_short_def(word):
    results = jisho_lookup(word)
    if not results:
        return ""
    senses = results[0].get("senses", [])
    if not senses:
        return ""
    return "; ".join(senses[0].get("english_definitions", [])[:2])

def jisho_kanji_info(char: str) -> dict:
    try:
        r = requests.get(
            "https://jisho.org/api/v1/search/words",
            params={"keyword": char}, timeout=6
        )
        data = r.json().get("data", [])
        if data:
            entry = data[0]
            senses = entry.get("senses", [])
            meanings = []
            for s in senses[:3]:
                meanings.extend(s.get("english_definitions", [])[:2])
            readings = [j.get("reading", "") for j in entry.get("japanese", [])[:3] if j.get("reading")]
            return {"meanings": meanings[:4], "readings": readings}
    except Exception:
        pass
    return {}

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
# Groq helpers
# ============================================================================
def groq_chat(messages: list, groq_key: str, model: str = "llama-3.3-70b-versatile",
              max_tokens: int = 1024, temperature: float = 0.4) -> str:
    try:
        resp = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {groq_key}", "Content-Type": "application/json"},
            json={"model": model, "messages": messages, "max_tokens": max_tokens, "temperature": temperature},
            timeout=35
        )
        if resp.status_code == 200:
            return resp.json()["choices"][0]["message"]["content"]
        elif resp.status_code == 401:
            return "__AUTH_ERROR__"
        else:
            return f"__ERROR__Groq {resp.status_code}: {resp.text[:200]}"
    except Exception as e:
        return f"__ERROR__{e}"

def groq_translate(text: str, groq_key: str) -> str:
    return groq_chat(
        [{"role": "user", "content": f"Translate the following Japanese text into natural, fluent English. Output ONLY the translation.\n\n{text}"}],
        groq_key, max_tokens=512, temperature=0.3
    )

def groq_explain(text: str, groq_key: str) -> str:
    prompt = (
        "You are Natsu, a warm and expert Japanese language tutor.\n\n"
        "Analyze this Japanese text for a learner:\n" + text + "\n\n"
        "Provide a structured explanation:\n"
        "1. **Translation** - natural English meaning\n"
        "2. **Sentence structure** - break down the grammatical pieces simply\n"
        "3. **Key vocabulary** - 3-5 important words with readings and meanings\n"
        "4. **Grammar points** - explain notable patterns (particles, verb forms, etc.)\n"
        "5. **Nuance and context** - formality level, cultural notes, anything interesting\n\n"
        "Be warm, educational, and conversational."
    )
    return groq_chat([{"role": "user", "content": prompt}], groq_key, max_tokens=1200, temperature=0.4)

def groq_kanji_breakdown(kanji_list: list, text: str, groq_key: str) -> str:
    kanji_str = "、".join(kanji_list[:20])
    prompt = (
        "You are a Japanese kanji tutor. The student is reading this text:\n"
        f"「{text[:400]}」\n\n"
        f"Explain each of these kanji that appear in the text: {kanji_str}\n\n"
        "For each kanji provide:\n"
        "- The kanji character\n"
        "- On'yomi reading(s) in katakana\n"
        "- Kun'yomi reading(s) in hiragana\n"
        "- Core meanings\n"
        "- How it is used in this specific text\n\n"
        "Format as a clean numbered list. Be concise and helpful for a learner."
    )
    return groq_chat([{"role": "user", "content": prompt}], groq_key, max_tokens=1800, temperature=0.3)

def groq_mnemonic(word: str, reading: str, groq_key: str) -> str:
    prompt = (
        f"Create a short, memorable mnemonic for this Japanese word:\n"
        f"Word: {word}\nReading: {reading}\n\n"
        "Give a 1-2 sentence mnemonic that helps an English speaker remember "
        "both the reading and meaning. Be creative and fun!"
    )
    return groq_chat([{"role": "user", "content": prompt}], groq_key, max_tokens=150, temperature=0.7)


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

    st.markdown('<div class="sb-label">Groq API Key</div>', unsafe_allow_html=True)
    groq_input = st.text_input(
        "groq_key_field",
        value=st.session_state.groq_key,
        type="password",
        placeholder="gsk_… · console.groq.com",
        label_visibility="collapsed",
        key="groq_key_field"
    )
    if groq_input:
        st.session_state.groq_key = groq_input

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
        ("マンガ",   "俺は絶対に諦めない！仲間を守るためなら、どんな敵でも倒してみせる！"),
    ]
    for label, txt in examples:
        if st.button(label, key=f"ex_{label}", use_container_width=True):
            st.session_state.current_text = txt
            st.session_state.input_source = 'text'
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
      Text · PDF · Image / Manga · Furigana · Kanji · Grammar · Dictionary · AI · Flashcards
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

# ── Input ──────────────────────────────────────────────────────────────────
st.markdown('<div class="sec-label">Input</div>', unsafe_allow_html=True)

input_mode = st.radio(
    "input_mode",
    ["✏️ Text", "📄 PDF", "🖼️ Image / Manga"],
    horizontal=True,
    label_visibility="collapsed"
)

analyzed_text = ""
run = False
source_label = "text"

# ── Text mode ──
if input_mode == "✏️ Text":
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
    if run:
        analyzed_text = text.strip()
        source_label  = "text"

# ── PDF mode ──
elif input_mode == "📄 PDF":
    st.markdown('<p class="upload-note">Upload a PDF containing Japanese text — novel pages, textbook, article, etc.</p>', unsafe_allow_html=True)
    pdf_file = st.file_uploader("Upload PDF", type=["pdf"], label_visibility="collapsed", key="pdf_uploader")
    if pdf_file:
        bc1, _ = st.columns([2, 6])
        with bc1:
            run = st.button("Extract & Analyze →", type="primary", use_container_width=True)
        if run:
            with st.spinner("Extracting text from PDF…"):
                raw = extract_text_from_pdf(pdf_file.read())
            if raw.startswith("__ERROR__"):
                st.error(f"PDF extraction failed: {raw[9:]}")
                st.stop()
            elif not raw.strip():
                st.warning("No text extracted. The PDF may be image-based — try the Image tab instead.")
                st.stop()
            else:
                analyzed_text = raw
                source_label  = "pdf"

# ── Image / Manga mode ──
elif input_mode == "🖼️ Image / Manga":
    st.markdown('<p class="upload-note">Upload a manga panel, scan, or photo with Japanese text. Groq vision will OCR it.</p>', unsafe_allow_html=True)
    if not st.session_state.groq_key:
        st.warning("⚠️ A Groq API key is required for image OCR — enter it in the sidebar.")
    img_file = st.file_uploader(
        "Upload image", type=["jpg", "jpeg", "png", "webp"],
        label_visibility="collapsed", key="img_uploader"
    )
    if img_file:
        col_img, col_ctrl = st.columns([2, 3])
        with col_img:
            st.image(img_file, use_container_width=True)
        with col_ctrl:
            run = st.button("OCR & Analyze →", type="primary", use_container_width=True)
        if run:
            if not st.session_state.groq_key:
                st.error("Enter your Groq API key in the sidebar first.")
                st.stop()
            mime_map = {"image/jpg": "image/jpeg"}
            mime = mime_map.get(img_file.type, img_file.type)
            with st.spinner("Running Groq vision OCR…"):
                raw = extract_text_from_image_groq(img_file.read(), mime, st.session_state.groq_key)
            if raw == "__AUTH_ERROR__":
                st.error("Invalid Groq API key.")
                st.stop()
            elif raw.startswith("__ERROR__"):
                st.error(f"OCR failed: {raw[9:]}")
                st.stop()
            elif not raw.strip():
                st.warning("No Japanese text detected in the image.")
                st.stop()
            else:
                st.success("Text extracted! Edit below if needed, then it will be analyzed.")
                if 'ocr_raw' not in st.session_state or st.session_state.ocr_raw != raw:
                    st.session_state.ocr_raw = raw
                    st.rerun()

    if st.session_state.get('ocr_raw') and not run:
        edited = st.text_area(
            "Extracted text (edit if needed)",
            value=st.session_state.ocr_raw,
            height=100,
            key="ocr_edit"
        )
        if st.button("Analyze extracted text →", type="primary", key="ocr_analyze"):
            analyzed_text = edited.strip()
            source_label  = "image"
            run = True

# ── Run analysis ────────────────────────────────────────────────────────────
if run and analyzed_text.strip():
    st.session_state.analysis_count  += 1
    st.session_state.current_text     = analyzed_text
    st.session_state.input_source     = source_label
    st.session_state.history.append({
        'preview': analyzed_text[:26] + ('…' if len(analyzed_text) > 26 else ''),
        'time':    datetime.now().strftime("%H:%M"),
    })
    st.session_state.fc_index       = 0
    st.session_state.fc_flipped     = False
    st.session_state.dict_results   = []
    st.session_state.dict_query     = ''
    st.session_state.ai_result      = ''
    st.session_state.ai_text_used   = ''
    st.session_state.card_defs      = {}
    st.session_state.kanji_details  = {}
    st.session_state.kanji_ai_result= ''
    st.session_state.segments       = analyzer.analyze(analyzed_text)
    if st.session_state.get('furigana_translation_source') != analyzed_text:
        st.session_state.furigana_translation = ''
elif run:
    st.warning("Please provide some Japanese content above.")

# ── Render results ──────────────────────────────────────────────────────────
if st.session_state.segments:
    segments      = st.session_state.segments
    analyzed_text = st.session_state.current_text
    stats         = analyzer.stats(segments)
    grammar       = analyzer.detect_grammar(analyzed_text)

    if not stats:
        st.error("No Japanese text detected.")
        st.stop()

    # Source badge
    src       = st.session_state.input_source
    badge_cls = {'pdf': 'badge-pdf', 'image': 'badge-img'}.get(src, 'badge-text')
    badge_lbl = {'pdf': '📄 PDF', 'image': '🖼️ Image OCR'}.get(src, '✏️ Text')
    st.markdown(f'<span class="source-badge {badge_cls}">{badge_lbl}</span>', unsafe_allow_html=True)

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

    # ── Furigana Reading (top) ─────────────────────────────────────────────
    st.markdown('<div class="sec-label">Furigana Reading</div>', unsafe_allow_html=True)
    furigana_html = analyzer.furigana_html(segments)
    st.markdown(
        f'<div class="furi-panel"><div class="furi-text">{furigana_html}</div></div>',
        unsafe_allow_html=True
    )

    # ── Translation (bottom) ───────────────────────────────────────────────
    st.markdown('<div class="sec-label">English Translation</div>', unsafe_allow_html=True)
    if not st.session_state.groq_key:
        st.info("Enter Groq API key in sidebar to enable translation.")
    else:
        # Ensure the source tracker exists
        if 'furigana_translation_source' not in st.session_state:
            st.session_state.furigana_translation_source = ''
        
        if (st.session_state.furigana_translation_source != analyzed_text or 
            not st.session_state.furigana_translation):
            if st.button("Translate with Groq →", key="furigana_translate_btn", use_container_width=True):
                with st.spinner("Translating..."):
                    trans = groq_translate(analyzed_text, st.session_state.groq_key)
                    if trans.startswith("__ERROR__") or trans == "__AUTH_ERROR__":
                        st.error("Translation failed. Check API key or network.")
                    else:
                        st.session_state.furigana_translation = trans
                        st.session_state.furigana_translation_source = analyzed_text
                        st.rerun()
        else:
            st.markdown(
                f'<div class="furi-panel" style="background: #faf7f2;">'
                f'<div style="font-family: \'Noto Sans JP\', sans-serif; font-size: 1rem; line-height: 1.8; color: var(--ink-soft);">'
                f'{st.session_state.furigana_translation}</div></div>',
                unsafe_allow_html=True
            )
            if st.button("⟳ Re-translate", key="retranslate_furigana", use_container_width=True):
                st.session_state.furigana_translation = ''
                st.rerun()

    # Tabs (8 tabs including Word Separator)
    tab_words, tab_kanji, tab_grammar, tab_dict, tab_ai, tab_flash, tab_export, tab_spaced = st.tabs([
        "Word Cards", "Kanji", "Grammar", "Dictionary", "AI Explainer", "Flashcards", "Export", "Word Separator"
    ])

    # ── TAB 1: WORD CARDS ──────────────────────────────────────────────────
    with tab_words:
        seen_words     = set()
        unique_content = []
        for s in segments:
            if not s['is_punct'] and s['word'].strip() and s['word'] not in seen_words:
                seen_words.add(s['word'])
                unique_content.append(s)

        to_fetch = [
            s['word'] for s in unique_content
            if s['has_kanji'] and len(s['word']) > 1
            and s['word'] not in st.session_state.card_defs
        ]
        if to_fetch:
            with st.spinner(f"Fetching definitions for {len(to_fetch)} words…"):
                for w in to_fetch:
                    st.session_state.card_defs[w] = jisho_short_def(w)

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

    # ── TAB 2: KANJI ───────────────────────────────────────────────────────
    with tab_kanji:
        unique_kanji = analyzer.extract_unique_kanji(analyzed_text)

        if not unique_kanji:
            st.info("No kanji found in this text.")
        else:
            st.markdown(
                f'<div class="sec-label">{len(unique_kanji)} unique kanji</div>',
                unsafe_allow_html=True
            )

            to_lookup = [k for k in unique_kanji if k not in st.session_state.kanji_details]
            if to_lookup:
                with st.spinner(f"Looking up {len(to_lookup)} kanji…"):
                    for k in to_lookup[:40]:
                        st.session_state.kanji_details[k] = jisho_kanji_info(k)

            kanji_html = '<div class="kanji-grid">'
            for k in unique_kanji[:40]:
                d        = st.session_state.kanji_details.get(k, {})
                meanings = "、".join(d.get("meanings", [])[:3]) or "—"
                readings = "　".join(d.get("readings", [])[:3]) or "—"
                kanji_html += (
                    f'<div class="kanji-card">'
                    f'<div class="kanji-char">{k}</div>'
                    f'<div class="kanji-readings">読み: <span class="on">{readings}</span></div>'
                    f'<div class="kanji-meaning">{meanings}</div>'
                    f'</div>'
                )
            kanji_html += '</div>'
            st.markdown(kanji_html, unsafe_allow_html=True)

            st.markdown('<div class="sec-label">AI Kanji Breakdown · Groq</div>', unsafe_allow_html=True)
            if not st.session_state.groq_key:
                st.info("Enter your Groq API key in the sidebar for the AI kanji breakdown.")
            else:
                if st.button("Explain all kanji with Groq →", key="kanji_explain_btn", type="primary"):
                    with st.spinner("Groq is breaking down the kanji…"):
                        result = groq_kanji_breakdown(unique_kanji, analyzed_text, st.session_state.groq_key)
                    if result == "__AUTH_ERROR__":
                        st.error("Invalid Groq API key.")
                    elif result.startswith("__ERROR__"):
                        st.error(result[9:])
                    else:
                        st.session_state.kanji_ai_result = result

                if st.session_state.kanji_ai_result:
                    st.markdown('<div class="ai-panel">', unsafe_allow_html=True)
                    st.markdown(st.session_state.kanji_ai_result)
                    st.markdown('</div>', unsafe_allow_html=True)

    # ── TAB 3: GRAMMAR ─────────────────────────────────────────────────────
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

    # ── TAB 4: DICTIONARY ──────────────────────────────────────────────────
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

    # ── TAB 5: AI EXPLAINER ────────────────────────────────────────────────
    with tab_ai:
        st.markdown('<div class="sec-label">AI Sentence Explainer · Groq</div>', unsafe_allow_html=True)

        if not st.session_state.groq_key:
            st.warning("Enter your Groq API key in the sidebar to use AI features.")
        else:
            col_tr, col_ex = st.columns(2)

            with col_tr:
                if st.button("Translate with Groq →", key="btn_translate", use_container_width=True):
                    with st.spinner("Translating…"):
                        result = groq_translate(analyzed_text, st.session_state.groq_key)
                    if result == "__AUTH_ERROR__":
                        st.error("Invalid Groq API key.")
                    elif result.startswith("__ERROR__"):
                        st.error(result[9:])
                    else:
                        st.session_state['translation']     = result
                        st.session_state['translation_src'] = analyzed_text

            with col_ex:
                if st.button("Full Explanation →", key="ai_explain_btn", type="primary", use_container_width=True):
                    with st.spinner("Groq is thinking…"):
                        result = groq_explain(analyzed_text, st.session_state.groq_key)
                    if result == "__AUTH_ERROR__":
                        st.error("Invalid Groq API key.")
                    elif result.startswith("__ERROR__"):
                        st.error(result[9:])
                    else:
                        st.session_state.ai_result    = result
                        st.session_state.ai_text_used = analyzed_text

            if st.session_state.get('translation'):
                stale = st.session_state.get('translation_src') != analyzed_text
                if stale:
                    st.info("Translation is from a previous text.")
                st.markdown(
                    '<div class="ai-panel">'
                    '<div class="sec-label" style="margin-top:0">Translation</div>'
                    '<p style="font-size:1.05rem;color:var(--ink);line-height:1.8;">'
                    + st.session_state['translation'] + '</p></div>',
                    unsafe_allow_html=True
                )

            if st.session_state.ai_result:
                if st.session_state.ai_text_used != analyzed_text:
                    st.info("Showing explanation for a previous text. Re-click to update.")
                st.markdown('<div class="ai-panel">', unsafe_allow_html=True)
                st.markdown(st.session_state.ai_result)
                st.markdown('</div>', unsafe_allow_html=True)

    # ── TAB 6: FLASHCARDS ──────────────────────────────────────────────────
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

                if st.session_state.groq_key:
                    hint_key = f"hint_{word}"
                    if st.button("💡 Mnemonic hint", key=f"hint_btn_{idx}"):
                        with st.spinner("Generating memory hint…"):
                            hint = groq_mnemonic(word, data.get('hiragana', ''), st.session_state.groq_key)
                            if not hint.startswith("__"):
                                st.session_state[hint_key] = hint
                    if st.session_state.get(hint_key):
                        st.info(f"💡 {st.session_state[hint_key]}")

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

    # ── TAB 7: EXPORT ──────────────────────────────────────────────────────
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

    # ── TAB 8: WORD SEPARATOR ──────────────────────────────────────────────
    with tab_spaced:
        st.markdown('<div class="sec-label">Spaced Text – Word Boundaries</div>', unsafe_allow_html=True)

        word_blocks = []
        for seg in segments:
            word = seg['word']
            if seg.get('is_punct'):
                if word_blocks:
                    word_blocks[-1] += word
                else:
                    word_blocks.append(word)
            else:
                word_blocks.append(word)

        pills_html = ''.join(
            f'<span class="word-pill">{w}</span>'
            for w in word_blocks if w.strip()
        )

        st.markdown(
            f'<div class="furi-panel" style="background: white; line-height: 2.2;">{pills_html}</div>',
            unsafe_allow_html=True
        )
        st.caption("Each word is shown as a separate pill. Punctuation stays attached to the previous word. Hover over a pill to see a subtle highlight.")

# ── END OF FILE ─────────────────────────────────────────────────────────────