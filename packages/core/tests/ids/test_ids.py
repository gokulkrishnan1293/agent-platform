import re

from platform_core.definitions.common.scalars import ID_PATTERN
from platform_core.ids import IdPrefix, new_id, new_ulid


def test_new_id_matches_the_contract_pattern() -> None:
    for prefix in IdPrefix:
        assert re.match(ID_PATTERN, new_id(prefix))


def test_ulids_sort_by_time() -> None:
    assert new_ulid(1_000) < new_ulid(1_001) < new_ulid(2**48 - 1)


def test_ulid_encodes_the_timestamp() -> None:
    assert new_ulid(0).startswith("0000000000")
    assert new_ulid(2**48 - 1).startswith("7ZZZZZZZZZ")
