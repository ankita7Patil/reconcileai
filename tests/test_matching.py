from backend.app.models import Payment, Settlement, Invoice, ReconciliationResult
from backend.app.services.reconciliation_service import ReconciliationService

def test_exact_transaction_matching(db):
    service = ReconciliationService()
    
    # 1. Exact transaction ID match
    payment = Payment(
        transaction_id="TXN_EXACT_1",
        invoice_id="INV_EXACT_1",
        customer_name="Test Corp",
        customer_ref="CUST1",
        amount=1000.0,
        payment_date="2026-08-30",
        payment_method="UPI",
        status="CAPTURED"
    )
    settlement = Settlement(
        settlement_id="SET_EXACT_1",
        transaction_id="TXN_EXACT_1",
        invoice_id="INV_EXACT_1",
        customer_name="Test Corp",
        amount=1000.0,
        fee_amount=0.0,
        settlement_date="2026-08-31",
        bank_reference="UTR1"
    )
    db.add(payment)
    db.add(settlement)
    db.commit()
    
    res = service.run(db, investigate=False)
    assert res["summary"]["successfully_matched"] == 1
    
    result = db.query(ReconciliationResult).filter_by(transaction_id="TXN_EXACT_1").first()
    assert result is not None
    assert result.status == "matched"
    assert result.confidence == 1.0
    assert result.auto_reconciled == 1

def test_invoice_id_matching(db):
    service = ReconciliationService()
    
    # Matching by Invoice ID when transaction ID differs
    payment = Payment(
        transaction_id="TXN_INV_P",
        invoice_id="INV_SHARED_1",
        customer_name="Test Corp",
        customer_ref="CUST1",
        amount=1500.0,
        payment_date="2026-08-30",
        payment_method="UPI",
        status="CAPTURED"
    )
    invoice = Invoice(
        invoice_id="INV_SHARED_1",
        transaction_id="TXN_INV_P",
        customer_name="Test Corp",
        amount=1500.0,
        invoice_date="2026-08-28",
        due_date="2026-09-05"
    )
    settlement = Settlement(
        settlement_id="SET_INV_S",
        transaction_id="TXN_DIFFERENT",
        invoice_id="INV_SHARED_1",
        customer_name="Test Corp",
        amount=1500.0,
        fee_amount=0.0,
        settlement_date="2026-08-31",
        bank_reference="UTR2"
    )
    db.add(payment)
    db.add(invoice)
    db.add(settlement)
    db.commit()
    
    res = service.run(db, investigate=False)
    assert res["summary"]["successfully_matched"] == 1
    
    result = db.query(ReconciliationResult).filter_by(transaction_id="TXN_INV_P").first()
    assert result.status == "matched"
    assert result.match_type == "Exact Invoice ID"

def test_amount_and_customer_matching(db):
    service = ReconciliationService()
    
    # Matching by exact amount and customer name when IDs don't match
    payment = Payment(
        transaction_id="TXN_AMT_P",
        invoice_id="INV_OTHER",
        customer_name="Unique Customer",
        customer_ref="CUST2",
        amount=2500.0,
        payment_date="2026-08-30",
        payment_method="UPI",
        status="CAPTURED"
    )
    settlement = Settlement(
        settlement_id="SET_AMT_S",
        transaction_id="TXN_AMT_S",
        invoice_id="INV_DIFFERENT",
        customer_name="Unique Customer",
        amount=2500.0,
        fee_amount=0.0,
        settlement_date="2026-08-31",
        bank_reference="UTR3"
    )
    db.add(payment)
    db.add(settlement)
    db.commit()
    
    res = service.run(db, investigate=False)
    assert res["summary"]["successfully_matched"] == 1
    
    result = db.query(ReconciliationResult).filter_by(transaction_id="TXN_AMT_P").first()
    assert result.status == "matched"
    assert result.match_type == "Exact Amount + Customer"
