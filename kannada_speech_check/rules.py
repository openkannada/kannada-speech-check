"""Load the orthography and category rules from rules/*.toml."""

from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass
from functools import cache
from pathlib import Path

RULES_DIR = Path(__file__).resolve().parent.parent / "rules"

Alternatives = tuple[str, ...]


def _alts(value: str | list[str]) -> Alternatives:
    return (value,) if isinstance(value, str) else tuple(value)


@dataclass(frozen=True)
class Orthography:
    consonants: dict[str, Alternatives]
    nukta_forms: dict[str, Alternatives]
    inherent: str
    independent: dict[str, Alternatives]
    signs: dict[str, Alternatives]
    virama: str
    nukta: str
    visarga: str
    anusvara: str
    ignore: frozenset[str]
    anusvara_default: str
    anusvara_before: dict[str, str]
    long: str
    aspiration: str
    replacements: tuple[tuple[str, str], ...]
    long_continuants: str


@cache
def orthography(path: Path = RULES_DIR / "orthography.toml") -> Orthography:
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    before: dict[str, str] = {}
    for letters, nasal in data["anusvara"]["before"].items():
        for letter in letters:
            before[letter] = nasal
    return Orthography(
        consonants={k: _alts(v) for k, v in data["consonants"].items()},
        nukta_forms={k: _alts(v) for k, v in data["nukta"].items()},
        inherent=data["vowels"]["inherent"],
        independent={k: _alts(v) for k, v in data["vowels"]["independent"].items()},
        signs={k: _alts(v) for k, v in data["vowels"]["signs"].items()},
        virama=data["marks"]["virama"],
        nukta=data["marks"]["nukta"],
        visarga=data["marks"]["visarga"],
        anusvara="ಂ",
        ignore=frozenset(data["marks"]["ignore"]),
        anusvara_default=data["anusvara"]["default"],
        anusvara_before=before,
        long=data["gemination"]["long"],
        aspiration=data["gemination"]["aspiration"],
        replacements=tuple((a, b) for a, b in data["normalize"]["replace"]),
        long_continuants=data["normalize"]["long_continuants"]["letters"],
    )


@dataclass(frozen=True)
class Categories:
    patterns: dict[str, re.Pattern[str]]
    raw_patterns: dict[str, re.Pattern[str]]


@cache
def categories(path: Path = RULES_DIR / "categories.toml") -> Categories:
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    return Categories(
        patterns={k: re.compile(v) for k, v in data["patterns"].items()},
        raw_patterns={k: re.compile(v) for k, v in data["raw_patterns"].items()},
    )
