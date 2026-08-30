from sqlalchemy.orm import Session

from backend.app.models import AuditLog


def log_event(
    db: Session,
    action: str,
    entity_type: str,
    entity_id: str,
    details: str,
    actor: str = "system",
) -> AuditLog:
    item = AuditLog(
        actor=actor,
        action=action,
        entity_type=entity_type,
        entity_id=str(entity_id),
        details=details,
    )
    db.add(item)
    db.flush()
    return item
