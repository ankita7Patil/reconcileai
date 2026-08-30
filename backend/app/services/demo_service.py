from pathlib import Path

from sqlalchemy.orm import Session

from backend.app.services.ingestion_service import load_demo_dataset
from backend.app.services.reconciliation_service import ReconciliationService


def run_full_demo(db: Session, data_dir: Path) -> dict:
    summaries = load_demo_dataset(db, data_dir)
    reconciliation = ReconciliationService().run(db, investigate=True)
    return {"loaded": summaries, "reconciliation": reconciliation}
