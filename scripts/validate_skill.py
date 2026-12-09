#!/usr/bin/env python3
"""Validate the portable skill package structure using only the Python standard library."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")


def validate_skill(skill_dir: Path) -> list[str]:
    errors: list[str] = []
    skill_file = skill_dir / "SKILL.md"
    if not skill_file.is_file():
        return ["SKILL.md is missing"]

    content = skill_file.read_text(encoding="utf-8")
    if not content.startswith("---\n"):
        return ["SKILL.md must start with YAML frontmatter delimited by ---"]

    parts = content.split("---", 2)
    if len(parts) < 3:
        return ["SKILL.md frontmatter is not closed with ---"]

    frontmatter = parts[1]
    fields: dict[str, str] = {}
    for raw_line in frontmatter.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        key, separator, value = line.partition(":")
        if not separator:
            errors.append(f"invalid frontmatter line: {line}")
            continue
        fields[key.strip()] = value.strip().strip('"').strip("'")

    name = fields.get("name", "")
    description = fields.get("description", "")
    if not name:
        errors.append("frontmatter requires name")
    elif not NAME_RE.fullmatch(name):
        errors.append("frontmatter name must be lowercase kebab-case")

    if not description:
        errors.append("frontmatter requires description")
    elif len(description) > 1024:
        errors.append("frontmatter description exceeds 1024 characters")
    elif "<" in description or ">" in description:
        errors.append("frontmatter description must not contain XML/HTML angle brackets")

    for target in LINK_RE.findall(content):
        target = target.strip()
        if not target or target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        target_path = target.split("#", 1)[0].split("?", 1)[0]
        if target_path and not (skill_dir / target_path).exists():
            errors.append(f"broken local Markdown link: {target}")

    interface_file = skill_dir / "agents" / "openai.yaml"
    if interface_file.exists():
        interface = interface_file.read_text(encoding="utf-8")
        match = re.search(r'^\s*short_description:\s*["\']?(.*?)["\']?\s*$', interface, re.MULTILINE)
        if not match:
            errors.append("agents/openai.yaml is missing interface.short_description")
        else:
            length = len(match.group(1))
            if not 25 <= length <= 64:
                errors.append("agents/openai.yaml short_description must be 25-64 characters")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill_dir", nargs="?", type=Path, default=Path("."))
    args = parser.parse_args(argv)
    skill_dir = args.skill_dir.resolve()

    try:
        errors = validate_skill(skill_dir)
    except OSError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print(f"OK: skill package valid at {skill_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
