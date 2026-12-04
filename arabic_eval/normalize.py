import re

TASHKEEL = re.compile(r"[ؗ-ًؚ-ْٰ]")
TATWEEL = "ـ"
ARABIC_CHAR = re.compile(r"[؀-ۿ]")
LATIN_CHAR = re.compile(r"[A-Za-z]")
