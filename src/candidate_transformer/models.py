from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Evidence:
    field: str
    value: Any
    source: str
    method: str
    source_type: str


@dataclass
class CandidateRecord:
    source: str
    source_type: str
    fields: dict[str, Any] = field(default_factory=dict)


STRUCTURED_SOURCES = {"csv", "ats_json"}
UNSTRUCTURED_SOURCES = {"notes", "resume"}
