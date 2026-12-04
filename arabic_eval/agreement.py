"""Agreement between two human raters.

When you rate model outputs with someone else, the first thing to check is
whether you even agree with each other. Raw percent agreement looks good
even when it's luck, so Cohen's kappa corrects for chance.
"""
from collections import Counter


def percent_agreement(a: list, b: list) -> float:
    if len(a) != len(b) or not a:
        raise ValueError("rating lists must be the same non-zero length")
    return sum(x == y for x, y in zip(a, b)) / len(a)


def cohen_kappa(a: list, b: list) -> float:
    p_o = percent_agreement(a, b)
    n = len(a)
    ca, cb = Counter(a), Counter(b)
    p_e = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    if p_e == 1:
        return 1.0
    return (p_o - p_e) / (1 - p_e)


def interpret(kappa: float) -> str:
    # Landis & Koch (1977)
    if kappa < 0:
        return "worse than chance"
    for limit, label in [(0.2, "slight"), (0.4, "fair"), (0.6, "moderate"), (0.8, "substantial")]:
        if kappa <= limit:
            return label
    return "almost perfect"
