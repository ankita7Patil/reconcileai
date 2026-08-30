import json
import time
from pathlib import Path

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from backend.app.models import ExceptionRecord, ReconciliationResult, Payment


def evaluate_against_ground_truth(db: Session, ground_truth_path: Path) -> dict:
    started = time.perf_counter()
    ground_truth = json.loads(ground_truth_path.read_text(encoding="utf-8"))
    truth_by_tx = ground_truth["records"]
    db_results = db.scalars(select(ReconciliationResult)).all()
    db_exceptions = db.scalars(select(ExceptionRecord)).all()
    results = {item.transaction_id: item for item in db_results}
    exceptions = {item.transaction_id: item for item in db_exceptions}

    eligible = [tx for tx, truth in truth_by_tx.items() if truth["eligible"]]
    correct_reconciled = 0
    for tx in eligible:
        truth = truth_by_tx[tx]
        result = results.get(tx)
        if not result:
            continue
        if truth["expected_status"] == result.status or (
            truth["expected_status"] == "fee_difference" and result.status == "matched_fee_difference"
        ):
            correct_reconciled += 1

    predicted_exception = set(exceptions)
    actual_exception = {tx for tx, truth in truth_by_tx.items() if truth["exception_type"] != "none"}
    true_positive = len(predicted_exception & actual_exception)
    false_positive = len(predicted_exception - actual_exception)
    false_negative = len(actual_exception - predicted_exception)
    true_negative = max(len(truth_by_tx) - true_positive - false_positive - false_negative, 0)
    precision = true_positive / (true_positive + false_positive) if true_positive + false_positive else 1.0
    recall = true_positive / (true_positive + false_negative) if true_positive + false_negative else 1.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0
    total = len(db_results)

    # Calculate additional metrics requested
    payments = db.scalars(select(Payment)).all()
    payment_txs = [p.transaction_id for p in payments]
    duplicate_test_rows = len(payment_txs) - len(set(payment_txs))
    
    true_exceptions = sum(1 for tx, truth in truth_by_tx.items() if truth["exception_type"] != "none")
    unresolved_exceptions = db.scalar(
        select(func.count()).select_from(ExceptionRecord).where(ExceptionRecord.review_status.in_(["PENDING", "UNRESOLVED"]))
    ) or 0

    matched_statuses = {"matched", "matched_fee_difference"}
    total_reconciled_amount = sum(r.expected_amount for r in db_results if r.status in matched_statuses)
    total_unresolved_amount = sum(r.expected_amount for r in db_results if r.status not in matched_statuses)

    elapsed = max(time.perf_counter() - started, 0.001)

    return {
        "Total eligible records": len(eligible),
        "Correctly reconciled records": correct_reconciled,
        "Ground-Truth Match Rate": round(correct_reconciled / max(len(eligible), 1) * 100, 2),
        "Exception Precision": round(precision * 100, 2),
        "Exception Recall": round(recall * 100, 2),
        "F1 Score": round(f1 * 100, 2),
        "False Positive Rate": round(false_positive / max(false_positive + true_negative, 1) * 100, 2),
        "Auto-Reconciliation Rate": round(sum(1 for item in db_results if item.auto_reconciled) / max(total, 1) * 100, 2),
        "Manual Review Rate": round(sum(1 for item in db_exceptions if item.human_review_required) / max(total, 1) * 100, 2),
        "Unresolved Exception Count": unresolved_exceptions,
        "Total Reconciled Amount": round(total_reconciled_amount, 2),
        "Total Unresolved Amount": round(total_unresolved_amount, 2),
        "Processing Time": round(elapsed, 4),
        "Records Per Second": round(total / elapsed, 2) if elapsed > 0 else 0.0,
        # Keep old/additional keys for safety and reports
        "total_ground_truth_records": len(truth_by_tx),
        "total_results": total,
        "duplicate_test_rows": duplicate_test_rows,
        "true_exceptions": true_exceptions,
        "detected_exceptions": len(exceptions),
        "unresolved_exceptions": unresolved_exceptions,
        "true_positive": true_positive,
        "false_positive": false_positive,
        "false_negative": false_negative,
    }

