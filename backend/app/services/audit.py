import json
from typing import Any

from sqlalchemy.orm import Session

from app.models import AdminAuditLog


def write_audit(db: Session, actor_user_id: int | None, action: str, target_user_id: int | None = None,
                reason: str | None = None, details: dict[str, Any] | None = None) -> None:
    """Adds an audit row to the current transaction. The caller commits."""
    db.add(AdminAuditLog(
        actor_user_id=actor_user_id, action=action, target_user_id=target_user_id, reason=reason,
        details=json.dumps(details, ensure_ascii=False, sort_keys=True) if details else None,
    ))
