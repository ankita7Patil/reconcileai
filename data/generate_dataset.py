import csv
import json
import random
from datetime import date, timedelta
from pathlib import Path


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "demo"
RNG = random.Random(20260823)


MERCHANTS = [
    "Aarav Retail Pvt Ltd",
    "Namma Grocers",
    "Kaveri Textiles",
    "Mumbai Cloud Kitchen",
    "Jaipur Handicrafts",
    "Pune Fitness Studio",
    "Bengaluru SaaS Works",
    "Kochi Spice Mart",
    "Delhi Electronics Hub",
    "Ahmedabad Pharma Traders",
    "Chennai Learning Centre",
    "Indore Auto Parts",
]
METHODS = ["UPI", "CARD", "NETBANKING", "WALLET"]


def money(min_value: int = 500, max_value: int = 75000) -> float:
    return float(RNG.randrange(min_value, max_value, 50))


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def category_for(index: int) -> str:
    if index <= 380:
        return "clean"
    if index <= 415:
        return "amount_mismatch"
    if index <= 435:
        return "missing_settlement"
    if index <= 450:
        return "duplicate_transaction"
    if index <= 465:
        return "delayed_settlement"
    if index <= 480:
        return "fee_difference"
    if index <= 490:
        return "multiple_possible_matches"
    return "partial_settlement"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    payments: list[dict] = []
    settlements: list[dict] = []
    invoices: list[dict] = []
    bank: list[dict] = []
    truth: dict[str, dict] = {}
    start = date(2026, 7, 1)

    for index in range(1, 501):
        category = category_for(index)
        tx = f"TXN{1000 + index}"
        inv = f"INV{6000 + index}"
        customer = RNG.choice(MERCHANTS)
        customer_ref = f"CUST{RNG.randrange(100, 999)}"
        amount = money()
        payment_date = start + timedelta(days=RNG.randrange(0, 35))
        settlement_date = payment_date + timedelta(days=RNG.choice([1, 1, 2]))
        method = RNG.choice(METHODS)
        payments.append(
            {
                "transaction_id": tx,
                "invoice_id": inv,
                "customer_name": customer,
                "customer_ref": customer_ref,
                "amount": f"{amount:.2f}",
                "payment_date": payment_date.isoformat(),
                "payment_method": method,
                "status": "CAPTURED",
            }
        )
        invoices.append(
            {
                "invoice_id": inv,
                "transaction_id": tx,
                "customer_name": customer,
                "amount": f"{amount:.2f}",
                "invoice_date": (payment_date - timedelta(days=RNG.randrange(0, 4))).isoformat(),
                "due_date": (payment_date + timedelta(days=7)).isoformat(),
            }
        )

        settlement_amount = amount
        fee = 0.0
        settlement_tx = tx
        expected_status = "matched"
        exception_type = "none"
        eligible = True
        add_settlement = category != "missing_settlement"
        extra_ambiguous = False

        if category == "amount_mismatch":
            settlement_amount = amount - RNG.choice([125, 250, 500, 750])
            expected_status = "amount_mismatch"
            exception_type = "amount_mismatch"
        elif category == "missing_settlement":
            expected_status = "missing_settlement"
            exception_type = "missing_settlement"
            eligible = False
        elif category == "duplicate_transaction":
            duplicate = dict(payments[-1])
            duplicate["customer_ref"] = customer_ref + "D"
            payments.append(duplicate)
            expected_status = "duplicate_transaction"
            exception_type = "duplicate_transaction"
            eligible = False
        elif category == "delayed_settlement":
            settlement_date = payment_date + timedelta(days=RNG.randrange(5, 9))
            expected_status = "delayed_settlement"
            exception_type = "delayed_settlement"
        elif category == "fee_difference":
            fee = round(max(10, amount * 0.021), 2)
            settlement_amount = round(amount - fee, 2)
            expected_status = "fee_difference"
            exception_type = "fee_difference"
        elif category == "multiple_possible_matches":
            settlement_tx = f"ALT{tx}"
            expected_status = "multiple_possible_matches"
            exception_type = "multiple_possible_matches"
            extra_ambiguous = True
        elif category == "partial_settlement":
            settlement_amount = round(amount * RNG.choice([0.45, 0.5, 0.65]), 2)
            expected_status = "partial_settlement"
            exception_type = "partial_settlement"

        if add_settlement:
            settlement_id = f"SET{8000 + len(settlements) + 1}"
            bank_reference = f"UTR{202607000000 + len(bank) + 1}"
            settlements.append(
                {
                    "settlement_id": settlement_id,
                    "transaction_id": settlement_tx,
                    "invoice_id": inv if category != "multiple_possible_matches" else f"ALT{inv}",
                    "customer_name": customer,
                    "amount": f"{settlement_amount:.2f}",
                    "fee_amount": f"{fee:.2f}",
                    "settlement_date": settlement_date.isoformat(),
                    "bank_reference": bank_reference,
                }
            )
            bank.append(
                {
                    "bank_id": f"BANK{9000 + len(bank) + 1}",
                    "transaction_id": settlement_tx,
                    "settlement_id": settlement_id,
                    "bank_reference": bank_reference,
                    "amount": f"{settlement_amount:.2f}",
                    "bank_date": settlement_date.isoformat(),
                    "narration": f"Settlement credit for {settlement_tx}",
                }
            )
            if extra_ambiguous:
                alt_settlement_id = f"SET{8000 + len(settlements) + 1}"
                alt_ref = f"UTR{202607000000 + len(bank) + 1}"
                settlements.append(
                    {
                        "settlement_id": alt_settlement_id,
                        "transaction_id": f"ALT2{tx}",
                        "invoice_id": f"ALT2{inv}",
                        "customer_name": customer,
                        "amount": f"{settlement_amount:.2f}",
                        "fee_amount": "0.00",
                        "settlement_date": (payment_date + timedelta(days=2)).isoformat(),
                        "bank_reference": alt_ref,
                    }
                )
                bank.append(
                    {
                        "bank_id": f"BANK{9000 + len(bank) + 1}",
                        "transaction_id": f"ALT2{tx}",
                        "settlement_id": alt_settlement_id,
                        "bank_reference": alt_ref,
                        "amount": f"{settlement_amount:.2f}",
                        "bank_date": (payment_date + timedelta(days=2)).isoformat(),
                        "narration": f"Ambiguous settlement credit for {tx}",
                    }
                )

        truth[tx] = {
            "expected_status": expected_status,
            "exception_type": exception_type,
            "eligible": eligible,
            "category": category,
        }

    for unknown in range(1, 11):
        amount = money()
        tx = f"UNKNOWN{unknown:03d}"
        settlement_id = f"SET{8000 + len(settlements) + 1}"
        bank_reference = f"UTR{202607000000 + len(bank) + 1}"
        day = start + timedelta(days=RNG.randrange(0, 35))
        settlements.append(
            {
                "settlement_id": settlement_id,
                "transaction_id": tx,
                "invoice_id": f"INVUNKNOWN{unknown:03d}",
                "customer_name": RNG.choice(MERCHANTS),
                "amount": f"{amount:.2f}",
                "fee_amount": "0.00",
                "settlement_date": day.isoformat(),
                "bank_reference": bank_reference,
            }
        )
        bank.append(
            {
                "bank_id": f"BANK{9000 + len(bank) + 1}",
                "transaction_id": tx,
                "settlement_id": settlement_id,
                "bank_reference": bank_reference,
                "amount": f"{amount:.2f}",
                "bank_date": day.isoformat(),
                "narration": f"Unknown settlement credit for {tx}",
            }
        )
        truth[tx] = {
            "expected_status": "unknown_transaction",
            "exception_type": "unknown_transaction",
            "eligible": False,
            "category": "unknown_transaction",
        }

    write_csv(
        OUT / "payments.csv",
        payments,
        ["transaction_id", "invoice_id", "customer_name", "customer_ref", "amount", "payment_date", "payment_method", "status"],
    )
    write_csv(
        OUT / "settlements.csv",
        settlements,
        ["settlement_id", "transaction_id", "invoice_id", "customer_name", "amount", "fee_amount", "settlement_date", "bank_reference"],
    )
    write_csv(
        OUT / "invoices.csv",
        invoices,
        ["invoice_id", "transaction_id", "customer_name", "amount", "invoice_date", "due_date"],
    )
    write_csv(
        OUT / "bank.csv",
        bank,
        ["bank_id", "transaction_id", "settlement_id", "bank_reference", "amount", "bank_date", "narration"],
    )
    (OUT / "ground_truth.json").write_text(
        json.dumps(
            {
                "generated_at": date.today().isoformat(),
                "description": "Controlled synthetic finance reconciliation dataset for ReconcileAI.",
                "records": truth,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Generated {len(payments)} payments, {len(settlements)} settlements, {len(invoices)} invoices, {len(bank)} bank records in {OUT}.")


if __name__ == "__main__":
    main()
