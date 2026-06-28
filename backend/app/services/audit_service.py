import uuid
from sqlalchemy.orm import Session
from app.models.audit import AuditLog
from typing import Optional, Any, Dict

def log_audit(
    db: Session,
    actor_id: Optional[uuid.UUID],
    action: str,
    entity_type: Optional[str] = None,
    entity_id: Optional[str] = None,
    detail: Optional[str] = None,
    metadata_json: Optional[Dict[str, Any]] = None
) -> AuditLog:
    log_entry = AuditLog(
        actor_id=actor_id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        detail=detail,
        metadata_json=metadata_json
    )
    db.add(log_entry)
    db.commit()
    db.refresh(log_entry)
    return log_entry
