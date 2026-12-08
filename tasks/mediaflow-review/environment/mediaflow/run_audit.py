from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from mediaflow.catalog import build_report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="/app/input")
    parser.add_argument("--output", default="/app/output/review_manifest.json")
    args = parser.parse_args()

    report = build_report(Path(args.input))
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
