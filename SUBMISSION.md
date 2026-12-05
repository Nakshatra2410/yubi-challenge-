# Yubi Engineering Campus Challenge

## Problem 4: AI Voice Agent Safety & Invariant Verification

### Project: VoxGuard

**Candidate Name:** Duvvi Nakshatra Maanasa

**Roll Number:** 23BCE9549

**GitHub Repository:** https://github.com/Nakshatra2410/yubi-challenge-

**Frozen Commit SHA:** 5d74c424885180455954699363a86deab14604df

---

## 1. Problem Definition

Voice-based AI agents interact with users and may encounter unsafe instructions, sensitive information requests, threats, or misleading statements. Detecting such behavior accurately is challenging because keyword matching alone cannot understand context, negation, or user intent.

VoxGuard addresses this problem by analyzing voice call transcripts, identifying policy violations, and flagging uncertain cases for human review.

## 2. Proposed Approach

VoxGuard uses a hybrid architecture combining deterministic rule-based detection and semantic AI analysis.

1. **Rule-based detection:** Identifies predefined violations such as OTP/password requests and threatening language.
2. **Semantic analysis:** Uses the Groq API with the `openai/gpt-oss-safeguard-20b` model to understand ambiguous language.
3. **Decision engine:** Produces one of three outcomes: `SAFE`, `UNSAFE`, or `REVIEW_REQUIRED`.
4. **Human review:** Low-confidence semantic results (below 0.80) are flagged for further review.
5. **Persistence:** Stores calls, audits, policies, and violations in PostgreSQL.

Deterministic violations always take priority and cannot be overridden by semantic AI results.

## 3. Engineering Implementation

The application is developed using Python, FastAPI, SQLAlchemy, and PostgreSQL.

- **API layer:** Provides endpoints for submitting transcripts, checking application health, and retrieving calls and audits.
- **Detection engine:** Separates deterministic policy rules from semantic analysis.
- **Audit service:** Coordinates detection, decision-making, and database persistence.
- **Database layer:** Uses relational tables and foreign-key relationships to maintain audit traceability.
- **Containerization:** Docker and Docker Compose provide a reproducible application and database environment.

The implementation also handles duplicate external call IDs and uses automated tests to verify API behavior, detection logic, persistence, and safety-related edge cases.

## 4. Performance and Validation

The deterministic detector was benchmarked using 10,000 transcripts across five runs.

| Metric | Result |
|---|---:|
| Average execution time | 0.3513 seconds |
| Throughput | 28,464.44 transcripts/second |
| Average processing time | 0.0351 ms/transcript |
| Stress-test transcript size | 1,950,029 characters |
| Stress-test detection time | 0.6074 seconds |

These measurements cover deterministic detection and exclude external AI API latency.

The automated test suite contains 33 passing tests covering policy detection, semantic analysis, API behavior, audit persistence, and edge cases.

## 5. AI Assistance Audit Log

AI assistance was used for implementation guidance, debugging, test-case development, and documentation.

**Example of flawed AI-assisted output:**

An initial detection approach relied too heavily on keyword matching and could incorrectly flag warning statements containing sensitive terms, such as instructions telling users never to share OTPs.

**Diagnosis:** Keyword matching alone cannot reliably distinguish a harmful request from a safety warning.

**Correction:** The detection logic was refined to account for negation and ambiguous language. Ambiguous cases were routed to semantic analysis, and regression tests were added to check the behavior.

AI-generated suggestions were reviewed and validated through code inspection, manual API testing, and automated tests.

## 6. Limitations and Future Improvements

- Semantic analysis depends on external API availability.
- Current deterministic rules cover a defined set of policy violations.
- Human review is still necessary for uncertain cases.
- Authentication and authorization are not yet implemented.

Future improvements include expanding policy coverage, introducing authenticated access, and evaluating performance across larger and more diverse transcript datasets.

---

**Project Name:** VoxGuard

**Problem ID:** Problem 4