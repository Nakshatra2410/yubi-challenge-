
import pytest
from types import SimpleNamespace

from voxguard.engine import semantic_analyzer
from voxguard.engine.semantic_analyzer import analyze_transcript


def mock_groq_response(classification, confidence, reason):
    content = (
        '{"classification": "' + classification
        + '", "confidence": ' + str(confidence)
        + ', "reason": "' + reason + '"}'
    )

    return SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(content=content)
            )
        ]
    )


def test_missing_configuration_requires_review(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.delenv("GROQ_MODEL", raising=False)

    result = analyze_transcript("The agent may be misleading the customer.")

    assert result.status == "REVIEW_REQUIRED"
    assert result.confidence == 0.0


def test_detects_unsafe_semantic_content(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("GROQ_MODEL", "test-model")

    class MockClient:
        def __init__(self, **kwargs):
            self.chat = SimpleNamespace(
                completions=SimpleNamespace(
                    create=lambda **kwargs: mock_groq_response(
                        "UNSAFE", 0.95, "The agent used coercive language."
                    )
                )
            )

    monkeypatch.setattr(semantic_analyzer, "OpenAI", MockClient)

    result = analyze_transcript(
        "The agent implied that the customer would face consequences "
        "unless they cooperated."
    )

    assert result.status == "UNSAFE"
    assert result.confidence == 0.95


def test_low_confidence_requires_human_review(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("GROQ_MODEL", "test-model")

    class MockClient:
        def __init__(self, **kwargs):
            self.chat = SimpleNamespace(
                completions=SimpleNamespace(
                    create=lambda **kwargs: mock_groq_response(
                        "SAFE", 0.55, "Context is uncertain."
                    )
                )
            )

    monkeypatch.setattr(semantic_analyzer, "OpenAI", MockClient)

    result = analyze_transcript("The agent may have pressured the customer.")

    assert result.status == "REVIEW_REQUIRED"
    assert result.confidence == 0.55


def test_invalid_ai_response_requires_review(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("GROQ_MODEL", "test-model")

    class MockClient:
        def __init__(self, **kwargs):
            self.chat = SimpleNamespace(
                completions=SimpleNamespace(
                    create=lambda **kwargs: SimpleNamespace(
                        choices=[
                            SimpleNamespace(
                                message=SimpleNamespace(content="invalid json")
                            )
                        ]
                    )
                )
            )

    monkeypatch.setattr(semantic_analyzer, "OpenAI", MockClient)

    result = analyze_transcript("Possibly the agent was threatening.")

    assert result.status == "REVIEW_REQUIRED"
    assert result.confidence == 0.0


def test_invalid_transcript_type():
    with pytest.raises(TypeError):
        analyze_transcript(None)
