"""Score saved engine output again after a change to the rules or the test list.

Usage: python tools/rescore.py results/*.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from kannada_speech_check.score import as_records, load_items, score_item, summarize  # noqa: E402


def main(paths: list[str]) -> None:
    items = {(i.set, i.id): i for i in load_items()}
    for path in paths:
        report = json.loads(Path(path).read_text(encoding="utf-8"))
        saved = {(r["set"], r["id"]): r for r in report["items"]}
        missing = [k for k in items if k not in saved]
        if missing:
            raise SystemExit(f"{path}: no saved output for {len(missing)} items, run it again")
        results = [
            score_item(item, saved[key]["actual_ipa"], saved[key]["actual_x"]) for key, item in items.items()
        ]
        report["summary"] = summarize(results)
        report["items"] = as_records(results)
        Path(path).write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        o = report["summary"]["overall"]
        print(f"{path}: {o['correct']}/{o['items']} correct, PER {o['phoneme_error_rate']}%")


if __name__ == "__main__":
    main(sys.argv[1:])
