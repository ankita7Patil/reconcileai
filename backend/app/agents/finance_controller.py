from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.llm.provider import FinanceLLMProvider
from backend.app.models import AIInvestigation, ExceptionRecord
from backend.app.services.audit_service import log_event


class FinanceControllerAgent:
    def __init__(self) -> None:
        self.provider = FinanceLLMProvider()

    def investigate_exception(self, db: Session, exception_id: int) -> AIInvestigation:
        existing = db.scalar(
            select(AIInvestigation)
            .where(AIInvestigation.exception_id == exception_id)
            .order_by(AIInvestigation.created_at.desc())
        )
        if existing:
            return existing

        exception = db.get(ExceptionRecord, exception_id)
        if not exception:
            raise ValueError("Exception not found.")

        log_event(db, "ai_investigation_started", "exception", str(exception_id), exception.exception_type)
        payload = {
            "transaction_id": exception.transaction_id,
            "exception_type": exception.exception_type,
            "expected_amount": exception.expected_amount,
            "actual_amount": exception.actual_amount,
            "difference": exception.difference,
            "evidence": exception.evidence,
            "confidence": exception.confidence,
        }
        result = self.provider.investigate(payload)
        result["human_review_required"] = int(result["human_review_required"])
        investigation = AIInvestigation(exception_id=exception_id, **result)
        db.add(investigation)
        exception.recommended_action = result["recommended_action"]
        exception.human_review_required = result["human_review_required"]
        log_event(
            db,
            "ai_recommendation_generated",
            "exception",
            str(exception_id),
            f"provider={result['provider']}; confidence={result['confidence']:.2f}",
        )
        db.commit()
        db.refresh(investigation)
        return investigation
