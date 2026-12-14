"""Scoring outputs against expected answers, summarising eval runs and checking the publish gate (docs/07)."""

from platform_core.evaluation.case_score import CaseScore, score_case
from platform_core.evaluation.comparators import External, Verdict, comparator_name, compare
from platform_core.evaluation.gate import GateCheck, GateRow, check_gate
from platform_core.evaluation.partial import partial_schema
from platform_core.evaluation.summary import CaseOutcome, summarize

__all__ = [
    "CaseOutcome",
    "CaseScore",
    "External",
    "GateCheck",
    "GateRow",
    "Verdict",
    "check_gate",
    "comparator_name",
    "compare",
    "partial_schema",
    "score_case",
    "summarize",
]
