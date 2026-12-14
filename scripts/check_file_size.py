"""Fail when a code file has more than 100 lines of code (docs/13-code-conventions.md#the-check).

Counts *.py, *.ts and *.tsx. Blank lines and comment-only lines don't count; docstrings do.
Exceptions live in `.file-size-allow` as `<path> <max lines> <reason>`; an exception fails once the
file grows past its listed size. Usage: `python scripts/check_file_size.py [root]`.
"""

import re
import sys
from pathlib import Path

LIMIT = 100
SUFFIXES = {".py", ".ts", ".tsx"}
SKIP_DIRS = {".git", ".venv", "node_modules", "dist", "build", "coverage", "generated", "__pycache__"}
SKIP_PATHS = ("packages/db/migrations/versions/",)  # Alembic migrations are not counted
ALLOW_FILE = ".file-size-allow"


def count_code_lines(path: Path) -> int:
    """Lines that are neither blank nor only a comment."""
    in_block = False
    count = 0
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if path.suffix == ".py":
            count += bool(line) and not line.startswith("#")
            continue
        if in_block:
            in_block = "*/" not in line
            line = line.split("*/", 1)[1].strip() if not in_block else ""
        if line.startswith("/*"):
            in_block = "*/" not in line
            line = re.sub(r"^/\*.*?\*/", "", line).strip() if not in_block else ""
        count += bool(line) and not line.startswith("//")
    return count


def code_files(root: Path) -> list[Path]:
    found = []
    for path in root.rglob("*"):
        rel = path.relative_to(root).as_posix()
        if path.suffix not in SUFFIXES or not path.is_file() or rel.endswith(".d.ts"):
            continue
        if SKIP_DIRS & set(path.relative_to(root).parts) or rel.startswith(SKIP_PATHS):
            continue
        found.append(path)
    return sorted(found)


def read_allowances(root: Path) -> dict[str, int]:
    allow_file = root / ALLOW_FILE
    if not allow_file.exists():
        return {}
    allowances = {}
    for line in allow_file.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        parts = line.split(maxsplit=2)
        if len(parts) < 3 or not parts[1].isdigit():
            raise SystemExit(f"{ALLOW_FILE}: expected '<path> <max lines> <reason>', got: {line!r}")
        allowances[parts[0]] = int(parts[1])
    return allowances


def find_problems(root: Path) -> list[str]:
    allowances = read_allowances(root)
    problems = []
    for path in code_files(root):
        rel = path.relative_to(root).as_posix()
        lines = count_code_lines(path)
        limit = allowances.pop(rel, LIMIT)
        if lines > limit:
            where = f"its {ALLOW_FILE} entry" if limit != LIMIT else "the limit"
            problems.append(f"{rel}: {lines} lines of code, over {where} of {limit}")
    problems += [f"{ALLOW_FILE}: {rel} no longer exists; remove the entry" for rel in allowances]
    return problems


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    problems = find_problems(root)
    for problem in problems:
        print(problem, file=sys.stderr)
    if problems:
        print("\nSplit files by responsibility; see docs/13-code-conventions.md.", file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
