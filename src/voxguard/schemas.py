
from pydantic import BaseModel, Field, field_validator


class AuditRequest(BaseModel):
    external_call_id: str = Field(min_length=1, max_length=128)
    transcript: str = Field(min_length=1)

    @field_validator("external_call_id")
    @classmethod
    def validate_external_call_id(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("External call ID cannot be empty")
        return value


class ViolationResponse(BaseModel):
    policy: str
    severity: str
    evidence: str


class AuditResponse(BaseModel):
    call_id: int
    external_call_id: str
    audit_id: int
    status: str
    requires_human_review: bool
    reason: str
    violation_count: int
    violations: list[ViolationResponse]
