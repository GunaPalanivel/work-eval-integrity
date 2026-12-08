#!/usr/bin/env python3
"""
Smoke test runner for reconciliation engine.
Iterates on visible smoke events in /app/data/events/.
"""

import subprocess
import json
import sys
from pathlib import Path


def run_smoke():
    # Dynamically locate paths whether inside Docker (/app/...) or local dev
    root_dir = Path("/app") if Path("/app/tools/reconciliation_engine.py").exists() else Path(__file__).resolve().parents[1]
    engine_path = root_dir / "tools" / "reconciliation_engine.py" if root_dir == Path("/app") else root_dir / "environment" / "tools" / "reconciliation_engine.py"
    events_dir = root_dir / "data" / "events" if root_dir == Path("/app") else root_dir / "environment" / "data" / "events"
    output_path = root_dir / "audit_snapshot.json" if root_dir == Path("/app") else Path("audit_snapshot.json").resolve()

    cmd = [
        sys.executable,
        str(engine_path),
        "--events-dir", str(events_dir),
        "--output-path", str(output_path)
    ]
    print(f"Running smoke command: {' '.join(cmd)}")
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"FAILED: Engine exited with code {res.returncode}")
        print("Stderr:", res.stderr)
        return False

    if not output_path.exists():
        print(f"FAILED: Output {output_path} does not exist")
        return False

    try:
        with open(output_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        print(f"FAILED: Could not parse {output_path}: {e}")
        return False

    required_keys = ["snapshot_metadata", "accounts", "journal_adjustments", "verification_history"]
    for k in required_keys:
        if k not in data:
            print(f"FAILED: Missing top-level key {k}")
            return False

    meta = data["snapshot_metadata"]
    print(f"Snapshot Metadata: {meta}")

    # Verify double-entry parity across smoke adjustments
    debits = sum(leg["amount"] for leg in data["journal_adjustments"] if leg.get("leg_type") == "DEBIT")
    credits = sum(leg["amount"] for leg in data["journal_adjustments"] if leg.get("leg_type") == "CREDIT")
    if round(debits, 2) != round(credits, 2):
        print(f"FAILED: Double-entry parity check failed! Total Debits={debits:.2f}, Total Credits={credits:.2f}")
        return False

    print("Smoke reconciliation passed successfully!")
    return True


if __name__ == "__main__":
    if not run_smoke():
        sys.exit(1)
    sys.exit(0)
