"""kannada-speech-check: score a speech engine's Kannada against the expected phonemes."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .engine import Engine
from .expected import expected, render
from .score import as_records, load_items, run, summarize


def _cmd_expect(args: argparse.Namespace) -> int:
    for text in args.text:
        print(f"{text}\t{render(expected(text))}")
    return 0


def _cmd_run(args: argparse.Namespace) -> int:
    engine = Engine.from_env(args.espeak, args.data_path)
    items = load_items()
    if args.set:
        items = [i for i in items if i.set in args.set]
    results = run(engine, items, workers=args.workers)
    version = engine.version()
    report = {
        "engine": version,
        "label": args.label,
        "summary": summarize(results),
        "items": as_records(results),
    }
    if args.out:
        Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    s = report["summary"]
    print(f"engine: {version}")
    for name, block in [("overall", s["overall"]), *s["by_set"].items()]:
        if not block["items"]:
            continue
        print(
            f"{name:10} {block['correct']:4}/{block['items']:<4} correct {block['accuracy']:5}%"
            f"  PER {block['phoneme_error_rate']}%"
        )
    if args.failures:
        for r in results:
            if not r.correct:
                print(f"  {r.set[:4]} {r.text}\texp {r.expected}\tgot {r.actual_ipa}\t[{r.actual_x}]")
    return 0


def _cmd_compare(args: argparse.Namespace) -> int:
    before = json.loads(Path(args.before).read_text(encoding="utf-8"))
    after = json.loads(Path(args.after).read_text(encoding="utf-8"))
    sb, sa = before["summary"], after["summary"]
    print("| Set | Items | Before: correct | After: correct | Before: PER | After: PER |")
    print("|---|---|---|---|---|---|")
    rows = [("All", sb["overall"], sa["overall"])]
    rows += [(k, sb["by_set"][k], sa["by_set"][k]) for k in sb["by_set"]]
    for name, b, a in rows:
        print(
            f"| {name} | {b['items']} | {b['accuracy']}% | {a['accuracy']}% "
            f"| {b['phoneme_error_rate']}% | {a['phoneme_error_rate']}% |"
        )
    print()
    print("| Word feature | Words | Before | After |")
    print("|---|---|---|---|")
    for tag, b in sb["words_by_tag"].items():
        a = sa["words_by_tag"].get(tag)
        if a and (b["accuracy"] != a["accuracy"] or args.all_tags):
            print(f"| {tag} | {b['items']} | {b['accuracy']}% | {a['accuracy']}% |")
    bi = {(r["set"], r["id"]): r for r in before["items"]}
    worse = [r for r in after["items"] if bi.get((r["set"], r["id"]), {}).get("correct") and not r["correct"]]
    if worse:
        print(f"\n{len(worse)} items got worse:")
        for r in worse:
            print(f"  {r['text']}\texp {r['expected']}\tgot {r['actual_ipa']}")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="kannada-speech-check", description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    e = sub.add_parser("expect", help="print the expected phonemes of Kannada text")
    e.add_argument("text", nargs="+")
    e.set_defaults(func=_cmd_expect)

    r = sub.add_parser("run", help="score espeak-ng on the test list")
    r.add_argument("--espeak", help="espeak-ng binary (default: $ESPEAK_NG or PATH)")
    r.add_argument("--data-path", help="ESPEAK_DATA_PATH for a local build")
    r.add_argument("--set", action="append", choices=["words", "sentences", "numbers"])
    r.add_argument("--label", default="")
    r.add_argument("--out", help="write the full report as JSON")
    r.add_argument("--failures", action="store_true", help="list every item that does not match")
    r.add_argument("--workers", type=int, default=4)
    r.set_defaults(func=_cmd_run)

    c = sub.add_parser("compare", help="before and after tables from two JSON reports")
    c.add_argument("before")
    c.add_argument("after")
    c.add_argument("--all-tags", action="store_true")
    c.set_defaults(func=_cmd_compare)

    args = p.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
