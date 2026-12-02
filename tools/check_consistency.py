#!/usr/bin/env python3
"""Packaging guard, adapted from system-architecture-capture/tools/check_consistency.py.

Checks that every manifest carries the same version as plugin.json, that the README
version row matches, that each skill is linked into every host's skills folder, and
that each review type has a rubric. Version sites are found by glob, so a new host
manifest is covered the day it lands.
"""

from __future__ import annotations

import glob
import json
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOST_SKILL_DIRS = (".agents/skills", ".claude/skills", ".cursor/skills", ".grok/skills", ".opencode/skills")
TYPES = ("plan", "pr", "change", "codebase", "article", "chapter", "document", "slides", "generic")


def rel(path: str) -> str:
    return os.path.relpath(path, REPO)


def check_versions(errors: list[str]) -> None:
    expected = json.load(open(os.path.join(REPO, "plugin.json")))["version"]
    files = sorted(glob.glob(os.path.join(REPO, ".*-plugin", "*.json")))
    files += sorted(glob.glob(os.path.join(REPO, ".agents", "plugins", "*.json")))
    sites = 0
    for path in files:
        try:
            data = json.load(open(path))
        except json.JSONDecodeError as exc:
            errors.append(f"{rel(path)}: invalid JSON ({exc})")
            continue
        values = [("version", data.get("version"))]
        values += [(f"plugins[{i}].version", p.get("version")) for i, p in enumerate(data.get("plugins") or [])]
        for label, value in values:
            if isinstance(value, str):
                sites += 1
                if value != expected:
                    errors.append(f"{rel(path)}:{label}: {value} != {expected} (plugin.json)")
    m = re.search(r"^\|\s*\*\*Version\*\*\s*\|\s*([^|\s]+)\s*\|", open(os.path.join(REPO, "README.md")).read(), re.M)
    if not m:
        errors.append("README.md: no | **Version** | row")
    elif m.group(1) != expected:
        errors.append(f"README.md version row: {m.group(1)} != {expected}")
    print(f"  version parity: {sites + 1} sites at {expected}")


def check_skill_links(errors: list[str]) -> None:
    skills = sorted(d for d in os.listdir(os.path.join(REPO, "skills")) if os.path.isfile(os.path.join(REPO, "skills", d, "SKILL.md")))
    for host in HOST_SKILL_DIRS:
        for skill in skills:
            link = os.path.join(REPO, host, skill)
            if not (os.path.islink(link) and os.path.isfile(os.path.join(link, "SKILL.md"))):
                errors.append(f"{host}/{skill}: missing or broken symlink to skills/{skill}")
    print(f"  skill links: {len(skills)} skills x {len(HOST_SKILL_DIRS)} hosts")


def check_rubrics(errors: list[str]) -> None:
    for kind in ("_method",) + TYPES:
        if not os.path.isfile(os.path.join(REPO, "rubrics", f"{kind}.md")):
            errors.append(f"rubrics/{kind}.md missing")
    print(f"  rubrics: {len(TYPES)} types")


def main() -> int:
    errors: list[str] = []
    print("tech-council consistency")
    check_versions(errors)
    check_skill_links(errors)
    check_rubrics(errors)
    if errors:
        print("\nFAIL")
        for e in errors:
            print(f"  {e}")
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
