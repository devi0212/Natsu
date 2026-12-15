"""natsu-core: Japanese text analysis for learners.

Tokens with readings, furigana markup, grammar-point detection and kanji
lists, built on fugashi + UniDic.
"""
__version__ = "0.1.0"

from . import furi  # noqa: E402
from .analyze import Analysis, analyze  # noqa: E402
from .grammar import GrammarHit, derive, expand_pattern, find, find_in_text  # noqa: E402
from .tokens import Token, furigana, tokenize  # noqa: E402

__all__ = ["furi", "Analysis", "analyze", "GrammarHit", "derive", "expand_pattern",
           "find", "find_in_text", "Token", "furigana", "tokenize", "__version__"]
