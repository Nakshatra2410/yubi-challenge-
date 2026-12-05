# VoxGuard — AI Voice Agent Safety & Invariant Verification

VoxGuard is an AI-assisted voice agent safety auditing system that analyzes call transcripts, detects policy violations, and flags potentially unsafe interactions for human review.

## 1. Architecture

VoxGuard uses a hybrid detection architecture combining deterministic rule-based detection and semantic AI analysis.

### Execution flow

1. A voice call transcript is submitted through the FastAPI endpoint.
2. The policy detector checks the transcript against predefined safety rules.
3. Deterministic violations take priority and cannot be overridden by AI.
4. Ambiguous content is forwarded to the semantic analyzer.
5. The semantic analyzer classifies the content as `SAFE`, `UNSAFE`, or `REVIEW_REQUIRED`.
6. The audit decision and associated records are persisted in PostgreSQL.
7. The API returns the audit result, detected violations, and human-review requirement.

### Technology stack

- **Language:** Python 3.13
- **API:** FastAPI
- **Database:** PostgreSQL
- **ORM:** SQLAlchemy
- **AI integration:** Groq API using an OpenAI-compatible client
- **Testing:** Pytest
- **Containerization:** Docker and Docker Compose

## 2. Project structure

```text
VoxGuard/
├── src/
│   └── voxguard/
│       ├── engine/
│       │   ├── rules.py
│       │   ├── policy_detector.py
│       │   └── semantic_analyzer.py
│       ├── services/
│       │   └── audit_service.py
│       ├── __init__.py
│       ├── base.py
│       ├── database.py
│       ├── models.py
│       ├── schemas.py
│       └── main.py
├── tests/
│   ├── conftest.py
│   ├── test_api.py
│   ├── test_audit_service.py
│   ├── test_policy_detector.py
│   └── test_semantic_analyzer.py
├── scripts/
│   └── benchmark_detector.py
├── README.md
├── SUBMISSION.md
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env                  # Local only; not committed
├── .dockerignore
└── .gitignore
```

## 3. Configuration

Create a `.env` file in the project root:

```env
DB_USER=your_database_user
DB_PASSWORD=your_database_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=voxguard_db

GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-safeguard-20b
```

Keep credentials private. Never commit `.env` to Git.

## 4. Run locally

Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Set the Python source path:

```powershell
$env:PYTHONPATH="src"
```

Start the API:

```powershell
uvicorn voxguard.main:app --reload
```

Open the interactive API documentation:

http://localhost:8000/docs

## 5. Run using Docker

Ensure Docker Desktop is running.

Start the application and PostgreSQL database:

```powershell
docker compose up --build -d
```

Check container status:

```powershell
docker compose ps
```

Check application logs:

```powershell
docker compose logs app
```

Check application health:

http://localhost:8000/health

Stop the containers:

```powershell
docker compose down
```

## 6. API endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Checks application and database health |
| POST | `/calls/audit` | Submits and audits a call transcript |
| GET | `/calls/{call_id}` | Retrieves a call using its external call ID |
| GET | `/audits/{audit_id}` | Retrieves an audit and its violations |

Interactive documentation is available at `/docs`.

## 7. Testing

Run the automated test suite:

```powershell
$env:PYTHONPATH="src"
pytest -v
```

The test suite covers API behavior, audit persistence, policy detection, semantic classification, duplicate calls, and safety-related edge cases.

## 8. Performance benchmark

Run:

```powershell
$env:PYTHONPATH="src"
python scripts/benchmark_detector.py
```

Recorded deterministic detector benchmark:

| Metric | Result |
|---|---:|
| Transcripts per run | 10,000 |
| Number of runs | 5 |
| Average execution time | 0.3513 seconds |
| Throughput | 28,464.44 transcripts/second |
| Average processing time | 0.0351 ms/transcript |
| Large transcript size | 1,950,029 characters |
| Large transcript detection time | 0.6074 seconds |

**Note:** These measurements cover deterministic detection and exclude remote semantic AI API latency.

## 9. Safety and reliability

- Deterministic policy violations take precedence over semantic AI results.
- Ambiguous language is routed for semantic analysis.
- Low-confidence or unavailable semantic analysis results require human review.
- Audit records and detected violations are persisted for traceability.
- Duplicate external call IDs are rejected.
- Automated tests cover important safety and edge-case behavior.

## 10. Current limitations

- Semantic analysis depends on an external Groq API connection.
- The current policy rules cover a defined set of safety violations and may require extension for new threat categories.
- Human review remains necessary for ambiguous or uncertain cases.
- API authentication and authorization are not currently implemented.

---

**Project:** VoxGuard  
**Problem:** Problem 4 — AI Voice Agent Safety & Invariant VerificationREAD