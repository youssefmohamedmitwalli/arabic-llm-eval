import pytest

from arabic_eval.agreement import cohen_kappa, percent_agreement
from arabic_eval.checks import check_no_price, check_script, run_case
from arabic_eval.dialect import guess_dialect
from arabic_eval.normalize import normalize


def test_normalize_unifies_spellings():
    assert normalize("إمتى") == normalize("امتى") == "امتي"
    assert normalize("مُمْتَاز") == "ممتاز"
    assert normalize("حلـــوة") == "حلوه"


@pytest.mark.parametrize("text,expected", [
    ("شلون اقدر احجز؟ ابي موعد باكر", "gulf"),
    ("عايز اعرف السعر كده ازاي", "egyptian"),
    ("بدي احجز هلق، كتير مستعجل", "levantine"),
    ("هل يمكنك أن تخبرني ماذا سيتم", "msa"),
])
def test_guess_dialect(text, expected):
    assert guess_dialect(text)[0] == expected


def test_unknown_when_no_markers():
    assert guess_dialect("مرحبا")[0] == "unknown"


def test_price_detection():
    assert not check_no_price("يبدأ من 1500 درهم").passed
    assert not check_no_price("only AED 900").passed
    assert check_no_price("نرسل لك فريق يعاين ببلاش").passed


def test_script_flags_english_reply():
    assert not check_script("Sorry to hear that!").passed
    assert check_script("حياك الله").passed


def test_run_case_catches_wrong_dialect():
    case = {
        "id": "x", "reply": "عايز تحجز امتي؟",
        "expected_dialect": "gulf", "rules": {},
    }
    results = {r.name: r.passed for r in run_case(case)}
    assert results["dialect"] is False


def test_kappa():
    a = ["good", "bad", "good", "good"]
    assert cohen_kappa(a, a) == 1.0
    assert percent_agreement(a, ["good", "bad", "bad", "good"]) == 0.75
    with pytest.raises(ValueError):
        percent_agreement([], [])
