from backend.app.llm.provider import FinanceLLMProvider
from backend.app.llm.fallback import deterministic_investigation

def test_ai_fallback_provider_unavailable():
    provider = FinanceLLMProvider()
    assert not provider.available  # No keys configured in test settings
    
    exception_payload = {
        "transaction_id": "TXN_TEST_1",
        "exception_type": "amount_mismatch",
        "expected_amount": 1000.0,
        "actual_amount": 900.0,
        "difference": 100.0,
        "evidence": "100 INR difference",
        "confidence": 0.85
    }
    
    res = provider.investigate(exception_payload)
    assert res["provider"] == "fallback"
    assert "AI provider unavailable — deterministic fallback used." in res["analysis"]
    assert "Test Corp" not in res["analysis"]  # No invented info
    assert res["confidence"] == 0.85

def test_ai_fallback_insufficient_evidence():
    exception_payload = {
        "transaction_id": "TXN_UNKNOWN",
        "exception_type": "completely_unknown_exception_type",
        "expected_amount": 0.0,
        "actual_amount": 0.0,
        "difference": 0.0,
        "evidence": "",
        "confidence": 0.50
    }
    
    res = deterministic_investigation(exception_payload)
    assert "Insufficient evidence to determine the cause." in res["analysis"]
