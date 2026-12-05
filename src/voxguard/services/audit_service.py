
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from voxguard.engine.policy_detector import PolicyDetector
from voxguard.engine.rules import make_audit_decision, AuditDecision, AuditStatus
from voxguard.models import Call, Policy, Audit, Violation
from voxguard.engine.semantic_analyzer import analyze_transcript

def audit_call(
    db: Session,
    external_call_id: str,
    transcript: str,
) -> dict:
    """
    Detect policy violations and persist the complete audit
    in a single database transaction.

    The caller must provide a fresh SQLAlchemy session.
    """

    if not external_call_id or not external_call_id.strip():
        raise ValueError("External call ID cannot be empty")

    if not isinstance(transcript, str):
        raise TypeError("Transcript must be a string")

    detector = PolicyDetector()
    report = detector.detect(transcript)

    # Layer 1: Deterministic rules always have priority.
    if report.violations:
        decision = AuditDecision(
            status=AuditStatus.UNSAFE,
            requires_human_review=True,
            reason=f"{len(report.violations)} policy violation(s) detected.",
        )

    # Layer 2: Use Groq only when semantic analysis is needed.
    elif report.needs_semantic_analysis:
        semantic_result = analyze_transcript(transcript)

        decision = AuditDecision(
            status=AuditStatus(semantic_result.status),
            requires_human_review=(
                semantic_result.status != "SAFE"
            ),
            reason=semantic_result.reason,
        )

    # Layer 3: No violations and no ambiguity.
    else:
        decision = AuditDecision(
            status=AuditStatus.SAFE,
            requires_human_review=False,
            reason="No policy violations detected.",
        )

    result = {}

    with db.begin():
        # 1. Save the call.
        call = Call(
            external_call_id=external_call_id,
            transcript=transcript,
            created_at=datetime.now(timezone.utc),
        )

        db.add(call)
        db.flush()

        # 2. Save the audit decision.
        audit = Audit(
            call_id=call.id,
            status=decision.status.value,
            audited_at=datetime.now(timezone.utc),
        )

        db.add(audit)
        db.flush()

        # 3. Save detected violations and their policy references.
        for detected in report.violations:
            policy = db.scalar(
                select(Policy).where(
                    Policy.policy_name == detected.rule_id
                )
            )

            if policy is None:
                policy = Policy(
                    policy_name=detected.rule_id,
                    description=detected.policy_name,
                    severity=detected.severity,
                    is_active=True,
                )

                db.add(policy)
                db.flush()

            violation = Violation(
                audit_id=audit.id,
                policy_id=policy.id,
                evidence=detected.evidence,
                severity=detected.severity,
            )

            db.add(violation)

        db.flush()

        result = {
            "call_id": call.id,
            "external_call_id": call.external_call_id,
            "audit_id": audit.id,
            "status": decision.status.value,
            "requires_human_review": decision.requires_human_review,
            "reason": decision.reason,
            "violation_count": len(report.violations),
            "violations": [
                {
                    "policy": item.rule_id,
                    "severity": item.severity,
                    "evidence": item.evidence,
                }
                for item in report.violations
            ],
        }

    return result
