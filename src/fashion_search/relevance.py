"""Decide whether a product name really matches a search query.

Store search engines are loose: a search for "quarter zip" also returns polo
shirts and sweatsuits. ``matches`` keeps a product only if its name contains
every word of the query, after normalising both sides so that wording
differences don't cause misses:

- case, hyphens and punctuation are ignored ("Half-Zip" == "half zip");
- simple plurals are ignored ("sweaters" == "sweater");
- phrases that mean the same garment are treated as one term, e.g.
  "quarter zip", "half zip" and "1/4 zip" (see ``SYNONYMS``).
"""

import re

# Canonical term -> the word sequences that mean it. Matched as whole phrases,
# so "half zip" counts but "half tights" does not.
SYNONYMS: dict[str, list[tuple[str, ...]]] = {
    "quarterzip": [
        ("quarter", "zip"),
        ("half", "zip"),
        ("1/4", "zip"),
        ("1/2", "zip"),
        ("qtr", "zip"),
        ("quarterzip",),
        ("halfzip",),
    ],
}

_TOKEN = re.compile(r"[a-z0-9/]+")


def matches(query: str, product_name: str) -> bool:
    """True if every term of ``query`` appears in ``product_name``."""
    wanted = _terms(query, keep_parts=False)
    have = _terms(product_name, keep_parts=True)
    return set(wanted) <= set(have)


def _terms(text: str, keep_parts: bool) -> list[str]:
    """Normalise text into comparable terms.

    For queries (``keep_parts=False``) a synonym phrase is replaced by its
    canonical term, so "quarter zip" requires the concept, not the literal word
    "quarter". For product names (``keep_parts=True``) the canonical term is
    added and the original words are kept, so a search for just "zip" still
    finds a "Half-Zip Sweater".
    """
    tokens = _TOKEN.findall(text.lower().replace("-", " "))
    terms: list[str] = []
    i = 0
    while i < len(tokens):
        phrase = _synonym_at(tokens, i)
        if phrase:
            canonical, length = phrase
            terms.append(canonical)
            if keep_parts:
                terms.extend(tokens[i : i + length])
            i += length
        else:
            terms.append(tokens[i])
            i += 1
    return [_singular(t) for t in terms]


def _synonym_at(tokens: list[str], i: int) -> tuple[str, int] | None:
    for canonical, phrases in SYNONYMS.items():
        for phrase in phrases:
            if tuple(tokens[i : i + len(phrase)]) == phrase:
                return canonical, len(phrase)
    return None


def _singular(word: str) -> str:
    if word.endswith("sses"):  # dresses -> dress
        return word[:-2]
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word
