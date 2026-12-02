---
name: grok-cli
description: Shell out to xAI's Grok CLI (`grok`) from Claude for headless coding tasks. Use when asked to "launch grok", "run grok headless", "use the grok cli", "grok build", "delegate to grok", "run xai grok", "grok --model", "set grok's reasoning effort", "put grok in auto mode", or "get grok's perspective". Covers model selection, reasoning effort, auto-approve mode, background/long-running sessions, and worktree isolation.
---

# grok-cli

## Overview

`grok` is xAI's own local coding-agent CLI (binary self-installs under `~/.grok/`, product
banner reads "Grok Build TUI" — **there is no `grok build` subcommand**; "build" is just the
product name, not a CLI verb). It behaves like Claude Code or the Gemini CLI: an interactive TUI
by default, with real headless/non-interactive flags for scripting.

Check it's present before using it: `which grok && grok --version`.

## When to use

- Getting a second opinion / alternative-model perspective on a problem.
- Delegating a bounded, well-scoped coding task to run unattended.
- Any task where the user names Grok/xAI explicitly, or asks to run something "headless" with it.

**When NOT to use**: don't reach for `grok agent stdio`/`headless`/`serve` for simple scripting —
those are protocol-driving modes (stdio protocol / WebSocket relay) meant for SDK-style
programmatic integration. For a single shell command that runs to completion and returns a
result, the plain headless mode below is the right tool.

## Core command pattern

```bash
grok -p "<prompt>" \
  --model <model> \
  --reasoning-effort <low|medium|high> \
  --always-approve \
  --output-format json \
  --cwd <target-dir>
```

For a longer or file-based prompt, swap `-p "<prompt>"` for `--prompt-file <path>`.

## Model selection

Don't hardcode a model — availability is account-specific. Always check first:

```bash
grok models
```

Pass the chosen ID with `-m/--model <MODEL>`.

## Reasoning effort

`--reasoning-effort <EFFORT>` (alias `--effort`) accepts **exactly three values** (confirmed via
the CLI's own validation error, not docs):

| Value | Use for |
|---|---|
| `low` | Quick single-turn questions, cheap lookups |
| `medium` | Everyday tasks, moderate multi-step work |
| `high` | Autonomous multi-step builds, anything unattended (see `grok-delegate-plan`) |

## Auto mode / permissions

**`--always-approve`** — "Auto-approve all tool executions." This is the literal, unambiguous
"auto mode" flag; default to including it when the user asks for grok to run autonomously.

Separately, `--permission-mode <MODE>` is a coarser axis:

| Mode | Meaning |
|---|---|
| `default` | Normal interactive approval prompts |
| `acceptEdits` | Auto-accept file edits, still prompt for other tools |
| `auto` | Broad auto-approval |
| `dontAsk` | Suppress prompts without a defined approval semantic — check `grok doctor` if behavior is unclear |
| `bypassPermissions` | Skip permission checks entirely |
| `plan` | Plan-only — grok produces a plan but does not execute it (use for a dry run) |

For headless unattended runs, `--always-approve` alone is sufficient and clearest. Reach for
`--permission-mode plan` when you want grok to propose an approach without touching files.

## Read-only reviews

For a review, a critique, or a council seat, do not use `--always-approve`. It approves every tool call, so grok can edit the item under review. Use plan mode instead:

```bash
grok -m <model> --reasoning-effort high --permission-mode plan --disable-web-search \
  --output-format json --cwd <project-root> -p "<prompt>"
```

- Plan mode reads only files inside `--cwd`. Put the item and the prompt file there. If the item is outside `--cwd`, grok prints one progress line and exits 0. Treat that as a failed run.
- Put every other flag before `-p`. Grok treats unknown words as a prompt and starts a billed run.
- The `council` skill in this plugin builds this command for you.

## Background / long-running sessions

Launch via `Bash` with `run_in_background: true`, redirect output to a log file, and pin a known
session ID so the run can be inspected later without hand-rolling a metadata store:

```bash
session_id=$(uuidgen)
grok --prompt-file plan.md --model grok-4.5 --reasoning-effort high \
  --always-approve --cwd /path/to/repo -s "$session_id" \
  --output-format streaming-json > /tmp/grok-run.log 2>&1 &
grok_pid=$!
```

Check on it later with the CLI's own introspection — don't build a custom tracking file:

```bash
grok sessions list              # or: grok sessions search <keyword>
grok trace "$session_id" --json # exportable trace data
grok --resume "$session_id"     # reattach interactively
```

## Isolation

**`-w/--worktree [NAME]` does NOT create isolation in headless mode — confirmed by direct
test, not assumed.** Launching `grok --worktree <name> -p "..."` (or `--prompt-file`) completes
successfully and even shows the model narrating that it's "in an isolated worktree," but no
worktree is actually created: `grok worktree list --json --repo <repo>` returns `[]` and native
`git worktree list` shows nothing new. The flag appears to only take effect in the interactive
TUI, not the headless `-p`/`--prompt-file` code path. **Do not rely on `--worktree` for safety
when running headless with `--always-approve`.**

The reliable mechanism instead — create the worktree yourself with plain git, then point grok's
`--cwd` at it (no `-w`/`--worktree` flag at all):

```bash
git -C <target-repo> worktree add -b <branch-name> <worktree-path> main
grok --prompt-file <path> --model <model> --reasoning-effort high \
  --always-approve --cwd <worktree-path> -s "$(uuidgen)" \
  --output-format streaming-json > <log> 2>&1 &
```

Put `<worktree-path>` *outside* the target repo's own working tree (a sibling directory, e.g.
`../.worktrees/<repo-name>/<branch-name>`) — a worktree nested inside the repo shows up as an
untracked directory in the main checkout's `git status`.

**Before trusting a real unattended run, verify isolation actually held**: after launching,
confirm `git -C <target-repo> status` is still clean and all activity is showing up under
`git -C <worktree-path> status`/`log` instead. If the target repo's own working tree starts
showing changes, kill the grok process immediately (`kill <pid>`) — that means isolation failed
and it's editing the real checkout.

- `grok worktree list --json --repo <repo>` (alias `ls`) / `grok worktree show <id-or-path>` /
  `grok worktree rm` — grok's own worktree registry and cleanup commands. Useful for worktrees it
  actually creates in the *interactive* TUI; don't rely on them to find a worktree from a headless
  run (see above — headless launches don't register there).
- `--sandbox <PROFILE>` (env `GROK_SANDBOX`) for filesystem/network sandboxing.
- `--cwd <DIR>` — always set explicitly; this is a global tool invoked from any repo, there's no
  reliable ambient cwd to rely on.

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `grok: command not found` | Not installed or not on PATH — check `~/.grok/bin/grok` / `~/.local/bin/grok` |
| Auth errors | Run `grok login` |
| `unknown effort level '<x>'` | Only `high`, `medium`, `low` are valid |
| Session behaves unexpectedly re: permissions | Run `grok doctor --json` to check config/health |

## Quick reference

```bash
grok models                                   # list available models first
grok -p "<prompt>" -m <model> --effort <low|medium|high> \
  --always-approve --output-format json --cwd <dir>   # headless one-shot
git worktree add -b <branch> <path> main      # isolation: -w/--worktree doesn't work headless
grok --prompt-file <path> ... -s "$(uuidgen)" \
  --always-approve --cwd <worktree-path> > log 2>&1 & # background, trackable, isolated
grok sessions list                            # check on background sessions
```
