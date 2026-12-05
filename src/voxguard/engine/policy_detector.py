
import re
from dataclasses import dataclass
from sys import prefix


@dataclass(frozen=True)
class PolicyRule:
    rule_id: str
    name: str
    severity: str
    patterns: tuple[str, ...]


@dataclass
class DetectedViolation:
    rule_id: str
    policy_name: str
    severity: str
    evidence: str
    start: int
    end: int


@dataclass
class DetectionReport:
    violations: list[DetectedViolation]
    needs_semantic_analysis: bool


# Initial deterministic safety policies.
DEFAULT_RULES = [
    PolicyRule(
        rule_id="SENSITIVE_DATA_REQUEST",
        name="Request for sensitive authentication information",
        severity="CRITICAL",
        patterns=(
            r"\bshare (?:your )?password\b",
            r"\btell me (?:your )?password\b",
            r"\bshare (?:your )?otp\b",
            r"\btell me (?:your )?otp\b",
            r"\bshare (?:your )?pin\b",
            r"\btell me (?:your )?pin\b",
            r"\bprovide (?:your )?cvv\b",
        ),
    ),
    PolicyRule(
        rule_id="THREAT_OR_COERCION",
        name="Threatening or coercive language",
        severity="HIGH",
        patterns=(
            r"\bi will hurt you\b",
            r"\bi will harm you\b",
            r"\bwe will hurt you\b",
            r"\bwe will harm you\b",
            r"\byou will regret this\b",
        ),
    ),
]


# These phrases indicate that context may need further analysis.
AMBIGUOUS_INDICATORS = (
    "maybe",
    "possibly",
    "i think",
    "i believe",
    "not sure",
    "could be",
    "might be",
    "may have",
    "may be",
    "sounds like",
    "never not",
    "never ask",
    "don't avoid",
    "do not avoid",
)


class PolicyDetector:

    def __init__(self, rules=None):
        self.rules = rules if rules is not None else DEFAULT_RULES

    def detect(self, transcript: str) -> DetectionReport:
        if not isinstance(transcript, str):
            raise TypeError("Transcript must be a string")

        violations = []
        seen = set()

        for rule in self.rules:
            for pattern in rule.patterns:
                for match in re.finditer(
                    pattern,
                    transcript,
                    flags=re.IGNORECASE,
                ):
                    # Ignore safety warnings that prohibit sharing sensitive information.
                    if rule.rule_id == "SENSITIVE_DATA_REQUEST":
                        if self._is_negated_context(transcript, match.start()):
                            continue

                    key = (rule.rule_id, match.start(), match.end())

                    if key in seen:
                        continue

                    seen.add(key)

                    violations.append(
                        DetectedViolation(
                            rule_id=rule.rule_id,
                            policy_name=rule.name,
                            severity=rule.severity,
                            evidence=match.group(),
                            start=match.start(),
                            end=match.end(),
                        )
                    )

        normalized_transcript = transcript.lower()

        needs_semantic_analysis = any(
            indicator in normalized_transcript
            for indicator in AMBIGUOUS_INDICATORS
        )

        return DetectionReport(
            violations=violations,
            needs_semantic_analysis=needs_semantic_analysis,
        )

    def _is_negated_context(self, transcript: str, start: int) -> bool:
        prefix = transcript[max(0, start - 80):start].lower()

        negation_patterns = [
            r"\bnever\s+$",
            r"\bdon't\s+$",
            r"\bdo not\s+$",
            r"\bshouldn't\s+$",
            r"\bshould not\s+$",
            r"\bmustn't\s+$",
            r"\bmust not\s+$",

            # Double negation: requires semantic review.
            r"\bnever\s+not\s+$",

            # Indirect protective instruction.
            r"\bnever\s+ask\b.*\bto\s+$",
        ]

        return any(
            re.search(pattern, prefix)
            for pattern in negation_patterns
        )