#!/usr/bin/env python3
"""Local smoke check for the shipped incident bundle."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from impact_reach import run_bundle

SMOKE_BUNDLE = Path("/app/data/smoke/incident_bundle.json")
SPEC_DIR = Path("/app/spec")


def main() -> int:
    with SMOKE_BUNDLE.open(encoding="utf-8") as handle:
        bundle = json.load(handle)
    result = run_bundle(bundle, SPEC_DIR)
    if not result["affected"]:
        print("SMOKE FAIL empty affected set", file=sys.stderr)
        return 1
    if result["root"] in result["affected"]:
        print("SMOKE FAIL root present in affected", file=sys.stderr)
        return 1
    print("SMOKE OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
