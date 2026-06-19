from sqlalchemy.orm import Session

import models


def log_action(db: Session, user: models.User, action: str, resource_type: str, resource_id=None, detail: str = ""):
    entry = models.AuditLog(
        user_id=user.id if user else None,
        username=user.username if user else "",
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        detail=detail,
    )
    db.add(entry)
    db.commit()
