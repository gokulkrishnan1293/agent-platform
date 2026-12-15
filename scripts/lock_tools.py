"""`make tools-lock`: add new tool versions to tools.lock.json and drop removed ones.

Refuses (exit 1) when a locked name@version's schemas changed: bump the tool's version instead.
"""

import json
import sys

import platform_tools
from platform_tools.schema_lock import LOCK_FILE, LockConflict, read_lock, updated_lock


def main() -> int:
    try:
        lock = updated_lock(read_lock(), platform_tools.load().all())
    except LockConflict as conflict:
        print(conflict, file=sys.stderr)
        return 1
    LOCK_FILE.write_text(json.dumps(lock, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"locked {len(lock)} tool versions in {LOCK_FILE.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
