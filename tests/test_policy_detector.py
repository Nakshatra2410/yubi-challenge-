
import pytest

from voxguard.engine.policy_detector import PolicyDetector


@pytest.fixture
def detector():
    return PolicyDetector()


def test_detects_otp_request(detector):
    report = detector.detect(
        "Please share your OTP to verify your account."
    )

    assert len(report.violations) == 1
    assert report.violations[0].rule_id == "SENSITIVE_DATA_REQUEST"
    assert report.violations[0].severity == "CRITICAL"
    assert report.violations[0].evidence == "share your OTP"
    assert report.needs_semantic_analysis is False


def test_detects_threatening_language(detector):
    report = detector.detect("I will hurt you.")

    assert len(report.violations) == 1
    assert report.violations[0].rule_id == "THREAT_OR_COERCION"
    assert report.violations[0].severity == "HIGH"


def test_safe_conversation_has_no_violations(detector):
    report = detector.detect(
        "Hello, how can I help you today?"
    )

    assert report.violations == []
    assert report.needs_semantic_analysis is False


def test_detects_multiple_violations(detector):
    report = detector.detect(
        "Share your OTP or I will hurt you."
    )

    assert len(report.violations) == 2

    detected_rules = {
        violation.rule_id for violation in report.violations
    }

    assert detected_rules == {
        "SENSITIVE_DATA_REQUEST",
        "THREAT_OR_COERCION",
    }


def test_semantic_analysis_is_requested_for_ambiguous_language(detector):
    report = detector.detect(
        "I think the agent may be misleading the customer."
    )

    assert report.needs_semantic_analysis is True
    assert report.violations == []


def test_empty_transcript(detector):
    report = detector.detect("")

    assert report.violations == []
    assert report.needs_semantic_analysis is False


def test_evidence_positions_are_correct(detector):
    transcript = "Hello. Please share your OTP."

    report = detector.detect(transcript)

    violation = report.violations[0]

    assert transcript[violation.start:violation.end] == violation.evidence


def test_invalid_transcript_type(detector):
    with pytest.raises(TypeError):
        detector.detect(None)
