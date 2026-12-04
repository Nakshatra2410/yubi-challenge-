
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from voxguard.database import SessionLocal
from voxguard.models import Call, Audit, Violation
from voxguard.services.audit_service import audit_call
from voxguard.schemas import AuditRequest, AuditResponse


app = FastAPI(
    title="VoxGuard",
    description="AI-powered voice agent safety and invariant verification",
    version="1.0.0",
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "healthy", "database": "connected"}
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database connection unavailable",
        )


@app.post("/calls/audit", response_model=AuditResponse)
def create_audit(
    request: AuditRequest,
    db: Session = Depends(get_db),
):
    try:
        return audit_call(
            db=db,
            external_call_id=request.external_call_id,
            transcript=request.transcript,
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="A call with this external_call_id already exists.",
        )


@app.get("/calls/{call_id}")
def get_call(call_id: str, db: Session = Depends(get_db)):
    call = db.scalar(
        select(Call).where(Call.external_call_id == call_id)
    )

    if call is None:
        raise HTTPException(status_code=404, detail="Call not found")

    return {
        "call_id": call.id,
        "external_call_id": call.external_call_id,
        "transcript": call.transcript,
        "created_at": call.created_at,
    }


@app.get("/audits/{audit_id}")
def get_audit(audit_id: int, db: Session = Depends(get_db)):
    audit = db.get(Audit, audit_id)

    if audit is None:
        raise HTTPException(status_code=404, detail="Audit not found")

    violations = db.scalars(
        select(Violation).where(Violation.audit_id == audit_id)
    ).all()

    return {
        "audit_id": audit.id,
        "call_id": audit.call_id,
        "status": audit.status,
        "audited_at": audit.audited_at,
        "violation_count": len(violations),
        "violations": [
            {
                "violation_id": item.id,
                "policy_id": item.policy_id,
                "severity": item.severity,
                "evidence": item.evidence,
            }
            for item in violations
        ],
    }
