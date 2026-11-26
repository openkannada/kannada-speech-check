"""Score an engine's Kannada pronunciation against the expected phonemes."""

from __future__ import annotations

import csv
import unicodedata
from collections import defaultdict
from dataclasses import asdict, dataclass, field
from pathlib import Path

from .engine import Engine
from .expected import Segment, expected, render
from .ipa import tokens
from .rules import categories

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
SETS = ("words", "sentences", "numbers")


@dataclass
class Item:
    id: str
    set: str
    text: str
    readings: list[str]
    tags: list[str] = field(default_factory=list)


@dataclass
class Result:
    id: str
    set: str
    text: str
    tags: list[str]
    expected: str
    actual_ipa: str
    actual_x: str
    edits: int
    length: int
    split: bool

    @property
    def correct(self) -> bool:
        return self.edits == 0 and not self.split


def _rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as f:
        lines = [line for line in f if line.strip() and not line.startswith("#")]
    return list(csv.DictReader(lines, delimiter="\t"))


def tag(text: str, readings: list[str]) -> list[str]:
    cats = categories()
    found: set[str] = set()
    for name, pattern in cats.raw_patterns.items():
        if pattern.search(text):
            found.add(name)
    for reading in readings:
        for word in unicodedata.normalize("NFC", reading).replace("‌", "").replace("‍", "").split():
            for name, pattern in cats.patterns.items():
                if pattern.search(word):
                    found.add(name)
    return sorted(found)


def load_items(data_dir: Path = DATA_DIR) -> list[Item]:
    items: list[Item] = []
    for row in _rows(data_dir / "words.tsv"):
        tags = [f"source:{row['source']}"]
        items.append(Item(row["word"], "words", row["word"], [row["word"]], tags))
    for row in _rows(data_dir / "numbers.tsv"):
        readings = row["readings"].split("|")
        items.append(Item(row["input"], "numbers", row["input"], readings, [f"kind:{row['kind']}"]))
    for row in _rows(data_dir / "sentences.tsv"):
        readings = row["reading"].split("|") if row.get("reading") else [row["text"]]
        items.append(Item(row["id"], "sentences", row["text"], readings, []))
    for item in items:
        item.tags = sorted(set(item.tags) | set(tag(item.text, item.readings)))
    return items


def edit_distance(exp: list[Segment], act: list[str]) -> int:
    prev = list(range(len(act) + 1))
    for i, seg in enumerate(exp, 1):
        cur = [i] + [0] * len(act)
        for j, tok in enumerate(act, 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (0 if seg.accepts(tok) else 1))
        prev = cur
    return prev[-1]


def score_item(item: Item, ipa: str, x: str) -> Result:
    act = tokens(ipa)
    best: tuple[int, int, str] | None = None
    for reading in item.readings:
        exp = expected(reading)
        d = edit_distance(exp, act)
        if best is None or d < best[0]:
            best = (d, len(exp), render(exp))
    assert best is not None
    split = item.set == "words" and len(ipa.split()) > 1
    return Result(item.id, item.set, item.text, item.tags, best[2], ipa, x, best[0], best[1], split)


def run(engine: Engine, items: list[Item], workers: int = 4) -> list[Result]:
    outputs = engine.read_all([i.text for i in items], workers=workers)
    return [score_item(item, ipa, x) for item, (ipa, x) in zip(items, outputs, strict=True)]


def summarize(results: list[Result]) -> dict:
    def block(rs: list[Result]) -> dict:
        n = len(rs)
        edits = sum(r.edits for r in rs)
        length = sum(r.length for r in rs)
        return {
            "items": n,
            "correct": sum(r.correct for r in rs),
            "accuracy": round(100 * sum(r.correct for r in rs) / n, 1) if n else None,
            "phoneme_error_rate": round(100 * edits / length, 2) if length else None,
        }

    by_set = {s: block([r for r in results if r.set == s]) for s in SETS}
    tags: dict[str, list[Result]] = defaultdict(list)
    for r in results:
        if r.set == "words":
            for t in r.tags:
                tags[t].append(r)
    return {
        "overall": block(results),
        "by_set": by_set,
        "words_by_tag": {t: block(rs) for t, rs in sorted(tags.items())},
    }


def as_records(results: list[Result]) -> list[dict]:
    return [asdict(r) | {"correct": r.correct} for r in results]
