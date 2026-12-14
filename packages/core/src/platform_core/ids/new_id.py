"""Id prefixes and the id factory."""

from enum import StrEnum

from platform_core.ids.ulid import new_ulid


class IdPrefix(StrEnum):
    AGENT = "agt"
    AGENT_VERSION = "agv"
    SKILL = "skl"
    SKILL_VERSION = "skv"
    APPLICATION = "app"
    APPLICATION_VERSION = "apv"
    USER = "usr"
    RUN = "run"
    RUN_EVENT = "evt"
    RUN_ITEM = "itm"
    SESSION = "ses"
    JOB = "job"
    BLOB = "blb"
    FEEDBACK = "fbk"
    EVAL_SET = "evs"
    EVAL_CASE = "evc"
    EVAL_RUN = "evr"
    MEMORY = "mem"
    DOCUMENT = "doc"


def new_id(prefix: IdPrefix) -> str:
    """A new id such as `agt_01JF3M2A7B8C9D0E1F2G3H4J5K`."""
    return f"{prefix.value}_{new_ulid()}"
