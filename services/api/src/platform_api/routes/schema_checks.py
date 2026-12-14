"""POST /schemas/validate: check a sample payload against a JSON Schema (the Contract tab's live check).

One validator for the platform: the same jsonschema library the API uses everywhere.
"""

from fastapi import APIRouter
from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError

from platform_api.schemas.schema_checks import SchemaCheckOut, SchemaCheckRequest, SchemaIssue

MAX_ISSUES = 20

router = APIRouter(prefix="/schemas", tags=["schemas"])


@router.post("/validate", response_model=SchemaCheckOut)
def validate_instance(body: SchemaCheckRequest) -> SchemaCheckOut:
    try:
        Draft202012Validator.check_schema(body.json_schema)
    except SchemaError as bad:
        issue = SchemaIssue(path="", message=f"not a valid JSON Schema: {bad.message}")
        return SchemaCheckOut(schema_valid=False, valid=False, issues=[issue])
    errors = sorted(Draft202012Validator(body.json_schema).iter_errors(body.instance), key=lambda e: e.path)
    issues = [SchemaIssue(path=".".join(str(p) for p in e.absolute_path), message=e.message) for e in errors]
    return SchemaCheckOut(schema_valid=True, valid=not issues, issues=issues[:MAX_ISSUES])
