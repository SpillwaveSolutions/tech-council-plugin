---
name: council
description: Run the tech council on an item. Codex, Grok, and an Opus judge grade it read-only, one consolidated review follows, and --apply revises the item and re-judges it up to 3 rounds.
argument-hint: "<file | dir | PR number | base...head> [--type T] [--seats a,b,c] [--model seat=id] [--apply] [--iterate N]"
---

Read `${CLAUDE_PLUGIN_ROOT}/skills/council/SKILL.md` and follow it with these arguments: $ARGUMENTS
