# AGENTS.md

This repository is the `tech-council` plugin. It grades one item (a plan, a PR, a diff, a code base, an article, a chapter, a document, or slides) with independent read-only judges from different vendors. It combines their reviews into one graded review, and it can fix the item and grade it again.

The same files serve Claude Code, Codex, Grok Build, Cursor, and OpenCode. Skills live in `skills/`. Each host's skills folder holds symlinks to them.

## Rules for agents that change this repo

1. Python standard library only. No pip dependencies.
2. Every judge seat runs with its CLI's read-only switch. A change that removes a read-only switch, or adds a bypass flag, is a defect. The tests check this.
3. A new seat needs an adapter in `scripts/council`, an entry in `READ_ONLY_FLAG`, a test, and a row in the README seat table.
4. A new review type needs a rubric in `rubrics/`, an entry in `TYPES` in both `scripts/council` and `tools/check_consistency.py`, and a row in the README.
5. A version change touches every manifest and the README version row. Run `python3 tools/check_consistency.py`.
6. A new skill needs a symlink in each host skills folder. The consistency check finds a missing one.
7. Run `python3 tools/check_consistency.py` and `python3 -m unittest discover -s tests -v` before you commit. No test calls a real model.

## Rules for agents that use the council

Follow `skills/council/SKILL.md`. The council never commits, pushes, comments on a PR, merges, or publishes. Run live judges on subscriptions only.
