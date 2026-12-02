# Rubric: plan

Source: the planner-council critique axes, plus "refute the sharpest claim" from the field-ops council notes.

First, find the plan's sharpest claim: the assumption that the whole plan depends on. Try to refute it from the code or files it names.

| id | Dimension | 0 | 2 | 4 |
| --- | --- | --- | --- | --- |
| `goal` | Achieves the stated goal | The steps do not produce the goal, or the plan has no goal. | The steps produce most of the goal. One part is missing or vague. | Each part of the goal maps to a step, and the plan says how you know it is done. |
| `feasibility` | Feasibility | A key step cannot work as written (a wrong API, a missing file, a false assumption). | The steps can work, but one step depends on an assumption that the plan does not check. | Each step can work as written. The plan checks its risky assumptions against the code. |
| `completeness` | Missing steps and edge cases | A step that the work needs is absent (a migration, a config, a test, a rollout). | The main path is complete. Edge cases or failure paths are missing. | The plan covers the main path, the failure paths, and the edge cases that matter. |
| `risk` | Hidden risks | The plan ignores a risk that can lose data, break production, or leak a secret. | The plan names its risks but gives no mitigation for one of them. | The plan names each real risk and gives a mitigation or a rollback for it. |
| `scope` | Right size | The plan is much larger or much smaller than the goal needs. | Some steps are not needed, or one needed step is too thin. | Each step earns its place. The plan reuses what already exists. |
| `verification` | Verification | The plan has no way to test the result. | The plan tests part of the result. | The plan gives an end-to-end check that would fail if the work were wrong. |

## Blocking defects

1. The sharpest claim is false, and the plan depends on it.
2. A step can lose data, break production, or expose a secret, and the plan has no safeguard.
3. The plan cannot produce its stated goal.
