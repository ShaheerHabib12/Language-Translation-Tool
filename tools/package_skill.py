#!/usr/bin/env python3
"""Check the agent skill and build the zip that skill marketplaces such as
Agensi expect: one top-level folder named after the skill, with SKILL.md in it.

Usage (from the repository root):
  python3 tools/package_skill.py            # check, then build dist/wayfare-translate.zip
  python3 tools/package_skill.py --check    # check only

Standard library only. Exit code 0 means every check passed.
"""

import argparse
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / "agent-skill" / "wayfare-translate"
DIST_DIR = ROOT / "dist"

ALLOWED_SUFFIXES = {".md", ".py", ".txt", ".json", ".yaml", ".yml"}
SKIP_NAMES = {".DS_Store", "Thumbs.db", "__pycache__"}
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9]{20,}"),                 # OpenAI-style keys
    re.compile(r"ghp_[A-Za-z0-9]{30,}"),                # GitHub tokens
    re.compile(r"AKIA[0-9A-Z]{16}"),                    # AWS access keys
    re.compile(r"(?i)(api[_-]?key|secret|password)\s*[=:]\s*['\"][^'\"]{8,}['\"]"),
]
MAX_SCRIPT_BYTES = 20 * 1024


def read_frontmatter(text):
    """Return the frontmatter as a dict of top-level keys to raw values."""
    if not text.startswith("---\n"):
        raise ValueError("SKILL.md must start with a '---' frontmatter line")
    end = text.find("\n---", 4)
    if end == -1:
        raise ValueError("SKILL.md frontmatter has no closing '---' line")
    block = text[4:end]
    try:
        import yaml  # optional: used when installed for a full YAML check
        data = yaml.safe_load(block)
        if not isinstance(data, dict):
            raise ValueError("frontmatter is not a mapping")
        return {k: v for k, v in data.items()}
    except ImportError:
        data = {}
        for line in block.splitlines():
            match = re.match(r"^([A-Za-z_][\w-]*):\s?(.*)$", line)
            if match:
                data[match.group(1)] = match.group(2).strip()
        return data


def skill_files():
    for path in sorted(SKILL_DIR.rglob("*")):
        if any(part in SKIP_NAMES for part in path.relative_to(SKILL_DIR).parts):
            continue
        yield path


def check():
    problems = []
    skill_md = SKILL_DIR / "SKILL.md"
    if not skill_md.is_file():
        return [f"missing {skill_md.relative_to(ROOT)}"]

    try:
        meta = read_frontmatter(skill_md.read_text(encoding="utf-8"))
    except ValueError as err:
        return [str(err)]

    name = str(meta.get("name") or "")
    description = str(meta.get("description") or "")
    if not NAME_RE.match(name):
        problems.append(f"name '{name}' must be a lowercase slug such as wayfare-translate")
    if name and name != SKILL_DIR.name:
        problems.append(f"name '{name}' must match the folder name '{SKILL_DIR.name}'")
    if len(description) < 40:
        problems.append("description is missing or too short to tell an agent when to use the skill")
    elif not description.lower().startswith("use when"):
        problems.append("description should start with 'Use when ...' so agents know when to load it")

    for path in skill_files():
        rel = path.relative_to(SKILL_DIR)
        if path.is_symlink():
            problems.append(f"{rel}: symlinks are not allowed")
        elif path.is_file():
            if path.suffix.lower() not in ALLOWED_SUFFIXES:
                problems.append(f"{rel}: file type {path.suffix or '(none)'} is not a text type")
                continue
            text = path.read_text(encoding="utf-8")
            for pattern in SECRET_PATTERNS:
                if pattern.search(text):
                    problems.append(f"{rel}: looks like it contains a secret ({pattern.pattern})")
            if path.suffix == ".py" and path.stat().st_size > MAX_SCRIPT_BYTES:
                problems.append(f"{rel}: scripts should stay under 20 KB")
    return problems


def build():
    DIST_DIR.mkdir(exist_ok=True)
    target = DIST_DIR / f"{SKILL_DIR.name}.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in skill_files():
            if path.is_file():
                archive.write(path, Path(SKILL_DIR.name) / path.relative_to(SKILL_DIR))
    return target


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="only run the checks")
    args = parser.parse_args(argv)

    problems = check()
    if problems:
        print("Skill check failed:")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    print("Skill check passed.")
    if not args.check:
        target = build()
        print(f"Built {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
