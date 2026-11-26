"""Pick the Wikipedia part of data/words.tsv from a word-frequency list.

Usage: python tools/select_words.py WORDS.tsv > picked.tsv

WORDS.tsv has a word and its count per line, commonest first. For each feature below,
the script walks the candidates that have it and takes evenly spaced ones, so the
list mixes very common and less common words. Only the words are kept, not counts.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from kannada_speech_check.score import tag  # noqa: E402

# Fragments of words split at numbers, single letters and misspellings seen in the sample.
EXCLUDE = {
    "ರಲ್ಲಿ",
    "ರಷ್ಟಿತ್ತು",
    "ದವರೆಗೆ",
    "ಕೃ",
    "ದೈ",
    "ಎಂ",
    "ಆಯ್ನ್",
    "ಅಭಿವೃದ್ದಿ",
    "ಸಂಪುರ್ಣವಾಗಿ",
    "ಸಂಧರ್ಭದಲ್ಲಿ",
    "ಚೆನೈ",
    "ಪ್ರೊ",
}

QUOTAS = [
    ("visarga", 15),
    ("geminate_aspirate", 20),
    ("vocalic_r", 25),
    ("anusvara_velar", 15),
    ("anusvara_palatal", 15),
    ("anusvara_retroflex", 15),
    ("anusvara_dental", 15),
    ("anusvara_labial", 15),
    ("anusvara_other", 15),
    ("anusvara_final", 10),
    ("arkavattu", 35),
    ("ra_ottu", 25),
    ("ya_ottu", 20),
    ("geminate", 60),
    ("cluster", 30),
    ("aspirate", 15),
    ("diphthong", 15),
    ("initial_vowel", 10),
    ("final_inherent_a", 20),
    ("final_short_vowel", 20),
    ("final_long_vowel", 20),
    ("final_consonant", 15),
    ("plain", 20),
]


def main(path: str) -> None:
    words = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#"):
            continue
        word = line.split("\t")[0]
        if re.fullmatch(r"[ಀ-೿]{2,14}", word) and not re.search(r"[೦-೯]", word):
            words.append(word)
    tags = {w: set(tag(w, [w])) for w in words}
    for t in tags.values():
        if not t - {"final_inherent_a", "final_short_vowel", "final_long_vowel", "initial_vowel"}:
            t.add("plain")
    chosen: dict[str, str] = {}
    for feature, quota in QUOTAS:
        pool = [w for w in words if feature in tags[w] and w not in chosen]
        step = max(1, len(pool) // quota)
        for w in pool[::step][:quota]:
            chosen[w] = feature
    print("word\tsource\tnote")
    for w, feature in chosen.items():
        print(f"{w}\twiki\t{feature}")


if __name__ == "__main__":
    main(sys.argv[1])
