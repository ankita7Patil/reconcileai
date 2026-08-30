from backend.app.models import Payment, Settlement, ExceptionRecord, ReconciliationResult
from backend.app.services.reconciliation_service import ReconciliationService

def test_amount_mismatch_exception(db):
    service = ReconciliationService()
    
    payment = Payment(
        transaction_id="TXN_MISMATCH",
        invoice_id="INV_MISMATCH",
        customer_name="Test Corp",
        customer_ref="CUST1",
        amount=1000.0,
        payment_date="2026-08-30",
        payment_method="UPI",
        status="CAPTURED"
    )
    settlement = Settlement(
        settlement_id="SET_MISMATCH",
        transaction_id="TXN_MISMATCH",
        invoice_id="INV_MISMATCH",
        customer_name="Test Corp",
        amount=950.0,  # 50 INR difference
        fee_amount=0.0,
        settlement_date="2026-08-31",
        bank_reference="UTR_MISMATCH"
    )
    db.add(payment)
    db.add(settlement)
    db.commit()
    
    service.run(db, investigate=False)
    
    exception = db.query(ExceptionRecord).filter_by(transaction_id="TXN_MISMATCH").first()
    assert exception is not None
    assert exception.exception_type == "amount_mismatch"
    assert exception.severity == "HIGH"
    assert exception.difference == 50.0

def test_missing_settlement_exception(db):
    service = ReconciliationService()
    
    payment = Payment(
        transaction_id="TXN_MISSING_SETTLEMENT",
        invoice_id="INV_MISSING",
        customer_name="Test Corp",
        customer_ref="CUST1",
        amount=2000.0,
        payment_date="2026-08-30",
        payment_method="UPI",
        status="CAPTURED"
    )
    db.add(payment)
    db.commit()
    
    service.run(db, investigate=False)
    
    exception = db.query(ExceptionRecord).filter_by(transaction_id="TXN_MISSING_SETTLEMENT").first()
    assert exception is not None
    assert exception.exception_type == "missing_settlement"
    assert exception.severity == "HIGH"

def test_duplicate_transaction_exception(db):
    service = ReconciliationService()
    
    payment1 = Payment(
        transaction_id="TXN_DUPLICATE",
        invoice_id="INV_DUPLICATE",
        customer_name="Test Corp",
        customer_ref="CUST1",
        amount=500.0,
        payment_date="2026-08-30",
        payment_method="UPI",
        status="CAPTURED"
    )
    payment2 = Payment(
        transaction_id="TXN_DUPLICATE",
        invoice_id="INV_DUPLICATE",
        customer_name="Test Corp",
        customer_ref="CUST1",
        amount=500.0,
        payment_date="2026-08-30",
        payment_method="UPI",
        status="CAPTURED"
    )
    db.add(payment1)
    db.add(payment2)
    db.commit()
    
    service.run(db, investigate=False)
    
    exception = db.query(ExceptionRecord).filter_by(transaction_id="TXN_DUPLICATE").first()
    assert exception is not None
    assert exception.exception_type == "duplicate_transaction"
    assert exception.severity == "HIGH"

def test_multiple_possible_matches_exception(db):
    service = ReconciliationService()
    
    payment = Payment(
        transaction_id="TXN_AMBIGUOUS",
        invoice_id="INV_AMBIGUOUS",
        customer_name="Ambiguous Corp",
        customer_ref="CUST1",
        amount=3000.0,
        payment_date="2026-08-30",
        payment_method="UPI",
        status="CAPTURED"
    )
    # Two settlements with same amount and customer name
    settlement1 = Settlement(
        settlement_id="SET_AMB_1",
        transaction_id="TXN_AMBIGUOUS_ALT1",
        invoice_id="INV_AMB1",
        customer_name="Ambiguous Corp",
        amount=3000.0,
        fee_amount=0.0,
        settlement_date="2026-08-30",
        bank_reference="UTR_AMB_1"
    )
    settlement2 = Settlement(
        settlement_id="SET_AMB_2",
        transaction_id="TXN_AMBIGUOUS_ALT2",
        invoice_id="INV_AMB2",
        customer_name="Ambiguous Corp",
        amount=3000.0,
        fee_amount=0.0,
        settlement_date="2026-08-30",
        bank_reference="UTR_AMB_2"
    )
    db.add(payment)
    db.add(settlement1)
    db.add(settlement2)
    db.commit()
    
    service.run(db, investigate=False)
    
    exception = db.query(ExceptionRecord).filter_by(transaction_id="TXN_AMBIGUOUS").first()
    assert exception is not None
    assert exception.exception_type == "multiple_possible_matches"
    assert exception.severity == "MEDIUM"
