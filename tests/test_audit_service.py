
import pytest

from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError

from voxguard.models import Call, Audit, Violation
from voxguard.services.audit_service import audit_call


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


def test_ambiguous_call_requires_review(db_session):
    result = audit_call(
        db_session,
        "CALL-003",
        "I think the agent may be misleading the customer."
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
