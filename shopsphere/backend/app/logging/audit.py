import logging
from decimal import Decimal

audit_logger = logging.getLogger("shopsphere.audit")


def _json_safe(value):
    """Recursively converts Decimal (common from Marshmallow-parsed request
    data) to float so it survives JSON serialization into the JSONB
    `details` column. dict/list are walked; everything else passes through."""
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, dict):
        return {k: _json_safe(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_json_safe(v) for v in value]
    return value


def log_action(actor_id: str, action: str, target: str = None, details: dict = None):
    """
    Call from a service after a state-changing admin action, e.g.:
        log_action(admin.id, "product.update", target=product.id, details={"status": "published"})
    """
    audit_logger.info("actor=%s action=%s target=%s details=%s", actor_id, action, target, details or {})


def record_activity(actor_user_id: str, action: str, target_type: str = None, target_id: str = None,
                     details: dict = None):
    """
    Writes to both the real-time log stream (log_action, above) AND a
    persisted ActivityLog row the admin dashboard can query later — done
    together from one call site so they never drift out of sync.
    """
    details = _json_safe(details)
    log_action(actor_user_id, action, target=target_id, details=details)

    from app.extensions import db
    from app.models.activity_log import ActivityLog

    entry = ActivityLog(
        actor_user_id=actor_user_id,
        action=action,
        target_type=target_type,
        target_id=target_id,
        details=details,
    )
    db.session.add(entry)
    db.session.commit()
