from backend.app.models import ExceptionRecord, ReviewDecision, AuditLog
from backend.app.services.reconciliation_service import ReconciliationService

def test_manual_review_flow(db):
    service = ReconciliationService()
    
    # Pre-populate an exception record
    exception = ExceptionRecord(
        transaction_id="TXN_REVIEW_1",
        exception_type="amount_mismatch",
        severity="HIGH",
        confidence=0.80,
        expected_amount=100.0,
        actual_amount=80.0,
        difference=20.0,
        evidence="mismatch",
        recommended_action="review",
        human_review_required=1,
        review_status="PENDING"
    )
    db.add(exception)
    db.commit()
    
    # Perform manual review - Approve
    res = service.review(db, exception_id=exception.id, decision="APPROVE", note="Approved after validation", reviewer="test_user")
    assert res["review_status"] == "APPROVE"
    
    # Check ReviewDecision record was created
    decision = db.query(ReviewDecision).filter_by(exception_id=exception.id).first()
    assert decision is not None
    assert decision.decision == "APPROVE"
    assert decision.note == "Approved after validation"
    assert decision.reviewer == "test_user"
    
    # Check AuditLog record was created
    audit = db.query(AuditLog).filter_by(entity_id=str(exception.id), action="manual_review_decision").first()
    assert audit is not None
    assert "APPROVE" in audit.details
    assert audit.actor == "test_user"
