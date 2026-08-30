import csv
import io
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from backend.app.models import BankTransaction, Invoice, Payment, Settlement
from backend.app.services.audit_service import log_event


# ── Required columns per dataset ──────────────────────────────────────────────
# customer_ref is OPTIONAL for payments (not always present in real exports)
REQUIRED_COLUMNS: dict[str, set[str]] = {
    "payments": {
        "transaction_id",
        "invoice_id",
        "customer_name",
        "amount",
        "payment_date",
        "payment_method",
        "status",
    },
    "settlements": {
        "settlement_id",
        "transaction_id",
        "invoice_id",
        "customer_name",
        "amount",
        "fee_amount",
        "settlement_date",
        "bank_reference",
    },
    "invoices": {
        "invoice_id",
        "transaction_id",
        "customer_name",
        "amount",
        "invoice_date",
        "due_date",
    },
    "bank": {
        "bank_id",
        "transaction_id",
        "settlement_id",
        "bank_reference",
        "amount",
        "bank_date",
        "narration",
    },
}

# Optional columns with defaults (won't fail if missing)
OPTIONAL_DEFAULTS: dict[str, dict[str, str]] = {
    "payments": {"customer_ref": "", "invoice_id": "", "status": "CAPTURED"},
    "settlements": {"invoice_id": "", "fee_amount": "0", "bank_reference": ""},
    "invoices": {"transaction_id": "", "due_date": ""},
    "bank": {"settlement_id": "", "narration": ""},
}

MODEL_BY_KIND = {
    "payments": Payment,
    "settlements": Settlement,
    "invoices": Invoice,
    "bank": BankTransaction,
}

ID_COLUMN_BY_KIND = {
    "payments": "transaction_id",
    "settlements": "settlement_id",
    "invoices": "invoice_id",
    "bank": "bank_id",
}

# DB columns each model actually needs
MODEL_COLUMNS: dict[str, set[str]] = {
    "payments": {
        "transaction_id", "invoice_id", "customer_name", "customer_ref",
        "amount", "payment_date", "payment_method", "status",
    },
    "settlements": {
        "settlement_id", "transaction_id", "invoice_id", "customer_name",
        "amount", "fee_amount", "settlement_date", "bank_reference",
    },
    "invoices": {
        "invoice_id", "transaction_id", "customer_name",
        "amount", "invoice_date", "due_date",
    },
    "bank": {
        "bank_id", "transaction_id", "settlement_id",
        "bank_reference", "amount", "bank_date", "narration",
    },
}


@dataclass
class ValidationSummary:
    kind: str
    records: int
    columns: list[str]
    valid_records: int
    invalid_records: int
    duplicate_records: int
    date_range: dict[str, str | None]
    total_amount: float
    errors: list[str]

    def as_dict(self) -> dict:
        return {
            "kind": self.kind,
            "records": self.records,
            "columns": self.columns,
            "valid_records": self.valid_records,
            "invalid_records": self.invalid_records,
            "duplicate_records": self.duplicate_records,
            "date_range": self.date_range,
            "total_amount": round(self.total_amount, 2),
            "errors": self.errors,
        }


def _parse_csv(content: bytes) -> tuple[list[dict], list[str]]:
    """Parse CSV bytes → normalized rows (lowercase stripped keys) + column list."""
    # Try UTF-8 with BOM first, fall back to latin-1
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = content.decode("latin-1")

    if not text.strip():
        raise ValueError("Uploaded CSV is empty.")

    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        raise ValueError("CSV header row is missing.")

    # Normalize column names: strip whitespace and lowercase
    original_fields = list(reader.fieldnames)
    normalized_fields = [f.strip().lower() for f in original_fields]

    rows = []
    for row in reader:
        # Normalize keys in each row to match normalized_fields
        normalized_row: dict[str, str] = {}
        for orig, norm in zip(original_fields, normalized_fields):
            val = row.get(orig, "")
            normalized_row[norm] = (val.strip() if isinstance(val, str) else val or "")
        rows.append(normalized_row)

    return rows, normalized_fields


def _date_columns(kind: str) -> list[str]:
    return {
        "payments": ["payment_date"],
        "settlements": ["settlement_date"],
        "invoices": ["invoice_date", "due_date"],
        "bank": ["bank_date"],
    }[kind]


def _try_parse_date(value: str) -> bool:
    """Return True if value is a valid YYYY-MM-DD date."""
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%Y/%m/%d", "%m/%d/%Y"):
        try:
            datetime.strptime(value, fmt)
            return True
        except ValueError:
            continue
    return False


