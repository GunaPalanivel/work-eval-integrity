import json
import subprocess
import sys
from pathlib import Path


APP = (
    Path(__file__).resolve().parent.parent
    if Path(__file__).resolve().parent.parent.exists()
    else Path("/app")
)
output = APP / "artifacts" / "fine_tune_report.json"
subprocess.run(
    [
        sys.executable,
        str(APP / "finetune" / "train.py"),
        "--data",
        str(APP / "data" / "train_public.jsonl"),
        "--output",
        str(output),
        "--block-size",
        "36",
    ],
    check=True,
)

report = json.loads(output.read_text(encoding="utf-8"))
required = {
    "schema",
    "num_examples",
    "num_packed_blocks",
    "block_size",
    "vocab_size",
    "tokens",
    "max_position_id",
    "packed_blocks",
    "attention",
    "loss_normalization",
    "checks",
}
missing = sorted(required - set(report))
if missing:
    raise SystemExit(f"missing report keys: {missing}")
if report["schema"] != "sft_v2_audit":
    raise SystemExit("wrong schema")
if not all(report["checks"].values()):
    raise SystemExit(f"report checks failed: {report['checks']}")
print("public smoke OK")
