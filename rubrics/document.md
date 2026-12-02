# Rubric: document (design doc, PRD, spec, ADR, guide, report)

Source: the prd-forge grading anchors and the KPMG design-doc review format (numbered findings with issue, evidence, and recommendation).

| id | Dimension | 0 | 2 | 4 |
| --- | --- | --- | --- | --- |
| `purpose` | Purpose and audience | The reader cannot tell what the document is for or who must act on it. | The purpose is clear. The audience or the decision is vague. | The first section states the purpose, the audience, and the decision or action. |
| `accuracy` | Accuracy | A claim conflicts with the code, the data, or another source that the document cites. | Claims are plausible, but some are not traced to a source. | Each claim that matters is traced to code, data, or a cited source. |
| `completeness` | Completeness | A section that this kind of document needs is missing (for a design doc: alternatives, risks, or interfaces). | All sections exist. One is thin. | Each section that the reader needs is present and complete. |
| `buildability` | Can a reader act on it | A team could not build, decide, or act from it without the author. | A team could act, but would have to guess at one point. | A team can act from it alone. Open questions are listed with an owner. |
| `consistency` | Internal consistency | Two parts contradict each other. | Terms drift, or one number differs between sections. | One name for each thing, and the parts agree. |
| `clarity` | Clarity | Hard to read: long sentences, undefined terms, passive voice that hides the actor. | Clear in most places, with one dense section. | Short sentences, defined terms, active voice, and diagrams where they help. |

## Blocking defects

1. A false claim that a decision depends on.
2. Two sections that contradict each other on a requirement or an interface.
3. A missing section that the reader must have to act (for example, no interface in an API design).
