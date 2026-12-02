# Changelog

## Unreleased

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
