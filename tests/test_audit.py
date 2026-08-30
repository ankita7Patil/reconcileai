from backend.app.models import AuditLog, Payment
from backend.app.services.reconciliation_service import ReconciliationService
from backend.app.services.ingestion_service import import_csv

def test_audit_logs_creation(db, client):
    # 1. Test import logs
    csv_data = b"transaction_id,invoice_id,customer_name,customer_ref,amount,payment_date,payment_method,status\nTXN_AUDIT_1,INV_AUDIT_1,Audit Corp,CUST_AUD,100.00,2026-08-30,UPI,CAPTURED\n"
    import_csv(db, "payments", csv_data, replace=True)
    
    import_log = db.query(AuditLog).filter_by(action="payments_imported").first()
    assert import_log is not None
    assert "Imported" in import_log.details
    
    # 2. Test reconciliation starting & matching/exception log
    service = ReconciliationService()
    service.run(db, investigate=False)
    
    start_log = db.query(AuditLog).filter_by(action="reconciliation_started").first()
    assert start_log is not None
    
    comp_log = db.query(AuditLog).filter_by(action="reconciliation_completed").first()
    assert comp_log is not None
    
    # 3. Test export log via api client
    response = client.get("/api/export/reconciliation")
    assert response.status_code == 200
    
    export_log = db.query(AuditLog).filter_by(action="export_generated").first()
    assert export_log is not None
    assert "csv" in export_log.entity_id
