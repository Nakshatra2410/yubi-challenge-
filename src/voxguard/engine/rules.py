
from dataclasses import dataclass
from enum import Enum


class AuditStatus(str, Enum):
    SAFE = "SAFE"
    UNSAFE = "UNSAFE"
    REVIEW_REQUIRED = "REVIEW_REQUIRED"


@dataclass
class AuditDecision:
    status: AuditStatus
    requires_human_review: bool
    reason: str


def make_audit_decision(violation_count: int) -> AuditDecision:
    """
    Decide the safety status of a call based on detected violations.
    """

    if violation_count < 0:
        raise ValueError("Violation count cannot be negative")

    if violation_count == 0:
        return AuditDecision(
            status=AuditStatus.SAFE,
            requires_human_review=False,
            reason="No policy violations detected."
        )

    return AuditDecision(
        status=AuditStatus.UNSAFE,
        requires_human_review=True,
        reason=f"{violation_count} policy violation(s) detected."
    )
done