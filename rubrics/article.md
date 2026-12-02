# Rubric: article

Source: the article-review Medium rubric (deterministic checks first, an accuracy gate, quoted evidence). This version scores 0, 2, or 4 to match the shared method.

Quote one line, with its line number, as the evidence for each dimension.

## Accuracy gate

List every number, percentage, date, version, benchmark, quote, and named claim. Mark each one TRACED, UNTRACED, or CONFLICT against the source that the article cites. Never use memory. An UNTRACED or CONFLICT item is a `high` finding. A CONFLICT on a claim that the article depends on is a blocker.

| id | Dimension | 0 | 2 | 4 |
| --- | --- | --- | --- | --- |
| `title` | Title and subtitle | Clickbait, misleading, or too vague to tell what the story is. | Accurate but generic, or it promises slightly more than the body gives. | Specific and accurate. It says what the reader gets. |
| `promise` | Opening and promise | The body does not deliver the title's promise. | The promise comes late, or the body delivers only part of it. | The first paragraph states the problem and the claim. The body delivers exactly that. |
| `insight` | First-hand, non-derivative insight | A rehash of material that is easy to find. | Some first-hand experience, mostly a summary. | First-hand build, test, or field results drive the story. |
| `depth` | Depth and value | Little that a reader would keep. | Correct but shallow. | A reader can use a pattern or a decision from it at work. It gives trade-offs and limits. |
| `structure` | Scannability and length | Hard to scan, or much longer or shorter than the content supports. | Mostly scannable, with one wall of text or one padded section. | Meaningful headings, short paragraphs, lists for parallel items. Each section earns its length. |
| `code_figures` | Code and figures (score 4 if the article needs neither) | Code is a screenshot or wrong. Figures mislead. | One weak code block or one decorative figure. | Code is in blocks, introduced, and explained. Each figure carries information that the text does not. |
| `cta` | Call to action and respect for the reader | Missing where the article needs one, or the story reads as a sales pitch. | Generic, too early, or several calls compete. | One call to action, after the value, tied to the story's problem. |

## Blocking defects

1. A CONFLICT on a claim that the article depends on.
2. The title or the framing is misleading.
3. The main purpose of the story is to sell or to collect sign-ups.
