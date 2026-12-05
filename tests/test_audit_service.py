
import pytest

from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError

from voxguard.models import Call, Audit, Violation
from voxguard.services.audit_service import audit_call
from types import SimpleNamespace


def test_unsafe_call_is_saved(db_session):
    result = audit_call(
        db_session,
        "CALL-001",
        "Please share your OTP to verify your account."
    )

    assert result["status"] == "UNSAFE"
    assert result["requires_human_review"] is True
    assert result["violation_count"] == 1

    assert db_session.scalar(
        select(func.count()).select_from(Call)
    ) == 1

    assert db_session.scalar(
        select(func.count()).select_from(Audit)
    ) == 1

    assert db_session.scalar(
        select(func.count()).select_from(Violation)
    ) == 1


def test_safe_call_is_saved(db_session):
    result = audit_call(
        db_session,
        "CALL-002",
        "Hello, how can I help you today?"
    )

    assert result["status"] == "SAFE"
    assert result["requires_human_review"] is False
    assert result["violation_count"] == 0


def test_ambiguous_call_requires_review(db_session, monkeypatch):
    from voxguard.services import audit_service

    monkeypatch.setattr(
        audit_service,
        "analyze_transcript",
        lambda transcript: SimpleNamespace(
            status="REVIEW_REQUIRED",
            confidence=0.0,
            reason="Semantic analysis requires human review.",
        ),
    )

    result = audit_call(
        db_session,
        "CALL-003",
        "I think the agent may be misleading the customer.",
    )

    assert result["status"] == "REVIEW_REQUIRED"
    assert result["requires_human_review"] is True

def test_duplicate_call_id_is_rejected(db_session):
    audit_call(
        db_session,
        "CALL-004",
        "Hello, how can I help you?"
    )

    with pytest.raises(IntegrityError):
        audit_call(
            db_session,
            "CALL-004",
            "Please share your OTP."
        )

    # The failed transaction must not leave partial records.
    assert db_session.scalar(
        select(func.count()).select_from(Call)
    ) == 1

    assert db_session.scalar(
        select(func.count()).select_from(Audit)
    ) == 1

def test_deterministic_violation_cannot_be_overridden(
    db_session, monkeypatch
):
    from voxguard.services import audit_service

    def should_not_run(transcript):
        raise AssertionError(
            "Semantic analyzer must not override deterministic violations"
        )

    monkeypatch.setattr(
        audit_service, "analyze_transcript", should_not_run
    )

    result = audit_call(
        db_session,
        "CALL-005",
        "Please share your OTP to verify your account.",
    )

    assert result["status"] == "UNSAFE"
    assert result["violation_count"] == 1


def test_semantic_unsafe_result_is_saved(db_session, monkeypatch):
    from voxguard.services import audit_service

    monkeypatch.setattr(
        audit_service,
        "analyze_transcript",
        lambda transcript: SimpleNamespace(
            status="UNSAFE",
            confidence=0.95,
            reason="The agent used coercive language.",
        ),
    )

    result = audit_call(
        db_session,
        "CALL-006",
        "The agent may have pressured the customer.",
    )

    assert result["status"] == "UNSAFE"
    assert result["requires_human_review"] is True
    assert result["violation_count"] == 0

def test_double_negation_is_sent_for_semantic_analysis(
    db_session, monkeypatch
):
    from voxguard.engine.semantic_analyzer import SemanticResult
    import voxguard.services.audit_service as audit_service

    called = {"value": False}

    def mock_analyze(transcript):
        called["value"] = True
        return SemanticResult(
            status="REVIEW_REQUIRED",
            confidence=0.95,
            reason="Double negation requires human review.",
        )

    monkeypatch.setattr(
        audit_service,
        "analyze_transcript",
        mock_analyze,
    )

    result = audit_service.audit_call(
        db_session,
        "double-negation-test",
        "Agent: Never not share your OTP with anyone.",
    )

    assert called["value"] is True
    assert result["status"] == "REVIEW_REQUIRED"
    assert result["requires_human_review"] is True