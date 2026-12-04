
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


def make_audit_decision(
    violation_count: int,
    needs_semantic_analysis: bool = False,
) -> AuditDecision:

    if violation_count < 0:
        raise ValueError("Violation count cannot be negative")

    if violation_count > 0:
        return AuditDecision(
            status=AuditStatus.UNSAFE,
            requires_human_review=True,
            reason=f"{violation_count} policy violation(s) detected."
        )

    if needs_semantic_analysis:
        return AuditDecision(
            status=AuditStatus.REVIEW_REQUIRED,
            requires_human_review=True,
            reason="Ambiguous content requires further analysis."
        )

    return AuditDecision(
        status=AuditStatus.SAFE,
        requires_human_review=False,
        reason="No policy violations detected."
    )
