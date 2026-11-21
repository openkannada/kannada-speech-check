"""Bring IPA strings to one broad notation and split them into phoneme tokens."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .rules import Orthography

_TOKEN = re.compile(r"(?:ai|au|[^\sːʰ̀-ͯ])[̀-ͯ]*ː?ʰ?")


def normalize(ipa: str, rules: Orthography | None = None) -> str:
    if rules is None:
        from .rules import orthography

        rules = orthography()
    for old, new in rules.replacements:
        ipa = ipa.replace(old, new)
    for c in rules.long_continuants:
        ipa = ipa.replace(c + c, c + "ː")
    return ipa


def tokens(ipa: str, rules: Orthography | None = None) -> list[str]:
    """Phoneme tokens of an IPA string; a diphthong never spans a word break."""
    return [t for word in normalize(ipa, rules).split() for t in _TOKEN.findall(word)]