def _normalize_date(value: str) -> str:
    """Convert various date formats to YYYY-MM-DD."""
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%Y/%m/%d", "%m/%d/%Y"):
        try:
            return datetime.strptime(value, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return value


def validate_rows(kind: str, rows: Iterable[dict], columns: list[str]) -> ValidationSummary:
    required = REQUIRED_COLUMNS[kind]
    col_set = set(columns)
    missing = sorted(required - col_set)
    errors: list[str] = []
    if missing:
        expected = sorted(required)
        errors.append(
            f"Missing required columns: {', '.join(missing)}. "
            f"Expected columns for {kind}: {', '.join(expected)}."
        )

    seen: set[str] = set()
    duplicate_count = 0
    invalid_count = 0
    total_amount = 0.0
    dates: list[str] = []
    id_col = ID_COLUMN_BY_KIND[kind]
    date_cols = _date_columns(kind)
    rows_list = list(rows)

    for index, row in enumerate(rows_list, start=2):
        row_errors = []
        row_id = (row.get(id_col) or "").strip()
        if not row_id:
            row_errors.append(f"row {index}: missing {id_col}")
        elif row_id in seen:
            duplicate_count += 1
        seen.add(row_id)

        try:
            amt_str = (row.get("amount") or "0").replace(",", "")
            amount = float(amt_str)
            if amount < 0:
                row_errors.append(f"row {index}: amount cannot be negative")
            total_amount += max(amount, 0)
        except (ValueError, AttributeError):
            row_errors.append(f"row {index}: invalid amount '{row.get('amount')}'")

        for date_col in date_cols:
            value = (row.get(date_col) or "").strip()
            if value and not _try_parse_date(value):
                row_errors.append(f"row {index}: invalid {date_col} '{value}' (use YYYY-MM-DD)")
            elif value:
                dates.append(_normalize_date(value))

        if row_errors:
            invalid_count += 1
            errors.extend(row_errors[:3])

    if not rows_list:
        errors.append("CSV has no data rows.")

    return ValidationSummary(
        kind=kind,
        records=len(rows_list),
        columns=columns,
        valid_records=max(len(rows_list) - invalid_count, 0),
        invalid_records=invalid_count,
        duplicate_records=duplicate_count,
        date_range={"start": min(dates) if dates else None, "end": max(dates) if dates else None},
        total_amount=total_amount,
        errors=errors[:30],
    )


def import_csv(db: Session, kind: str, content: bytes, replace: bool = True) -> dict:
    if kind not in REQUIRED_COLUMNS:
        raise ValueError(f"Unsupported dataset kind: {kind}")

    rows, columns = _parse_csv(content)
    summary = validate_rows(kind, rows, columns)
    if summary.errors:
        raise ValueError(f"Could not process {kind}. {summary.errors[0]}")

    model = MODEL_BY_KIND[kind]
    if replace:
        from backend.app.models import AIInvestigation, ReviewDecision, ExceptionRecord, ReconciliationResult
        for ref_model in [AIInvestigation, ReviewDecision, ExceptionRecord, ReconciliationResult]:
            db.execute(delete(ref_model))
        db.execute(delete(model))

    defaults = OPTIONAL_DEFAULTS.get(kind, {})
    target_cols = MODEL_COLUMNS[kind]

    for row in rows:
        # Normalize dates in row
        for date_col in _date_columns(kind):
            if row.get(date_col):
                row[date_col] = _normalize_date(row[date_col])

        # Apply optional defaults for missing fields
        for col, default in defaults.items():
            if col not in row or not row[col]:
                row[col] = default

        # Coerce numeric fields
        amt_str = (row.get("amount") or "0").replace(",", "")
        row["amount"] = float(amt_str)
        if kind == "settlements":
            fee_str = (row.get("fee_amount") or "0").replace(",", "")
            row["fee_amount"] = float(fee_str)

        # Build model kwargs — only include columns that exist in both row and model
        kwargs = {col: row[col] for col in target_cols if col in row}
        db.add(model(**kwargs))

    log_event(db, f"{kind}_imported", kind, "batch", f"Imported {len(rows)} {kind} records.")
    db.commit()
    return summary.as_dict()


def import_csv_file(db: Session, kind: str, path: Path, replace: bool = True) -> dict:
    return import_csv(db, kind, path.read_bytes(), replace=replace)


def preview_kind(db: Session, kind: str) -> dict:
    model = MODEL_BY_KIND[kind]
    amount_sum = db.scalar(select(func.coalesce(func.sum(model.amount), 0))) or 0
    count = db.scalar(select(func.count()).select_from(model)) or 0
    sample = db.scalars(select(model).limit(25)).all()
    columns = sorted(REQUIRED_COLUMNS[kind])
    rows = [{col: getattr(item, col, None) for col in columns} for item in sample]
    return {"kind": kind, "records": count, "total_amount": round(amount_sum, 2), "columns": columns, "sample": rows}


def load_demo_dataset(db: Session, data_dir: Path) -> dict:
    summaries = {}
    for kind, filename in [
        ("payments", "payments.csv"),
        ("settlements", "settlements.csv"),
        ("invoices", "invoices.csv"),
        ("bank", "bank.csv"),
    ]:
        summaries[kind] = import_csv_file(db, kind, data_dir / filename, replace=True)
    return summaries
