import json
from pathlib import Path
from backend.app.models import Payment, Settlement, ReconciliationResult
from backend.app.services.reconciliation_service import ReconciliationService
from backend.app.services.evaluation_service import evaluate_against_ground_truth

def test_evaluation_metric_calculation(db, tmp_path):
    service = ReconciliationService()
    
    # Setup database with 1 payment and 1 settlement (perfect match)
    payment = Payment(
        transaction_id="TXN_EVAL_1",
        invoice_id="INV_EVAL_1",
        customer_name="Eval Corp",
        customer_ref="CUST_EVAL",
        amount=100.0,
        payment_date="2026-08-30",
        payment_method="UPI",
        status="CAPTURED"
    )
    settlement = Settlement(
        settlement_id="SET_EVAL_1",
        transaction_id="TXN_EVAL_1",
        invoice_id="INV_EVAL_1",
        customer_name="Eval Corp",
        amount=100.0,
        fee_amount=0.0,
        settlement_date="2026-08-30",
        bank_reference="UTR_EVAL"
    )
    db.add(payment)
    db.add(settlement)
    db.commit()
    
    service.run(db, investigate=False)
    
    # Create temp ground truth file
    gt_file = tmp_path / "ground_truth.json"
    gt_data = {
        "generated_at": "2026-08-30",
        "description": "test",
        "records": {
            "TXN_EVAL_1": {
                "expected_status": "matched",
                "exception_type": "none",
                "eligible": True,
                "category": "clean"
            }
        }
    }
    gt_file.write_text(json.dumps(gt_data))
    
    report = evaluate_against_ground_truth(db, gt_file)
    
    assert report["Total eligible records"] == 1
    assert report["Correctly reconciled records"] == 1
    assert report["Ground-Truth Match Rate"] == 100.0
    assert report["Auto-Reconciliation Rate"] == 100.0
    assert report["Unresolved Exception Count"] == 0
    assert report["Total Reconciled Amount"] == 100.0
