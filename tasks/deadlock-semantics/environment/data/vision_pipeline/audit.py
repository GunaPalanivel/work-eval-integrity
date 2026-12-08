"""Visible diagnostics for replay and derived liveness state."""

import json
import os
from pathlib import Path

from .detector import load_pgm
from .runtime import Event, replay

FIXTURES = Path(os.environ.get("VISION_FIXTURES", "/app/fixtures"))


def _event_trace() -> list[Event]:
    # Smoke-only happy path: one pad, one bright frame, no blank/leak/EOS/PART.
    return [
        Event("add", "north"),
        Event("frame", "north", load_pgm(FIXTURES / "object.pgm", "north", 0)),
        Event("tick"),
    ]


def main() -> None:
    events = _event_trace()
    report = replay(events, queue_capacity=2, leaky=True, max_misses=1)
    diagnostic = {
        "replay": {
            "batches": len(report.batches),
            "blocked": len(report.blocked),
            "dropped": len(report.dropped),
            "completed": report.completed,
        }
    }
    print(json.dumps(diagnostic, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
