from pathlib import Path
import json

PNG = bytes.fromhex("89504e470d0a1a0a") + b"\x00seed png\n"
JPEG = bytes.fromhex("ffd8ffe000104a4649460001") + b"seed jpeg\n"


def write_sidecar(path: Path, rights: str, state: str) -> None:
    path.write_text(
        f'<x:xmpmeta xmlns:x="adobe:ns:meta/"><rights>{rights}</rights>'
        f"<workflow_state>{state}</workflow_state></x:xmpmeta>\n",
        encoding="utf-8",
    )


root = Path("/app/input")
media = root / "media"
(media / "camera-a").mkdir(parents=True, exist_ok=True)
(media / "staging").mkdir(parents=True, exist_ok=True)

(media / "camera-a" / "aurora.png").write_bytes(PNG)
write_sidecar(media / "camera-a" / "aurora.xmp", "research-ok", "ingest")

(media / "camera-a" / "borealis.bin").write_text("not really a jpeg\n", encoding="utf-8")
write_sidecar(media / "camera-a" / "borealis.xmp", "research-ok", "ingest")

(media / "camera-a" / "calm.png").write_bytes(PNG)
write_sidecar(media / "camera-a" / "calm.xmp", "research-ok", "archive")

(media / "staging" / "delta.png").write_bytes(PNG)
write_sidecar(media / "staging" / "delta.xmp", "private", "review")

(media / "staging" / "ember.jpg").write_bytes(JPEG)
write_sidecar(media / "staging" / "ember.xmp", "research-ok", "reject")

workflow = {
    "labels": {
        "ingest": ["usable"],
        "triage": ["usable"],
        "review": ["usable"],
        "archive": ["usable"],
        "reject": ["blocked"],
    },
    "edges": [
        ["ingest", "triage"],
        ["triage", "review"],
        ["review", "archive"],
        ["archive", "review"],
    ],
    "manual_edges": [],
    "justice": [],
}
(root / "workflow.json").write_text(json.dumps(workflow, indent=2), encoding="utf-8")
