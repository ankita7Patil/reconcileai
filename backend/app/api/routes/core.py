from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, Response, UploadFile
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from backend.app.database.session import get_db
from backend.app.models import AuditLog, BankTransaction, ExceptionRecord, Invoice, Payment, ReconciliationResult, Settlement
from backend.app.models.finance import AIInvestigation, ReviewDecision
from backend.app.schemas.api import AssistantRequest, ReviewRequest
from backend.app.services.demo_service import run_full_demo
from backend.app.services.evaluation_service import evaluate_against_ground_truth
from backend.app.services.ingestion_service import import_csv, load_demo_dataset, preview_kind
from backend.app.services.reconciliation_service import ReconciliationService
from backend.app.services.audit_service import log_event


router = APIRouter(prefix="/api")
service = ReconciliationService()
ROOT = Path(__file__).resolve().parents[4]
DATA_DIR = ROOT / "data" / "demo"
GROUND_TRUTH = DATA_DIR / "ground_truth.json"


def _upload(kind: str, file: UploadFile, db: Session) -> dict:
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are accepted.")
    try:
        import_result = import_csv(db, kind, file.file.read(), replace=True)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    # Auto-run reconciliation so dashboard updates immediately after upload
    reconciliation = service.run(db, investigate=True)
    return {"import": import_result, "reconciliation": reconciliation}


@router.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "ReconcileAI"}


@router.get("/status")
def status(db: Session = Depends(get_db)) -> dict:
    """Return record counts for each table — useful to verify CSV uploads."""
    return {
        "payments": db.scalar(select(func.count()).select_from(Payment)) or 0,
        "settlements": db.scalar(select(func.count()).select_from(Settlement)) or 0,
        "invoices": db.scalar(select(func.count()).select_from(Invoice)) or 0,
        "bank_transactions": db.scalar(select(func.count()).select_from(BankTransaction)) or 0,
        "reconciliation_results": db.scalar(select(func.count()).select_from(ReconciliationResult)) or 0,
        "exceptions": db.scalar(select(func.count()).select_from(ExceptionRecord)) or 0,
    }


@router.post("/clear")
def clear_all(db: Session = Depends(get_db)) -> dict:
    """Delete all data from every table. Use before uploading fresh CSV files."""
    for model in [ReviewDecision, AIInvestigation, ExceptionRecord, ReconciliationResult,
                  BankTransaction, Invoice, Settlement, Payment, AuditLog]:
        db.execute(delete(model))
    db.commit()
    log_event(db, "all_data_cleared", "system", "all", "All tables cleared by user.")
    db.commit()
    return {"cleared": True, "message": "All data cleared. You can now upload fresh CSV files."}


@router.post("/upload/payments")
def upload_payments(file: UploadFile = File(...), db: Session = Depends(get_db)) -> dict:
    return _upload("payments", file, db)


@router.post("/upload/settlements")
def upload_settlements(file: UploadFile = File(...), db: Session = Depends(get_db)) -> dict:
    return _upload("settlements", file, db)


@router.post("/upload/invoices")
def upload_invoices(file: UploadFile = File(...), db: Session = Depends(get_db)) -> dict:
    return _upload("invoices", file, db)


@router.post("/upload/bank")
def upload_bank(file: UploadFile = File(...), db: Session = Depends(get_db)) -> dict:
    return _upload("bank", file, db)


@router.post("/demo/load")
def load_demo(db: Session = Depends(get_db)) -> dict:
    if not GROUND_TRUTH.exists():
        raise HTTPException(status_code=404, detail="Demo dataset not found. Run data/generate_dataset.py first.")
    return load_demo_dataset(db, DATA_DIR)


@router.post("/demo/run")
def full_demo(db: Session = Depends(get_db)) -> dict:
    if not GROUND_TRUTH.exists():
        raise HTTPException(status_code=404, detail="Demo dataset not found. Run data/generate_dataset.py first.")
    return run_full_demo(db, DATA_DIR)


@router.get("/data/preview/{kind}")
def data_preview(kind: str, db: Session = Depends(get_db)) -> dict:
    if kind not in {"payments", "settlements", "invoices", "bank"}:
        raise HTTPException(status_code=404, detail="Unknown data kind.")
    return preview_kind(db, kind)


