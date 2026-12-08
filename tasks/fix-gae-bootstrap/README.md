# fix-gae-bootstrap

Debug a silent GAE bootstrap bug in a PPO rollout post-processor. The shipped trainer zeros bootstrap on time-limit truncations because it collapses `terminated | truncated` into one done mask. Fix `/app/trainer/ppo_ops.py`, recompute advantages on visible rollout shards, and write `/app/gae_audit.json`.

## Environment

Python 3.13 image with numpy, pytest. Visible rollout shards live in `/app/rollouts/`. Hyperparams in `/app/config/ppo.yaml`.

## Verification

Five pytest checks: audit schema, visible shard metrics, global aggregates, hidden truncation stress shards via imported agent `compute_gae`, and exact boundary counts. Reference GAE lives only in `tests/reference_gae.py`.

## Local run

```bash
harbor run -p task --agent oracle
harbor run -p task --agent nop
```
