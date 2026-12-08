"""PPO rollout post-processing utilities."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np


def _segment_bounds(
    terminated: np.ndarray,
    truncated: np.ndarray,
) -> list[tuple[int, int]]:
    bounds: list[tuple[int, int]] = []
    start = 0
    for step, (term, trunc) in enumerate(zip(terminated, truncated, strict=True)):
        if term or trunc:
            bounds.append((start, step + 1))
            start = step + 1
    if start < terminated.shape[0]:
        bounds.append((start, terminated.shape[0]))
    return bounds


def _gae_segment_sb3(
    rewards: np.ndarray,
    values: np.ndarray,
    terminated: np.ndarray,
    truncated: np.ndarray,
    gamma: float,
    lam: float,
) -> np.ndarray:
    """GAE for one segment using per-episode RolloutBuffer masking."""
    advantages = np.zeros(rewards.shape[0], dtype=np.float64)
    gae = 0.0
    for step in reversed(range(rewards.shape[0])):
        value_continuation = 0.0 if terminated[step] else 1.0
        segment_end = bool(terminated[step] or truncated[step])
        gae_continuation = 0.0 if segment_end else 1.0
        delta = (
            rewards[step]
            + gamma * values[step + 1] * value_continuation
            - values[step]
        )
        gae = delta + gamma * lam * gae_continuation * gae
        advantages[step] = gae
    return advantages


def _rollout_buffer_replay(
    rewards: np.ndarray,
    values: np.ndarray,
    terminated: np.ndarray,
    truncated: np.ndarray,
    gamma: float,
    lam: float,
) -> np.ndarray:
    """Legacy per-segment RolloutBuffer replay (online collection path)."""
    rewards = np.asarray(rewards, dtype=np.float64)
    values = np.asarray(values, dtype=np.float64)
    terminated = np.asarray(terminated, dtype=bool)
    truncated = np.asarray(truncated, dtype=bool)

    advantages = np.zeros(rewards.shape[0], dtype=np.float64)
    for start, end in _segment_bounds(terminated, truncated):
        segment_advantages = _gae_segment_sb3(
            rewards[start:end],
            values[start : end + 1],
            terminated[start:end],
            truncated[start:end],
            gamma,
            lam,
        )
        advantages[start:end] = segment_advantages
    return advantages


def compute_gae(
    rewards: np.ndarray,
    values: np.ndarray,
    terminated: np.ndarray,
    truncated: np.ndarray,
    gamma: float,
    lam: float,
) -> np.ndarray:
    """Compute GAE advantages for one trajectory."""
    rewards = np.asarray(rewards, dtype=np.float64)
    values = np.asarray(values, dtype=np.float64)
    terminated = np.asarray(terminated, dtype=bool)
    truncated = np.asarray(truncated, dtype=bool)

    if rewards.ndim != 1:
        raise ValueError("rewards must be 1-D")
    if values.shape != (rewards.shape[0] + 1,):
        raise ValueError("values must have length len(rewards) + 1")
    if terminated.shape != rewards.shape or truncated.shape != rewards.shape:
        raise ValueError("terminated and truncated must match rewards length")

    # Concatenated multi-segment exports: boundary masking follows RolloutBuffer conventions.
    advantages = np.zeros(rewards.shape[0], dtype=np.float64)
    gae = 0.0
    for step in reversed(range(rewards.shape[0])):
        bootstrap = 0.0 if terminated[step] else 1.0
        boundary_cut = bool(terminated[step] or truncated[step])
        carry_mask = 0.0 if boundary_cut else 1.0
        delta = (
            rewards[step]
            + gamma * values[step + 1] * bootstrap
            - values[step]
        )
        gae = delta + gamma * lam * carry_mask * gae
        advantages[step] = gae
    return advantages


def load_shard(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def shard_arrays(
    shard: dict[str, Any],
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    rewards = np.asarray(shard["rewards"], dtype=np.float64)
    values = np.asarray(shard["values"], dtype=np.float64)
    terminated = np.asarray(shard["terminated"], dtype=bool)
    truncated = np.asarray(shard["truncated"], dtype=bool)
    return rewards, values, terminated, truncated
