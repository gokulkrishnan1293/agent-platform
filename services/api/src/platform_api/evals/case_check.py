"""Checking cases against the agent draft's contract, and reading a JSONL upload."""

import json
from typing import Any

from jsonschema import Draft202012Validator
from pydantic import ValidationError
from sqlalchemy.orm import Session

from platform_api.authoring import find_draft
from platform_api.errors import ApiError
from platform_api.schemas.evals import CaseIn
from platform_core.evaluation import partial_schema
from platform_db.models import Agent, EvalSet


def _problems(validator: Draft202012Validator, value: Any, side: str) -> list[str]:
    return [f"{side} {e.json_path}: {e.message}" for e in validator.iter_errors(value)][:5]


def check_cases(db: Session, eval_set: EvalSet, cases: list[CaseIn]) -> None:
    """422 `invalid_case` listing problems by case number (line number for an upload)."""
    definition = find_draft(db, db.get_one(Agent, eval_set.agent_id)).definition
    inputs = Draft202012Validator(definition.get("input_schema") or {})
    outputs = Draft202012Validator(partial_schema(definition.get("output_schema") or {}))
    details = []
    for number, case in enumerate(cases, start=1):
        found = _problems(inputs, case.input, "input") + _problems(outputs, case.expected, "expected")
        details += [{"line": number, "message": message} for message in found]
    if details:
        first = details[0]
        raise ApiError(422, "invalid_case", f"case {first['line']}: {first['message']}", details)


def parse_jsonl(text: str) -> list[CaseIn]:
    """One `{input, expected, tags?}` per line; blank lines are skipped. All or nothing."""
    cases, details = [], []
    for number, line in enumerate(text.splitlines(), start=1):
        if not line.strip():
            continue
        try:
            cases.append(CaseIn.model_validate(json.loads(line)))
        except (json.JSONDecodeError, ValidationError) as problem:
            details.append({"line": number, "message": str(problem).splitlines()[0]})
    if details:
        raise ApiError(422, "invalid_upload", f"line {details[0]['line']}: {details[0]['message']}", details)
    if not cases:
        raise ApiError(422, "invalid_upload", "the file has no cases")
    return cases
