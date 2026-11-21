"""Expected phonemes of Kannada text, derived from the orthography rules."""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass

from .ipa import normalize, tokens
from .rules import Alternatives, Orthography, orthography


@dataclass(frozen=True)
class Segment:
    """One expected phoneme; any of `alternatives` is accepted."""

    alternatives: Alternatives
    consonant: bool = False

    def accepts(self, token: str) -> bool:
        return token in self.alternatives

    def __str__(self) -> str:
        if len(self.alternatives) == 1:
            return self.alternatives[0]
        return "(" + "|".join(self.alternatives) + ")"


def _segs(alts: Alternatives, rules: Orthography, consonant: bool = False) -> list[Segment]:
    """Segments for one rule value; a single value like "ru" becomes one segment per phoneme."""
    if len(alts) == 1:
        return [Segment((t,), consonant) for t in tokens(alts[0], rules)]
    normalized = tuple(dict.fromkeys(normalize(a, rules) for a in alts))
    if any(len(tokens(a, rules)) != 1 for a in normalized):
        raise ValueError(f"alternatives must be single phonemes: {alts}")
    return [Segment(normalized, consonant)]


def _next_letter(text: str, start: int, rules: Orthography) -> str:
    for ch in text[start:]:
        if ch not in rules.ignore:
            return ch
    return ""


def _word_segments(word: str, rules: Orthography) -> list[Segment]:
    segs: list[Segment] = []
    i = 0
    while i < len(word):
        ch = word[i]
        if ch in rules.consonants:
            alts = rules.consonants[ch]
            j = i + 1
            if j < len(word) and word[j] == rules.nukta:
                alts = rules.nukta_forms.get(ch, alts)
                j += 1
            segs.extend(_segs(alts, rules, consonant=True))
            following = word[j] if j < len(word) else ""
            if following == rules.virama:
                j += 1
            elif following in rules.signs:
                segs.extend(_segs(rules.signs[following], rules))
                j += 1
            else:
                segs.extend(_segs((rules.inherent,), rules))
            i = j
        elif ch in rules.independent:
            segs.extend(_segs(rules.independent[ch], rules))
            i += 1
        elif ch == rules.anusvara:
            nasal = rules.anusvara_before.get(_next_letter(word, i + 1, rules), rules.anusvara_default)
            segs.extend(_segs((nasal,), rules, consonant=True))
            i += 1
        elif ch == "ಃ":
            segs.extend(_segs((rules.visarga,), rules, consonant=True))
            i += 1
        else:
            raise ValueError(f"no rule for {ch!r} (U+{ord(ch):04X}) in {word!r}")
    return _merge_geminates(segs, rules)


def _merge_geminates(segs: list[Segment], rules: Orthography) -> list[Segment]:
    out: list[Segment] = []
    for seg in segs:
        prev = out[-1] if out else None
        if prev is not None and prev.consonant and seg.consonant:
            if prev.alternatives == seg.alternatives:
                out[-1] = Segment(tuple(a + rules.long for a in prev.alternatives), True)
                continue
            aspirated = tuple(a + rules.aspiration for a in prev.alternatives)
            if all(a in seg.alternatives for a in aspirated):
                out[-1] = Segment(tuple(a + rules.long + rules.aspiration for a in prev.alternatives), True)
                continue
        out.append(seg)
    return out


def expected_words(text: str, rules: Orthography | None = None) -> list[list[Segment]]:
    """Expected segments for each Kannada word of `text`; punctuation is skipped."""
    rules = rules or orthography()
    text = unicodedata.normalize("NFC", text)
    words = []
    for raw in text.split():
        word = "".join(ch for ch in raw if ch not in rules.ignore and _is_kannada(ch))
        if word:
            words.append(_word_segments(word, rules))
    return words


def expected(text: str, rules: Orthography | None = None) -> list[Segment]:
    return [seg for word in expected_words(text, rules) for seg in word]


def render(segs: list[Segment]) -> str:
    return "".join(str(s) for s in segs)


def _is_kannada(ch: str) -> bool:
    return 0x0C80 <= ord(ch) <= 0x0CFF
