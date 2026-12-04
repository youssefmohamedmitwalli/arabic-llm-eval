import re

TASHKEEL = re.compile(r"[ؗ-ًؚ-ْٰ]")
TATWEEL = "ـ"
ARABIC_CHAR = re.compile(r"[؀-ۿ]")
LATIN_CHAR = re.compile(r"[A-Za-z]")


def normalize(text: str) -> str:
    """Normalize Arabic so different spellings of the same word match.

    أ إ آ -> ا, ى -> ي, ة -> ه, strip diacritics and tatweel.
    """
    text = TASHKEEL.sub("", text)
    text = text.replace(TATWEEL, "")
    text = re.sub("[أإآ]", "ا", text)
    text = text.replace("ى", "ي").replace("ة", "ه")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def tokens(text: str) -> list[str]:
    text = normalize(text)
    return re.findall(r"[؀-ۿA-Za-z0-9]+", text)


def arabic_ratio(text: str) -> float:
    """Share of letters that are Arabic. Arabizi or English replies score low."""
    ar = len(ARABIC_CHAR.findall(text))
    lat = len(LATIN_CHAR.findall(text))
    if ar + lat == 0:
        return 0.0
    return ar / (ar + lat)
