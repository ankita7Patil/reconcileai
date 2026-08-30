from datetime import datetime, timezone
from sqlalchemy import DateTime, Float, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.database.session import Base


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)


class Payment(Base, TimestampMixin):
    __tablename__ = "payments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    transaction_id: Mapped[str] = mapped_column(String(64), index=True)
    invoice_id: Mapped[str] = mapped_column(String(64), index=True)
    customer_name: Mapped[str] = mapped_column(String(160), index=True)
    customer_ref: Mapped[str] = mapped_column(String(64), index=True)
    amount: Mapped[float] = mapped_column(Float)
    payment_date: Mapped[str] = mapped_column(String(20), index=True)
    payment_method: Mapped[str] = mapped_column(String(32), index=True)
    status: Mapped[str] = mapped_column(String(32), default="CAPTURED")


class Settlement(Base, TimestampMixin):
    __tablename__ = "settlements"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    settlement_id: Mapped[str] = mapped_column(String(64), index=True)
    transaction_id: Mapped[str] = mapped_column(String(64), index=True)
    invoice_id: Mapped[str] = mapped_column(String(64), index=True)
    customer_name: Mapped[str] = mapped_column(String(160), index=True)
    amount: Mapped[float] = mapped_column(Float)
    fee_amount: Mapped[float] = mapped_column(Float, default=0)
    settlement_date: Mapped[str] = mapped_column(String(20), index=True)
    bank_reference: Mapped[str] = mapped_column(String(80), index=True)


class Invoice(Base, TimestampMixin):
    __tablename__ = "invoices"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    invoice_id: Mapped[str] = mapped_column(String(64), index=True)
    transaction_id: Mapped[str] = mapped_column(String(64), index=True)
    customer_name: Mapped[str] = mapped_column(String(160), index=True)
    amount: Mapped[float] = mapped_column(Float)
    invoice_date: Mapped[str] = mapped_column(String(20), index=True)
    due_date: Mapped[str] = mapped_column(String(20), index=True)


class BankTransaction(Base, TimestampMixin):
    __tablename__ = "bank_transactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    bank_id: Mapped[str] = mapped_column(String(64), index=True)
    transaction_id: Mapped[str] = mapped_column(String(64), index=True)
    settlement_id: Mapped[str] = mapped_column(String(64), index=True)
    bank_reference: Mapped[str] = mapped_column(String(80), index=True)
    amount: Mapped[float] = mapped_column(Float)
    bank_date: Mapped[str] = mapped_column(String(20), index=True)
    narration: Mapped[str] = mapped_column(String(255))


class ReconciliationResult(Base, TimestampMixin):
    __tablename__ = "reconciliation_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    transaction_id: Mapped[str] = mapped_column(String(64), index=True)
    status: Mapped[str] = mapped_column(String(64), index=True)
    match_type: Mapped[str] = mapped_column(String(80), index=True)
    confidence: Mapped[float] = mapped_column(Float, index=True)
    payment_id: Mapped[int | None] = mapped_column(ForeignKey("payments.id"), nullable=True)
    settlement_id: Mapped[int | None] = mapped_column(ForeignKey("settlements.id"), nullable=True)
    invoice_id: Mapped[int | None] = mapped_column(ForeignKey("invoices.id"), nullable=True)
    bank_transaction_id: Mapped[int | None] = mapped_column(ForeignKey("bank_transactions.id"), nullable=True)
    expected_amount: Mapped[float] = mapped_column(Float, default=0)
    actual_amount: Mapped[float] = mapped_column(Float, default=0)
    difference: Mapped[float] = mapped_column(Float, default=0)
    evidence: Mapped[str] = mapped_column(Text)
    explanation: Mapped[str] = mapped_column(Text)
    auto_reconciled: Mapped[int] = mapped_column(Integer, default=0, index=True)

    payment = relationship("Payment")
    settlement = relationship("Settlement")
    invoice = relationship("Invoice")
    bank_transaction = relationship("BankTransaction")


class ExceptionRecord(Base, TimestampMixin):
    __tablename__ = "exceptions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    transaction_id: Mapped[str] = mapped_column(String(64), index=True)
    exception_type: Mapped[str] = mapped_column(String(80), index=True)
    severity: Mapped[str] = mapped_column(String(24), index=True)
    confidence: Mapped[float] = mapped_column(Float, index=True)
    expected_amount: Mapped[float] = mapped_column(Float, default=0)
    actual_amount: Mapped[float] = mapped_column(Float, default=0)
    difference: Mapped[float] = mapped_column(Float, default=0)
    evidence: Mapped[str] = mapped_column(Text)
    recommended_action: Mapped[str] = mapped_column(Text)
    human_review_required: Mapped[int] = mapped_column(Integer, default=1, index=True)
    review_status: Mapped[str] = mapped_column(String(32), default="PENDING", index=True)
    result_id: Mapped[int | None] = mapped_column(ForeignKey("reconciliation_results.id"), nullable=True)

    result = relationship("ReconciliationResult")
    investigations = relationship("AIInvestigation", back_populates="exception")


class AIInvestigation(Base, TimestampMixin):
    __tablename__ = "ai_investigations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    exception_id: Mapped[int] = mapped_column(ForeignKey("exceptions.id"), index=True)
    provider: Mapped[str] = mapped_column(String(32), default="fallback")
    question: Mapped[str] = mapped_column(Text, default="")
    analysis: Mapped[str] = mapped_column(Text)
    evidence: Mapped[str] = mapped_column(Text)
    reasoning: Mapped[str] = mapped_column(Text)
    confidence: Mapped[float] = mapped_column(Float)
    recommended_action: Mapped[str] = mapped_column(Text)
    human_review_required: Mapped[int] = mapped_column(Integer, default=1)

    exception = relationship("ExceptionRecord", back_populates="investigations")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)
    actor: Mapped[str] = mapped_column(String(64), default="system", index=True)
    action: Mapped[str] = mapped_column(String(120), index=True)
    entity_type: Mapped[str] = mapped_column(String(64), index=True)
    entity_id: Mapped[str] = mapped_column(String(80), index=True)
    details: Mapped[str] = mapped_column(Text)


class ReviewDecision(Base, TimestampMixin):
    __tablename__ = "review_decisions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    exception_id: Mapped[int] = mapped_column(ForeignKey("exceptions.id"), index=True)
    reviewer: Mapped[str] = mapped_column(String(80), default="demo_reviewer")
    decision: Mapped[str] = mapped_column(String(32), index=True)
    note: Mapped[str] = mapped_column(Text, default="")


Index("ix_payment_transaction_invoice", Payment.transaction_id, Payment.invoice_id)
Index("ix_settlement_transaction_invoice", Settlement.transaction_id, Settlement.invoice_id)
