---
name: council
description: >
  Run a tech council review: Codex, Grok Build, and an Opus judge grade one item
  read-only against a rubric for its type, an Opus consolidator combines the
  reviews into one graded review, and with --apply a reviser fixes the item and
  the judges grade it again, up to 3 rounds. Works on plans, pull requests,
  diffs, code bases, articles, chapters, documents, and slides. Use when asked
  to "run the council", "tech council", "get a second opinion", "have grok and
  codex review this", "grade this plan / PR / article", or "review and fix this
  until it passes". Command: /council <target> [options]
---

# council

Grade one item with independent read-only judges from different vendors. Combine their reviews into one. Optionally fix the item and grade it again.

## Script path

- Claude Code and Grok Build: `"${CLAUDE_PLUGIN_ROOT}/scripts/council"`.
- Codex, Cursor, and OpenCode: `scripts/council` in the plugin directory (the parent of this skill's `skills/` folder).

Below, `council` means that path. Run it from the project that holds the item. It writes runs to `.council/runs/<run-id>/` in the project root. Add `.council/` to the project's `.gitignore` if it is not there.

## Arguments

| Argument | Meaning |
| --- | --- |
| `<target>` | A file, a folder (code base), a PR number or URL, or `base...head` (a change). |
| `--type T` | Force the rubric: `plan`, `pr`, `change`, `codebase`, `article`, `chapter`, `document`, `slides`, or `generic`. |
| `--seats a,b` | Seats for this run. Default: `codex,grok,claude`. Optional: `agy`, `opencode`, `cursor-agent`, `gemini`, `qwen`, `pi`. |
| `--model seat=id` | Model for one seat. Repeat it for more seats. |
| `--effort e` | Reasoning effort for the seats. Default `high`. |
| `--apply` | After the review, revise the item with the reviser. |
| `--iterate N` | With `--apply`, run up to N rounds in total. N is 3 or less. Default 3. Pass it to the script as `council packet --max-rounds N`. |
| `--context "..."` | One line for the judges, for example the goal of the item. |
| `--trust-project` | Allow the optional seats, which load config from the project. Use it only when the user says the checkout is trusted. |

## Rules

1. **Only the writer edits.** The judges and the consolidator are read-only. They review and report. Only the reviser (the writer) edits the item, and only when the user asked for `--apply`. You, the coordinator, save the review files and direct the writer.
2. **Read-only judges.** Every seat runs with its CLI's read-only switch. The script adds it. Never remove it, and never add a bypass flag (`--always-approve`, `--force`, `--yolo`, `danger-full-access`, `--dangerously-skip-permissions`).
3. **Independent judges.** Give each judge only the packet path. Do not tell a judge your opinion, your score, or another seat's answer.
4. **Untrusted checkouts.** Never add `--trust-project` on your own. A PR from someone else can ship config that runs code in a seat CLI.
5. **Subscriptions only.** The script skips a seat when an API key variable is set (for example `ANTHROPIC_API_KEY`). Pass `--allow-api-key` only when the user says so in this session.
6. **Verify before you trust.** The consolidator keeps a finding only if it can quote the item. A majority cannot clear a blocker that has evidence.
7. **No outward action.** The council never commits, pushes, comments on a PR, merges, or publishes. The user does those things.
8. **Say what is missing.** If a seat fails or is skipped, name it in the report. Do not call it a full council.

## Steps

1. Run `council doctor` the first time in a session. It lists the installed seats and their models. It never sends a prompt.
2. Start the run:

   ```bash
   council packet <target> [--type T] [--context "..."] [--seats ...] [--model seat=id] [--max-rounds N]
   ```

   Pass `--max-rounds N` when the user gave `--iterate N`. Without `--apply`, pass `--max-rounds 1`. It prints the run id, the round, the packet path, the seats folder, the pinned revision, `native_seats`, and `max_rounds`.
3. Run the judges at the same time, in one message:
   - The external seats:

     ```bash
     council run <run-id> [--seats ...] [--model seat=id] [--effort e]
     ```

     It runs the external seats in parallel and prints a status for each one: `ok`, `unstructured`, `failed`, `skipped`, or `native`. A run can take several minutes. Use a Bash timeout of 600000 ms, or run it in the background and wait for it to finish.
   - The Opus judge, when `native_seats` contains `claude` (Claude Code only): start the `council-judge` subagent. The whole brief is: "Read the packet at `<packet path>` and follow it exactly." When it returns, write its final message, unchanged, to `<seats folder>/claude.review.md`. Never name a review file `claude.md`: on macOS that is `CLAUDE.md`, which Claude Code loads as instructions.
   - On other hosts, `council run` runs the `claude` seat through the `claude` CLI in plan mode.
4. Consolidate:

   ```bash
   council consolidate <run-id>
   ```

   It writes the consolidation prompt and prints its path and a table of the seat scores.
   - Claude Code: start the `council-consolidator` subagent. The whole brief is: "Read `<prompt path>` and follow it exactly." It is read-only and returns the review. Write its final message, unchanged, to `<round folder>/consolidated.md`, then run `council consolidate <run-id> --save <round folder>/consolidated.md`. The script saves `review.md` and `review.json`.
   - Other hosts: run `council consolidate <run-id> --via claude`. The script runs the consolidation through the read-only `claude` CLI and saves both files. Use `--via codex` or `--via grok` when the user picked that model for the consolidator.
5. Grade the round:

   ```bash
   council verdict <run-id>
   ```

   It checks `review.json`, computes the score from the dimension scores, and prints the verdict, the blockers, the change from the last round, and `stop` with `stop_reason`. If `errors` is not empty, send the errors back to the consolidator once and run `verdict` again.
6. Without `--apply`, stop here and report.
7. With `--apply`, while `stop` is `false`:
   1. For a PR, check the checkout before anyone edits. `git rev-parse HEAD` must equal `pr.headRefOid` in the run's `meta.json`, and `git status --porcelain` must show no changes. If either check fails, stop and tell the user. Do not switch branches yourself.
   2. Revise. You coordinate, and the writer edits. On Claude Code, start the `council-reviser` subagent with the paths of `review.md`, `review.json`, and the original item (from the run's `meta.json` `target`). On other hosts, make the same edits yourself under the same rules as the reviser (`agents/council-reviser.md`).
   3. Write the next round: `council packet --run <run-id>`. It refuses when the run is at its round limit.
   4. Repeat steps 3 to 5 for the new round.
8. Report.

## Report

Lead with the result. Keep it short.

1. The final verdict, the score, and the blockers, for example "revise, 64/100, 1 blocker".
2. With `--apply`: the score for each round, and the stop reason.
3. The blocking findings, each with its location and the seats that raised it.
4. The disagreements between seats, and how the consolidator decided each one.
5. The seats that failed or were skipped, and why.
6. The paths of the final `review.md` and the run folder.

Do not paste the seat reviews. Link the files.

## Models

`council config` prints the resolved models. Defaults are in `config/defaults.json`:

| Role or seat | Default |
| --- | --- |
| Opus judge, consolidator, and reviser on Claude Code | `claude-opus-5-5` (the agents use the `opus` alias) |
| `codex` seat | `gpt-6.2-sol` |
| `grok` seat | `grok-4.7` |
| `agy` seat (Antigravity) | `gemini-4-neon-high` |
| Other seats | The CLI's own default |

Change a model with `--model seat=id`, with `COUNCIL_MODEL_<SEAT>` (for example `COUNCIL_MODEL_CODEX`), with the host plugin option of the same name, or with `.council.json` in the project root. Host role models use `COUNCIL_ROLE_MODEL_<HOST>`.

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| A seat is `failed` with "only a progress line" | The CLI stopped before it answered. Grok in plan mode can read only files inside `--cwd`. The packet is in the project root, so check the item paths in the packet. |
| A seat is `failed`, and `<seat>.log` says `permission required` | The seat called a tool that needs approval, and a headless run cannot ask. The script removes the shell and MCP tools from `grok`. Report the tool name so the adapter can remove it. |
| A seat is `skipped` with an API key message | Unset the variable for this run, or ask the user for `--allow-api-key`. |
| `opencode` is `skipped` | Run `council doctor` and copy the `council-reviewer` agent as it says. |
| An optional seat is `skipped` with a trust message | `agy`, `cursor-agent`, `opencode`, `gemini`, `qwen`, and `pi` load config from the project, which can run code. Pass `--trust-project` only when the user says the checkout is trusted. |
| A seat is `unstructured` | The review has no json block. The consolidator still reads the text. |
| Every seat failed | Report that the council could not run. Do not skip the review in silence. |
