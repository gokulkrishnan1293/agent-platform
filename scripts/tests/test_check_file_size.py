import importlib.util
from pathlib import Path

import pytest

_spec = importlib.util.spec_from_file_location(
    "check_file_size", Path(__file__).parents[1] / "check_file_size.py"
)
assert _spec and _spec.loader
check = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check)


def write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def code(n: int) -> str:
    return "".join(f"x{i} = {i}\n" for i in range(n))


@pytest.mark.parametrize(("lines", "fails"), [(100, False), (101, True)])
def test_limit_is_100_lines(tmp_path: Path, lines: int, fails: bool) -> None:
    write(tmp_path, "pkg/a.py", code(lines))
    assert bool(check.find_problems(tmp_path)) is fails


def test_blank_and_comment_lines_do_not_count(tmp_path: Path) -> None:
    write(tmp_path, "a.py", "# c\n\n" * 50 + code(100))
    write(tmp_path, "b.ts", "// c\n/* a\n b */\n\n" * 30 + "const x = 1;\n" * 100)
    assert check.find_problems(tmp_path) == []


def test_docstrings_count(tmp_path: Path) -> None:
    write(tmp_path, "a.py", '"""\n' + "doc\n" * 99 + '"""\n')
    assert check.find_problems(tmp_path)


def test_skipped_locations(tmp_path: Path) -> None:
    for rel in [
        "node_modules/x.ts",
        "web/src/lib/generated/api.ts",
        "packages/db/migrations/versions/0001.py",
    ]:
        write(tmp_path, rel, code(200))
    write(tmp_path, "web/src/env.d.ts", code(200))
    assert check.find_problems(tmp_path) == []


def test_allowance_caps_growth(tmp_path: Path) -> None:
    write(tmp_path, "big.py", code(120))
    write(tmp_path, ".file-size-allow", "# header\nbig.py 120 mirrors a large schema\n")
    assert check.find_problems(tmp_path) == []
    write(tmp_path, "big.py", code(121))
    assert check.find_problems(tmp_path) == [
        "big.py: 121 lines of code, over its .file-size-allow entry of 120"
    ]


def test_stale_allowance_fails(tmp_path: Path) -> None:
    write(tmp_path, ".file-size-allow", "gone.py 150 removed file\n")
    assert check.find_problems(tmp_path) == [".file-size-allow: gone.py no longer exists; remove the entry"]
