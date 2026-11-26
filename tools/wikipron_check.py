"""Score espeak-ng against WikiPron's Kannada transcriptions from Wiktionary.

Usage: python tools/wikipron_check.py WIKIPRON.tsv --espeak BIN [--data-path DIR] [--label L]

Get the file from https://github.com/CUNY-CL/wikipron at commit 1b6fce9 (data/scrape/tsv/kan_knda_broad.tsv,
CC BY-SA, from Wiktionary). It is not copied into this repository. Also reports how
often the rules in rules/orthography.toml agree with WikiPron.
"""

from __future__ import annotations

import argparse
import contextlib
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from kannada_speech_check.engine import Engine  # noqa: E402
from kannada_speech_check.expected import Segment, expected  # noqa: E402
from kannada_speech_check.ipa import tokens  # noqa: E402
from kannada_speech_check.score import edit_distance  # noqa: E402


def wikipron_tokens(phones: str) -> list[str]:
    """WikiPron writes a long consonant as the phone twice; use the length mark instead."""
    out: list[str] = []
    for p in phones.split():
        if out and p == out[-1]:
            out[-1] = p + "ː"
        elif out and p in (out[-1] + "ʰ", out[-1] + "ʱ"):
            out[-1] = out[-1] + "ːʰ"
        else:
            out.append(p)
    return tokens(" ".join(out).replace(" ", ""))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("tsv")
    ap.add_argument("--espeak", required=True)
    ap.add_argument("--data-path")
    ap.add_argument("--label", default="")
    args = ap.parse_args()
    lines = Path(args.tsv).read_text(encoding="utf-8").splitlines()
    rows = [line.split("\t") for line in lines if line]
    engine = Engine(args.espeak, args.data_path)
    with ThreadPoolExecutor(max_workers=3) as pool:
        ipas = list(pool.map(lambda r: engine.ipa(r[0]), rows))
    engine_ok = rules_ok = n = 0
    for (word, phones), ipa in zip(rows, ipas, strict=True):
        ref = [Segment((t,)) for t in wikipron_tokens(phones)]
        n += 1
        engine_ok += edit_distance(ref, tokens(ipa)) == 0 and len(ipa.split()) == 1
        with contextlib.suppress(ValueError):
            rules_ok += edit_distance(expected(word), wikipron_tokens(phones)) == 0
    print(
        f"{args.label}: engine matches WikiPron on {engine_ok}/{n} words ({100 * engine_ok / n:.1f}%); "
        f"rules match on {rules_ok}/{n} ({100 * rules_ok / n:.1f}%)"
    )


if __name__ == "__main__":
    main()