@router.post("/reconcile")
def reconcile(db: Session = Depends(get_db)) -> dict:
    return service.run(db, investigate=True)


@router.get("/dashboard")
def dashboard(db: Session = Depends(get_db)) -> dict:
    return service.dashboard(db)


@router.get("/transactions")
def transactions(search: str | None = None, status: str | None = None, db: Session = Depends(get_db)) -> list[dict]:
    return service.transactions(db, search=search, status=status)


@router.get("/transactions/{transaction_id}")
def transaction(transaction_id: str, db: Session = Depends(get_db)) -> dict:
    try:
        return service.transaction_detail(db, transaction_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/exceptions")
def exceptions(db: Session = Depends(get_db)) -> list[dict]:
    return service.exceptions(db)


@router.get("/exceptions/{exception_id}")
def exception_detail(exception_id: int, db: Session = Depends(get_db)) -> dict:
    item = next((row for row in service.exceptions(db) if row["id"] == exception_id), None)
    if not item:
        raise HTTPException(status_code=404, detail="Exception not found.")
    return item


@router.post("/exceptions/{exception_id}/investigate")
def investigate(exception_id: int, db: Session = Depends(get_db)) -> dict:
    try:
        item = service.agent.investigate_exception(db, exception_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return service._investigation_dict(item)


@router.post("/review/{exception_id}")
def review(exception_id: int, body: ReviewRequest, db: Session = Depends(get_db)) -> dict:
    try:
        return service.review(db, exception_id, body.decision, body.note, reviewer=body.reviewer)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/audit-log")
def audit_log(db: Session = Depends(get_db)) -> list[dict]:
    rows = db.scalars(select(AuditLog).order_by(AuditLog.timestamp.desc()).limit(500)).all()
    return [service._audit_dict(row) for row in rows]


@router.post("/assistant")
def assistant(body: AssistantRequest, db: Session = Depends(get_db)) -> dict:
    history_list = [item.model_dump() for item in body.history] if body.history else None
    return service.ask(db, body.question, history=history_list)


@router.get("/metrics/evaluation")
def evaluation(db: Session = Depends(get_db)) -> dict:
    if not GROUND_TRUTH.exists():
        raise HTTPException(status_code=404, detail="Ground truth file not found.")
    return evaluate_against_ground_truth(db, GROUND_TRUTH)


@router.get("/export/reconciliation")
def export_reconciliation(db: Session = Depends(get_db)) -> Response:
    log_event(db, "export_generated", "reconciliation", "csv", "Reconciliation CSV report exported.")
    db.commit()
    content = service.export_csv(service.transactions(db))
    return Response(content, media_type="text/csv", headers={"Content-Disposition": "attachment; filename=reconciliation_report.csv"})


@router.get("/export/exceptions")
def export_exceptions(db: Session = Depends(get_db)) -> Response:
    log_event(db, "export_generated", "exceptions", "csv", "Exceptions CSV report exported.")
    db.commit()
    content = service.export_csv(service.exceptions(db))
    return Response(content, media_type="text/csv", headers={"Content-Disposition": "attachment; filename=exception_report.csv"})


@router.get("/export/audit-log")
def export_audit_log(db: Session = Depends(get_db)) -> Response:
    # Get rows first, then log event, otherwise the export contains the export event itself (which is fine, but let's be clean)
    rows = db.scalars(select(AuditLog).order_by(AuditLog.timestamp.asc())).all()
    log_event(db, "export_generated", "audit_log", "csv", "Audit log CSV report exported.")
    db.commit()
    content = service.export_csv([service._audit_dict(row) for row in rows])
    return Response(content, media_type="text/csv", headers={"Content-Disposition": "attachment; filename=audit_log.csv"})


@router.get("/export/summary")
def export_summary(db: Session = Depends(get_db)) -> Response:
    log_event(db, "export_generated", "summary", "json", "Summary JSON report exported.")
    db.commit()
    return Response(service.summary_json(db), media_type="application/json", headers={"Content-Disposition": "attachment; filename=summary_report.json"})
