# Rubric: pull request

Source: the reviewer packet of the Review Council coordinator, and the review areas of the pr-reviewer skill.

Review the diff at the pinned head and base. Read the surrounding code when the diff alone does not show the behavior. Check the PR body for acceptance criteria and review against them.

| id | Dimension | 0 | 2 | 4 |
| --- | --- | --- | --- | --- |
| `correctness` | Correctness | The change has a bug that breaks a stated behavior or a caller. | The main path is correct. An edge case or an error path is wrong. | The change is correct on the main path, the edge cases, and the error paths. |
| `acceptance` | Meets the acceptance criteria | A criterion is not met, or the PR states no criteria and the intent is unclear. | Most criteria are met. One is partial. | Each criterion is met, and the diff shows where. |
| `tests` | Tests | Changed logic has no test, or a test asserts nothing useful. | Tests cover the main path only. | Tests cover the main path and the risky cases, and would fail if the logic broke. |
| `security` | Security and data safety | The change adds an injection, a secret, an auth bypass, or a path to data loss. | No defect, but one input at a trust boundary is not validated. | Inputs at trust boundaries are validated. Secrets and data are safe. |
| `design` | Design and fit | The change duplicates code that exists, or adds an abstraction with no need. | The change fits, with some needless code or one unclear name. | The change is the smallest change that works, and it follows the code base's patterns. |
| `readability` | Readability | A reader cannot follow the change without the author. | Readable, with one confusing part. | Clear names, small functions, and comments only where the reason is not obvious. |
| `pr_quality` | PR quality | The PR mixes unrelated changes, or its body does not say what changed. | Focused, with a thin description. | One purpose, a clear description, and the scope matches the ticket. |

## Blocking defects

1. A bug that breaks a stated behavior or an existing caller.
2. A security defect, a committed secret, or a path to data loss.
3. An acceptance criterion that is not met.
4. Changed logic with no test where the code base has tests.
