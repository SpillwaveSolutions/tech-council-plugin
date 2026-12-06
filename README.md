# tech-council

Get a graded, multi-vendor review of any piece of work from your coding agent. Codex, Grok Build, and an Opus judge each review the item read-only against a rubric for its type. An Opus consolidator checks their findings against the item and writes one graded review. With `--apply`, a reviser fixes the item and the judges grade it again, for up to 3 rounds.

| | |
| --- | --- |
| **Version** | 0.1.1 |
| **Hosts** | Claude Code, Codex, Grok Build, Cursor, OpenCode |
| **License** | MIT |
| **Dependencies** | Python 3 standard library, plus the seat CLIs that you want to use |

## Review an item

```text
/council docs/plans/new-auth.md
/council 142                                  # a pull request number
/council main...feature/cache                 # a change between two revisions
/council . --type codebase
/council drafts/medium-article.md --apply --iterate 3
/council deck.md --type slides --seats codex,grok,claude,agy --model agy=gemini-4-carbon-high
```

The council prints the verdict, the score, the blockers, and where the seats disagreed. It writes every seat review and the consolidated review to `.council/runs/<run-id>/` in the project root.

## How it works

```mermaid
flowchart LR
  T[Item under review] --> P[Packet: item, pinned revision, rubric]
  P --> S1[codex seat]
  P --> S2[grok seat]
  P --> S3[Opus judge]
  P --> S4[optional seats]
  S1 & S2 & S3 & S4 --> C[Opus consolidator]
  C --> V{pass?}
  V -- yes --> D[Final review]
  V -- no, with --apply --> R[Opus reviser]
  R -->|next round, 3 at most| P
```

1. `scripts/council packet` pins the revision (file hash, PR head and base, or git commit) and writes one packet for all seats.
2. `scripts/council run` runs the external seats in parallel. Each seat gets only the packet path. No seat sees another seat's answer.
3. On Claude Code, the `council-judge` subagent is the Opus seat. On other hosts, the script runs the `claude` CLI in plan mode.
4. The `council-consolidator` keeps a finding only if it can quote the item. A majority cannot clear a blocker that has evidence.
5. `scripts/council verdict` checks that the review scores every rubric dimension once, computes the score, and decides whether to stop: on a pass, on the round limit, or when the score does not improve.

Independence and pinning:

- Each seat writes its answer to a staging folder outside the project. The answers move into the run folder only after every seat has finished, so no seat can read a peer's answer during the round.
- The script snapshots a file item into the run folder, so the hash binds what the seats read.
- For a PR, the packet warns the seats when the local checkout is not at the PR head. With `--apply`, the coordinator stops unless the checkout is at the PR head with no local changes.
- Seat reviews are saved as `<seat>.review.md`. A file named `claude.md` would load as `CLAUDE.md` instructions on macOS.

## Grading

Each rubric dimension scores 0, 2, or 4 against written anchors. The score is `round(100 * sum / (4 * dimensions))`. A blocking defect is not a point loss: an item passes only with a score of 70 or more and zero blockers. See `rubrics/_method.md`.

| Type | Rubric | Detected from |
| --- | --- | --- |
| `plan` | `rubrics/plan.md` | a path under `plans/`, or `plan` in the file name |
| `pr` | `rubrics/pr.md` | a number or a GitHub pull request URL |
| `change` | `rubrics/change.md` | `base...head` |
| `codebase` | `rubrics/codebase.md` | a folder |
| `article` | `rubrics/article.md` | `article`, `blog`, `medium`, `substack`, or `post` in the path |
| `chapter` | `rubrics/chapter.md` | `chapter` or `ch<N>` in the path |
| `document` | `rubrics/document.md` | other `.md`, `.txt`, `.docx`, `.pdf`, `.html` files |
| `slides` | `rubrics/slides.md` | `.pptx`, `.key`, or `slide` or `deck` in the path |
| `generic` | `rubrics/generic.md` | anything else |

Use `--type` to choose the rubric yourself.

## Seats

Every seat runs read-only. The script adds the switch, and the tests fail if a switch is missing or a bypass flag appears.

| Seat | CLI | Read-only switch | Default model |
| --- | --- | --- | --- |
| `codex` (default) | `codex exec` | `-s read-only` (OS sandbox) | `gpt-6.2-sol` |
| `grok` (default) | `grok` | `--permission-mode plan`, `--tools read_file,grep,list_dir`, no MCP tools (`--disallowed-tools search_tool,use_tool`, `--deny MCPTool(*)`), `--disable-web-search` | `grok-4.7` |
| `claude` (default) | `council-judge` subagent, or `claude -p` | tools `Read`, `Grep`, `Glob`, plan mode, user settings only | `claude-opus-5-5` |
| `agy` | Antigravity `agy -p` | `--mode plan --sandbox` (experimental) | `gemini-4-neon-high` |
| `cursor-agent` | `cursor-agent -p` | `--mode ask --sandbox enabled`, no `--trust` | CLI default |
| `opencode` | `opencode run` | the `council-reviewer` agent denies edit, bash, and task | CLI default |
| `gemini` | `gemini -p` | `--approval-mode plan` | CLI default |
| `qwen` | `qwen` | `--approval-mode plan` | CLI default |
| `pi` | `pi -p` | `--tools read,grep,find,ls --no-mcp` | CLI default |

