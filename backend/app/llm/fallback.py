def deterministic_investigation(exception: dict) -> dict:
    etype = exception.get("exception_type", "unknown")
    tx = exception.get("transaction_id", "unknown")
    expected = float(exception.get("expected_amount") or 0)
    actual = float(exception.get("actual_amount") or 0)
    diff = round(expected - actual, 2)
    evidence = exception.get("evidence", "")

    messages = {
        "amount_mismatch": (
            f"Transaction {tx} has a payment amount of INR {expected:.2f} but the matched settlement/bank amount is INR {actual:.2f}.",
            "Review the settlement source and confirm whether a correction or refund entry is missing.",
        ),
        "missing_settlement": (
            f"Transaction {tx} has a captured payment but no settlement record was found in the loaded dataset.",
            "Wait for the settlement file if the payment is recent; otherwise escalate to payment operations.",
        ),
        "duplicate_transaction": (
            f"Multiple payment records use transaction reference {tx}.",
            "Block automatic reconciliation and review duplicate capture or duplicated import.",
        ),
        "delayed_settlement": (
            f"Transaction {tx} settled outside the configured three-day settlement window.",
            "Reconcile only after confirming settlement delay reason and SLA impact.",
        ),
        "fee_difference": (
            f"Transaction {tx} has a settlement difference of INR {diff:.2f}, matching the recorded fee evidence.",
            "Reconcile with fee adjustment.",
        ),
        "unknown_transaction": (
            f"A settlement or bank record references {tx}, but no matching payment was found.",
            "Investigate source system ownership before booking revenue.",
        ),
        "multiple_possible_matches": (
            f"Transaction {tx} has multiple plausible candidate records.",
            "Keep in manual review and choose the supported record pair.",
        ),
        "partial_settlement": (
            f"Transaction {tx} appears to have only a partial settlement.",
            "Keep unresolved until remaining settlement arrives or a split settlement is confirmed.",
        ),
    }

    analysis, action = messages.get(
        etype,
        (
            "Insufficient evidence to determine the cause.",
            "Requires manual review.",
        ),
    )
    confidence = float(exception.get("confidence") or 0.65)
    human_review = confidence < 0.9 or etype not in {"fee_difference"}
    return {
        "provider": "fallback",
        "analysis": analysis + " AI provider unavailable — deterministic fallback used.",
        "evidence": evidence,
        "reasoning": "The conclusion is derived only from loaded structured records, configured thresholds, and deterministic matching evidence.",
        "confidence": confidence,
        "recommended_action": action,
        "human_review_required": human_review,
    }
