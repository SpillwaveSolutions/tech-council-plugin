# Scoring method (all rubrics)

Source: the prd-forge grading method, with the finding format from the KPMG design-doc council.

## Score

- Score each dimension 0, 2, or 4 against its anchors. Use 1 or 3 when the evidence sits between two anchors.
- `score = round(100 * sum(dimension scores) / (4 * number of dimensions))`. The script computes this value. Do not compute it yourself.
- Use the dimension `id` from the rubric in the json block.

## Blocking defects

A blocking defect is not a point loss. An item with a score of 95 and one blocking defect does not pass.
Report each blocking defect as a finding with severity `blocker`. Each rubric lists its blocking defects.
Raise a blocker only for a defect from that list, or for a defect that makes the item fail its stated goal.

## Verdict

| Result | Verdict |
| --- | --- |
| Score 70 or more and zero blockers | `pass` |
| Score 50 to 69, or any blocker with a score of 50 or more | `revise` |
| Score under 50 | `fail` |

## Findings

- Each finding has a severity (`blocker`, `high`, `medium`, or `low`), a location, evidence, and a recommendation.
- The evidence is a quote from the item, or a file and line. A finding with no evidence is not a finding. Drop it.
- The recommendation names the place and the change. "Improve clarity" is not a recommendation.
- Put each check that you could not do in `not_verified`. Do not guess.
