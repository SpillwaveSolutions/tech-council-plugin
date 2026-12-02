---
name: codex-cli
description: Shell out to OpenAI's Codex CLI (`codex`) from Claude for headless coding tasks, second opinions, or sandboxed read-only reviews. Use when asked to "launch codex", "run codex headless", "use the codex cli", "get codex's perspective", "have codex review this", "run codex exec", "set codex's reasoning effort", or "put codex in read-only mode". Covers model selection, reasoning effort, sandbox modes, and headless invocation.
---

# codex-cli

## Overview

`codex` is OpenAI's local coding-agent CLI (installed via npm, authenticated through
ChatGPT). It behaves like Claude Code or Grok's CLI: an interactive TUI by default,
with a dedicated non-interactive mode for scripting.

Check it's present before using it: `which codex && codex --version`. Check auth/health
with `codex doctor` if something seems off.

## When to use

- Getting a second opinion / alternative-model perspective on a plan, design, or piece
  of code.
- A sandboxed, read-only review of a document or codebase where you want a hard
  guarantee nothing gets written, not just a prompt-level instruction.
- Delegating a bounded task to run unattended.

**When NOT to use**: don't reach for `codex app-server`/`codex mcp-server`/`codex
remote-control` for simple one-shot scripting — those are protocol-driving modes for
SDK-style integration, the same role `grok agent stdio/headless/serve` plays for Grok.
Don't reach for `codex review` to critique a markdown plan or design doc — that
subcommand is scoped to git diffs/commits (`--uncommitted`, `--base`, `--commit`); for
reviewing a document that isn't a diff yet, use `codex exec` with a prompt pointing at
the file instead.

## Core command pattern

```bash
codex exec -s read-only -c model_reasoning_effort=<level> -C <dir> \
  --skip-git-repo-check -o <output-file> "<prompt>"
```

For a longer prompt, don't inline it — pipe it from a file via stdin instead (there is
no `--prompt-file` flag): `codex exec ... -o <output-file> - < prompt.txt`. Confirmed
working: the agent reads the piped file as its instructions and `-o` writes just its
final response text to `<output-file>`, with no JSONL parsing needed.

## Model selection

`-m/--model <MODEL>` picks the model; omit it to use whatever `~/.codex/config.toml`
has configured (check with `codex doctor`, which prints the active model under
"Configuration").

## Reasoning effort

`-c model_reasoning_effort=<value>` (there is no dedicated `--reasoning-effort` flag —
it's a config override). Confirmed valid values, by triggering the API's own validation
error:

| Value | Use for |
|---|---|
| `none` / `minimal` | Trivial lookups, near-instant responses |
| `low` | Quick everyday tasks (this is the config default) |
| `medium` | Moderate multi-step work |
| `high` | Judgment-heavy tasks — reviews, critiques, anything unattended |
| `xhigh` / `max` | Hardest reasoning tasks, willing to trade latency for depth |

## Sandbox modes

`-s/--sandbox <MODE>` is a real OS-level sandbox restricting what the agent's shell
commands can touch — not just a permission prompt:

| Mode | Meaning |
|---|---|
| `read-only` | Can read and run commands, cannot write anything. Default choice for reviews/critiques where nothing should change. |
| `workspace-write` | Can write within the working directory (and `--add-dir` paths). |
| `danger-full-access` | No sandbox at all. |

There's also `--dangerously-bypass-approvals-and-sandbox`, which skips the sandbox
entirely — treat it as a last resort, not a default; `-s read-only` combined with the
fact that `codex exec` already runs unattended (see below) covers the normal headless
case.

## Headless / non-interactive by default

Unlike some agent CLIs, **`codex exec` defaults to `approval: never`** with no special
flag needed — confirmed by a live run's own startup banner showing `approval: never`
without passing anything for it. Combined with `-s read-only`, this means a review task
is both non-blocking (nothing waits on a permission prompt) and structurally incapable
of writing files, which is a stronger guarantee than "the prompt asked it not to."

## Background / long-running sessions

`codex exec` sessions persist to disk by default (`--ephemeral` to skip that) and can be
revisited:

```bash
codex resume --last     # reattach to the most recent session
codex fork --last       # branch off a previous session into a new one
codex archive <id>      # archive a saved session
codex delete <id>       # permanently delete one
```

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `codex: command not found` | Not installed or not on PATH |
| Auth/config looks off | Run `codex doctor` — checks auth, model, MCP servers, reachability |
| `Invalid value: '<x>'` for reasoning effort | Only `none`, `minimal`, `low`, `medium`, `high`, `xhigh`, `max` are valid |
| Command tries to write and fails | You're in `-s read-only` — switch to `workspace-write` if the task genuinely needs to edit files |
| Not in a git repo | Add `--skip-git-repo-check` |

## Quick reference

```bash
codex doctor                                              # health/auth/model check
codex exec -s read-only -c model_reasoning_effort=high \
  --skip-git-repo-check -o out.txt - < prompt.txt          # headless, sandboxed review
codex resume --last                                       # reattach to last session
```
