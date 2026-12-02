# Rubric: code base

Source: new. The weights of the skill_grader grades (correctness, completeness, quality, testing, docs, process) seeded the dimensions. Each dimension here has equal weight.

Sample widely before you score: the entry points, the core modules, the tests, the build and CI files, and the README. Name the files that you read in your evidence.

| id | Dimension | 0 | 2 | 4 |
| --- | --- | --- | --- | --- |
| `correctness` | Correctness | You find a bug on a main path. | The main paths work. You find bugs on edge or error paths. | You find no bug on the paths that you read, and errors are handled where data can be lost. |
| `architecture` | Structure | Modules have no clear boundaries. Changes must touch many unrelated files. | The structure is clear in most places, with one tangled area. | Each module has one job. Dependencies point one way. |
| `simplicity` | Simplicity | Large dead code, duplicate implementations, or abstractions with one user. | Some duplication or needless layers. | The code is the smallest that does the job. It reuses the standard library and existing helpers. |
| `tests` | Tests | No tests, or tests that do not run. | Tests exist for the core, with large gaps. | Tests cover the core logic and the risky paths, and they run in CI. |
| `security` | Security | A committed secret, an injection, or an auth gap. | No defect found, but input validation is uneven at trust boundaries. | Secrets come from the environment. Inputs at trust boundaries are validated. |
| `operability` | Build, run, and operate | You cannot find how to build or run it. | It builds and runs, but setup needs knowledge that the docs do not give. | One documented command builds and tests it. Errors and logs tell an operator what failed. |
| `docs` | Documentation | No README, or a README that is wrong. | A README that covers setup but not the design or the limits. | The README and the docs match the code and say how to change it safely. |

## Blocking defects

1. A committed secret or credential.
2. A security defect that an outside user can reach.
3. A bug on a main path that loses or corrupts data.
4. The project does not build or its tests do not run, by its own documented commands.
