"""Base classes: closed objects (`additionalProperties: false`) and open ones."""

from typing import Any, ClassVar

from pydantic import BaseModel, ConfigDict, model_validator


class Contract(BaseModel):
    """An object whose schema forbids extra properties.

    Strict, so no coercion the schema wouldn't allow ("3" is not an integer). Optional fields default to None
    only to mean "absent": an explicit null is refused unless the field is listed in `nullable`, matching
    schemas whose type includes "null".
    """

    model_config = ConfigDict(extra="forbid", strict=True, protected_namespaces=())
    nullable: ClassVar[frozenset[str]] = frozenset()

    @model_validator(mode="before")
    @classmethod
    def _refuse_nulls(cls, data: Any) -> Any:
        if isinstance(data, dict):
            for key, value in data.items():
                if value is None and key in cls.model_fields and key not in cls.nullable:
                    raise ValueError(f"{key} may not be null")
        return data

    def to_json(self) -> dict[str, Any]:
        """The JSON form, with only the fields that were set: round-trips to the input."""
        return self.model_dump(mode="json", exclude_unset=True)


class OpenContract(Contract):
    """An object whose schema allows extra properties; they are kept as they are."""

    model_config = ConfigDict(extra="allow", strict=True, protected_namespaces=())
