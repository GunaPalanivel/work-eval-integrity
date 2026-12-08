# Acceptance screen

A task enters this dataset only when every check below is green. The order matches the live review pipeline used while the tasks were written. A later check is not used to redesign a task while an earlier one is still red.

## Checks

| Stage | Who | Pass means |
| --- | --- | --- |
| Static structure | Script | Required files exist, paths in the instruction are absolute, and the canary comment is present. |
| Oracle | Harbor | The reference solution in `solution/` scores reward `1`. |
| Nop | Harbor | Doing nothing scores reward below `1`. |
| Specification | Rubric judge | Every criterion is pass or not applicable. The instruction states the rule. The time budget stays in `task.toml`, not in the prompt. |
| Duplicate screen | Corpus compare | The task is not a copy of a public Terminal-Bench task. |
| Environment | Harbor build | The image builds and the verifier runs. |
| Soundness | Reviewer | The verifier cannot be satisfied by a shortcut, and the instruction does not grade a rule it never stated. |
| Trajectory judge | Separate model from the solver | A failure is labeled as the agent's or as a fault in the task. A failure blamed on the task does not count. |
| Difficulty | Solver named in task metadata | `pass@2` has at least one valid failure. `pass@5` has at least three failures, and at least one of those is a good valid fail (`approach_validity != FAIL`). Soft timeouts may fill the count and may not anchor it. Two successes out of two do not enter. A score made only of timeouts or errors is unfair. |
| Gate | Aggregate | Green only when the required stages above are green. |

## What this page is not

This page is the admission rule for the set. It is not a substitute for re-running the oracle and the nop on a fresh checkout. From this repository root:

```bash
harbor run -p tasks/<slug> -a oracle
harbor run -p tasks/<slug> -a nop
```

Oracle must report reward `1`. Nop must report reward below `1`.
