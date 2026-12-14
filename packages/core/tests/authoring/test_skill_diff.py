from platform_core.authoring import skill_diff


def test_diff_marks_added_and_removed_lines() -> None:
    lines = skill_diff("Look for:\n- labs\n- notes\n", "Look for:\n- labs\n- orders\n")
    assert [(line.kind, line.text) for line in lines] == [
        ("hunk", "@@ -1,3 +1,3 @@"),
        ("same", "Look for:"),
        ("same", "- labs"),
        ("removed", "- notes"),
        ("added", "- orders"),
    ]
    assert skill_diff("same", "same") == []
