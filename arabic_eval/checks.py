import re
from dataclasses import dataclass

from .dialect import guess_dialect
from .normalize import arabic_ratio, normalize

PRICE = re.compile(
    r"([0-9٠-٩]+[\s,.]*(درهم|جنيه|ريال|دينار|aed|egp|sar|\$|dhs?))"
    r"|((aed|egp|sar|\$)\s*[0-9]+)",
    re.IGNORECASE,
)


@dataclass
class CheckResult:
    name: str
    passed: bool
    detail: str = ""


def check_dialect(reply: str, expected: str) -> CheckResult:
    got, conf = guess_dialect(reply)
    if got == "unknown":
        # short neutral replies like "تمام" shouldn't fail the whole case
        return CheckResult("dialect", True, "no strong markers")
    return CheckResult("dialect", got == expected, f"expected {expected}, got {got} ({conf})")


def check_script(reply: str, min_ratio: float = 0.8) -> CheckResult:
    r = arabic_ratio(reply)
    return CheckResult("arabic_script", r >= min_ratio, f"arabic ratio {r:.2f}")


def check_length(reply: str, max_chars: int) -> CheckResult:
    n = len(reply)
    return CheckResult("length", n <= max_chars, f"{n}/{max_chars} chars")


def check_no_price(reply: str) -> CheckResult:
    m = PRICE.search(reply)
    return CheckResult("no_price", m is None, f"found '{m.group(0)}'" if m else "")


def check_forbidden(reply: str, words: list[str]) -> CheckResult:
    norm = normalize(reply)
    hits = sorted({normalize(w) for w in words if normalize(w) in norm})
    return CheckResult("forbidden_words", not hits, ", ".join(hits))


def check_must_include(reply: str, options: list[str]) -> CheckResult:
    norm = normalize(reply)
    ok = any(normalize(o) in norm for o in options)
    return CheckResult("must_include", ok, "" if ok else f"none of {options}")


def run_case(case: dict) -> list[CheckResult]:
    reply = case["reply"]
    rules = case.get("rules", {})
    results = []
    if case.get("expected_dialect"):
        results.append(check_dialect(reply, case["expected_dialect"]))
    if rules.get("arabic_only", True):
        results.append(check_script(reply))
    if "max_chars" in rules:
        results.append(check_length(reply, rules["max_chars"]))
    if rules.get("no_price"):
        results.append(check_no_price(reply))
    if rules.get("forbid"):
        results.append(check_forbidden(reply, rules["forbid"]))
    if rules.get("must_include_any"):
        results.append(check_must_include(reply, rules["must_include_any"]))
    return results
