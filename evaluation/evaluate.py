from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.app.database.session import SessionLocal, init_db
from backend.app.services.evaluation_service import evaluate_against_ground_truth


def main() -> None:
    init_db()
    with SessionLocal() as db:
        report = evaluate_against_ground_truth(db, ROOT / "data" / "demo" / "ground_truth.json")
    
    metrics = [
        "Total eligible records",
        "Correctly reconciled records",
        "Ground-Truth Match Rate",
        "Exception Precision",
        "Exception Recall",
        "F1 Score",
        "False Positive Rate",
        "Auto-Reconciliation Rate",
        "Manual Review Rate",
        "Unresolved Exception Count",
        "Total Reconciled Amount",
        "Total Unresolved Amount",
        "Processing Time",
        "Records Per Second"
    ]
    
    print("ReconcileAI Evaluation Report")
    print("=" * 32)
    for metric in metrics:
        val = report.get(metric)
        if "Amount" in metric:
            print(f"{metric}: INR {val:,.2f}")
        elif "Rate" in metric or "Precision" in metric or "Recall" in metric or "F1" in metric:
            print(f"{metric}: {val}%")
        elif "Time" in metric:
            print(f"{metric}: {val}s")
        else:
            print(f"{metric}: {val}")


if __name__ == "__main__":
    main()
