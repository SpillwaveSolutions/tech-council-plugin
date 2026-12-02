# Rubric: change (a diff between two revisions)

Source: the reviewer packet of the Review Council coordinator, and the review areas of the pr-reviewer skill.

Review the diff between the pinned revisions. Read the surrounding code when the diff alone does not show the behavior. If the requester gave a goal, review the change against it.

| id | Dimension | 0 | 2 | 4 |
| --- | --- | --- | --- | --- |
| `correctness` | Correctness | The change has a bug that breaks a stated behavior or a caller. | The main path is correct. An edge case or an error path is wrong. | The change is correct on the main path, the edge cases, and the error paths. |
| `acceptance` | Meets its goal | The change does not do what its goal or commit messages say. | It does most of what it says. One part is partial. | It does what it says, and the diff shows where. |
| `tests` | Tests | Changed logic has no test, or a test asserts nothing useful. | Tests cover the main path only. | Tests cover the main path and the risky cases, and would fail if the logic broke. |
| `security` | Security and data safety | The change adds an injection, a secret, an auth bypass, or a path to data loss. | No defect, but one input at a trust boundary is not validated. | Inputs at trust boundaries are validated. Secrets and data are safe. |
| `design` | Design and fit | The change duplicates code that exists, or adds an abstraction with no need. | The change fits, with some needless code or one unclear name. | The change is the smallest change that works, and it follows the code base's patterns. |
| `readability` | Readability | A reader cannot follow the change without the author. | Readable, with one confusing part. | Clear names, small functions, and comments only where the reason is not obvious. |
| `focus` | Focus | The change mixes unrelated work. | Mostly focused, with one unrelated edit. | One purpose, and every edit serves it. |

## Blocking defects

1. A bug that breaks a stated behavior or an existing caller.
2. A security defect, a committed secret, or a path to data loss.
3. The change does not do what its goal says.
4. Changed logic with no test where the code base has tests.
