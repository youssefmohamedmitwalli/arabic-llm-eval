"""Marker-based dialect guess.

This is not a classifier. It counts words that strongly point to one
dialect. It's fast, needs no model, and is good enough to catch the most
common failure I see in chatbots: the customer writes in Gulf Arabic and
the bot answers in Egyptian or stiff MSA.

Words are written in normalized form (see normalize.py), so ة is ه and ى is ي.
Weight 2 = almost only used in that dialect, 1 = common there but shared.
"""
from collections import Counter

from .normalize import tokens

MARKERS = {
    "gulf": {
        "شلون": 2, "وش": 2, "ابي": 2, "ابغي": 2, "ابغا": 2, "تبي": 2, "تبغي": 2,
        "تبون": 2, "وايد": 2, "الحين": 2, "باكر": 2, "مب": 2, "هالحين": 2,
        "زين": 1, "ليش": 1, "وين": 1, "شو": 1, "عشان": 1, "يعطيك": 1,
        "حياك": 2, "هلا": 1, "مشكور": 1, "تامر": 2, "اخوي": 1, "خلاص": 1,
    },
    "egyptian": {
        "عايز": 2, "عاوز": 2, "عايزه": 2, "ازاي": 2, "دلوقتي": 2, "كده": 2,
        "بتاع": 2, "اوي": 2, "فين": 2, "امتي": 2, "حاجه": 1, "ده": 2, "دي": 1,
        "بقي": 1, "مش": 1, "ايه": 1, "ليه": 1, "النهارده": 2, "بكره": 1,
        "حضرتك": 1, "اهو": 2, "خالص": 1, "عشان": 1,
    },
    "levantine": {
        "بدي": 2, "بدك": 2, "بدكن": 2, "هلق": 2, "هلا": 1, "كتير": 2, "منيح": 2,
        "هيك": 2, "لسا": 1, "شو": 1, "ليش": 1, "وين": 1, "مش": 1, "كيفك": 1,
        "تمام": 1, "يسلمو": 2, "شي": 1,
    },
    "msa": {
        "سوف": 2, "الذي": 2, "التي": 2, "لماذا": 2, "ماذا": 2, "ليس": 2,
        "يمكنك": 2, "نود": 2, "هل": 1, "لكن": 1, "حيث": 1, "اود": 2, "لديك": 2,
        "لدينا": 2, "سيتم": 2, "بامكانك": 2,
    },
}

DIALECTS = list(MARKERS)


def dialect_scores(text: str) -> dict[str, float]:
    counts = Counter(tokens(text))
    scores = {}
    for dialect, words in MARKERS.items():
        scores[dialect] = sum(w * counts[word] for word, w in words.items())
    return scores


def guess_dialect(text: str) -> tuple[str, float]:
    """Return (dialect, confidence). Dialect is "unknown" if no markers hit."""
    scores = dialect_scores(text)
    total = sum(scores.values())
    if total == 0:
        return "unknown", 0.0
    best = max(scores, key=scores.get)
    return best, round(scores[best] / total, 2)
