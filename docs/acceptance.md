# Review protocol and evidence

The author reports that all twelve final source revisions passed the original hosted pipeline. The task packages are carried forward unchanged. The hosted pipeline and its full per-task run records are not accessible for rerun. The table describes the historical checks and their criteria; it is not a record of fresh results on this checkout.

## Original hosted checks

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
| Gate | Workflow aggregator | Green only when the stages required by that workflow pass. |

## Optional local checks

Without running an agent, a reader can check that the manifest parses, its task IDs match the package directories and `task.toml` files, and the required instructions, Dockerfiles, solutions, and verifiers are present. These checks cover packaging, not whether a task passes at runtime.

If Docker and the task dependencies are available, the [README](../README.md#optional-local-checks) shows how to run an oracle and no-op without a paid model. Report each result against the checked revision, with the exit status and reward. A missing reward, crash, or timeout is not a no-op pass. Neither static checks nor these controls reproduce the hosted review, judged trajectories, or difficulty trials.
