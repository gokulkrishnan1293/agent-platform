from platform_worker.__main__ import main


def test_entry_point_exists() -> None:
    assert callable(main)
