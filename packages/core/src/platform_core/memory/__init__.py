"""Memory logic without storage: recall terms, citations, feedback diffs, corrections and promotion texts."""

from platform_core.memory.case_key import input_case_key
from platform_core.memory.cite import take_citations, with_citations
from platform_core.memory.diff import Outcome, diff_output
from platform_core.memory.episode import Event, episode_body, episode_text
from platform_core.memory.identifiers import find_identifiers
from platform_core.memory.prompt import memory_section
from platform_core.memory.settings import CollectionSettings, effective_settings
from platform_core.memory.signature import correction_signature, match_values
from platform_core.memory.terms import search_terms, task_keys
from platform_core.memory.text_hash import text_hash
from platform_core.memory.texts import correction_text, lesson_text

__all__ = [
    "CollectionSettings",
    "Event",
    "Outcome",
    "correction_signature",
    "correction_text",
    "diff_output",
    "effective_settings",
    "episode_body",
    "episode_text",
    "find_identifiers",
    "input_case_key",
    "lesson_text",
    "match_values",
    "memory_section",
    "search_terms",
    "take_citations",
    "task_keys",
    "text_hash",
    "with_citations",
]
