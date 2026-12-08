#!/usr/bin/env python3
"""Quick replay smoke check on visible rollout shards."""

from __future__ import annotations

import math
from pathlib import Path

from ppo_ops import compute_gae, load_shard, shard_arrays

GAMMA = 0.99
LAM = 0.95
ROLLOUT_DIR = Path("/app/rollouts")


def main() -> None:
    for shard_path in sorted(ROLLOUT_DIR.glob("rollout_*.json")):
        shard = load_shard(shard_path)
        rewards, values, terminated, truncated = shard_arrays(shard)
        advantages = compute_gae(rewards, values, terminated, truncated, GAMMA, LAM)
        mean_adv = float(advantages.mean())
        if not math.isfinite(mean_adv):
            print(f"FAIL {shard_path.name}: non-finite mean advantage")
            return
    print("OK")


if __name__ == "__main__":
    main()