The script skips a seat when an API key variable for its vendor is set, so that a run does not bill an API key by mistake. Pass `--allow-api-key` to override. On Claude Code, the Opus judge runs as a subagent inside your session, so it bills the same way as that session. The script cannot check it.

### Review untrusted code

A PR from someone else can ship config files that a seat CLI loads from the checkout, such as hooks or MCP servers that run commands. The council guards against this:

- The `claude` seat loads user settings only (`--setting-sources user --strict-mcp-config`).
- The `cursor-agent` seat never passes `--trust`. If Cursor then refuses to run headless in an untrusted folder, the seat reports `failed`.
- The optional seats (`agy`, `cursor-agent`, `opencode`, `gemini`, `qwen`, and `pi`) load config, plugins, or `.env` files from the project. They never run unless you pass `--trust-project`. Pass it only for a checkout that you trust.
- `grok` runs headless, and headless runs never trust project plugins.
- `codex` runs in its OS sandbox, which project config cannot widen.

## Choose models and seats

Values resolve in this order. The first one set wins.

1. Command flags: `--seats codex,grok,agy`, `--model codex=gpt-6.2-astra`, `--effort xhigh`.
2. Environment variables: `COUNCIL_SEATS`, `COUNCIL_MODEL_<SEAT>` (for example `COUNCIL_MODEL_CURSOR_AGENT`), `COUNCIL_EFFORT`, `COUNCIL_MAX_ROUNDS`, `COUNCIL_PASS_SCORE`, `COUNCIL_ROLE_MODEL_<HOST>`.
3. Host plugin options, for example `CLAUDE_PLUGIN_OPTION_COUNCIL_MODEL_CODEX`.
4. `.council.json` in the project root. It sets only `models` and `effort`. The checkout under review can ship this file, so it cannot change the seats, the pass score, the round limit, or the timeout.
5. `config/defaults.json`.

Run `scripts/council config` to see the resolved values, and `scripts/council doctor` to see which seat CLIs are installed. `doctor` never sends a prompt.

## Install

### Claude Code

```bash
claude plugin marketplace add SpillwaveSolutions/tech-council-plugin
claude plugin install tech-council@tech-council-marketplace
```

You can also give a local path to `marketplace add`. Run `claude plugin details tech-council@tech-council-marketplace` to check that the skills, the `/council` command, and the three agents loaded.

### Grok Build

```bash
grok plugin marketplace add SpillwaveSolutions/tech-council-plugin
```

Grok Build reads `.claude-plugin/` with no extra setup. `.grok-plugin/marketplace.json` is an optional native pin.

### Codex

```bash
codex plugin marketplace add SpillwaveSolutions/tech-council-plugin
codex plugin add tech-council@tech-council-marketplace
```

Codex reads `.agents/plugins/marketplace.json` and `.codex-plugin/plugin.json`. The skills are in `.agents/skills/`.

### Cursor

```text
/plugin marketplace add SpillwaveSolutions/tech-council-plugin
/plugin install tech-council
```

### OpenCode

OpenCode has no marketplace for this plugin. Clone the repo, then add its `skills` folder to `~/.config/opencode/opencode.json`:

```bash
git clone https://github.com/SpillwaveSolutions/tech-council-plugin ~/tech-council-plugin
```

```json
{
  "skills": ["~/tech-council-plugin/skills"]
}
```

Inside a clone of this repo, OpenCode finds the skills in `.opencode/skills/` with no setup. To use the `opencode` seat, copy the read-only agent:

```bash
cp ~/tech-council-plugin/.opencode/agent/council-reviewer.md ~/.config/opencode/agent/
```

## Skills in this plugin

| Skill | Purpose |
| --- | --- |
| `council` | Run the tech council review. |
| `codex-cli` | Run the Codex CLI headless: models, reasoning effort, and sandbox modes. |
| `grok-cli` | Run the Grok Build CLI headless: models, effort, plan mode, and background runs. |

Related skills with their own repos:

- [`using-claude-code-cli`](https://github.com/SpillwaveSolutions/using-claude-code-cli-agent-skill)
- [`mastering-gemini-cli`](https://github.com/SpillwaveSolutions/mastering-gemini-cli-agentic-skill)

## Develop

```bash
python3 tools/check_consistency.py
python3 -m unittest discover -s tests -v
```

The tests put fake seat CLIs on `PATH`. No test calls a real model. See `AGENTS.md` for the rules that apply when you change this repo.
