#!/usr/bin/env python3
"""CLI entrypoint for impact reach queries."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from impact_reach import run_bundle


def main() -> None:
    parser = argparse.ArgumentParser(description="Compute downstream blast radius.")
    parser.add_argument("bundle_path", type=Path, help="Path to incident bundle JSON")
    parser.add_argument("output_path", type=Path, help="Path to write affected.json")
    parser.add_argument(
        "--spec-dir",
        type=Path,
        default=Path("/app/spec"),
        help="Directory containing graph query contract files",
    )
    args = parser.parse_args()

    with args.bundle_path.open(encoding="utf-8") as handle:
        bundle = json.load(handle)

    result = run_bundle(bundle, args.spec_dir)
    args.output_path.parent.mkdir(parents=True, exist_ok=True)
    with args.output_path.open("w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
        handle.write("\n")


if __name__ == "__main__":
    main()
