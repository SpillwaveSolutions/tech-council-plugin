# Changelog

## 0.1.1 (2026-12-05)

Fixes from the second live council run (an article, 2026-12-05):

- The grok seat runs with no MCP tools (`--disallowed-tools search_tool,use_tool`, `--deny MCPTool(*)`). `--tools` keeps the MCP meta-tools, and a call to a user MCP server needs approval, which ended the headless run with no review.
- The README gives the install commands for Codex and OpenCode.

Fixes from the first live council run (Codex, Grok, and Opus reviewed the build plan: revise, 50/100):

- The grok seat runs with `--tools read_file,grep,list_dir`. A blocked shell call ended the headless run with no review.
- Seat reviews are saved as `<seat>.review.md`. `claude.md` loaded as `CLAUDE.md` instructions on macOS.
- The consolidator is read-only. The coordinator saves its answer with `council consolidate --save`.
- Seats write to a staging folder outside the project until every seat has finished.
- File items are snapshotted into the run folder. PR packets warn when the checkout is not at the PR head, and `--apply` stops unless it is.
- `council packet --max-rounds N` carries `--iterate N` to the stop rule.
- `council verdict` requires every rubric dimension exactly once.
- `council run` exits 2 when every external seat fails, even with a native seat.
- Running one seat again keeps the other seats in `seats.json`.

- Security: a project `.council.json` now sets only `models` and `effort`. The pass score is clamped to 50 to 100.
- Security: the `claude` seat loads user settings only, and `cursor-agent` no longer passes `--trust`.
- Security: the optional seats (`agy`, `cursor-agent`, `opencode`, `gemini`, `qwen`, `pi`) load config from the project, so they run only with `--trust-project`. This replaces a list of config file names, which could not keep up with what the CLIs load.

## 0.1.0 (2026-12-02)

- Add the `council` skill and `/council` command: read-only judges (Codex, Grok Build, and an Opus subagent by default), one consolidated review, and an optional fix-and-rejudge loop of up to 3 rounds.
- Add `scripts/council` with `config`, `doctor`, `packet`, `run`, `consolidate`, and `verdict`.
- Add seat adapters for `codex`, `grok`, `claude`, `agy`, `cursor-agent`, `opencode`, `gemini`, `qwen`, and `pi`. Each one adds its CLI's read-only switch.
- Add rubrics for plans, PRs, changes, code bases, articles, chapters, documents, slides, and other items.
- Add the `codex-cli` and `grok-cli` skills.
- Add manifests for Claude Code, Codex, Grok Build, Cursor, and OpenCode, with a marketplace for each host that has one.
