import logging
import os


def setup_logging(app):
    """
    Three named loggers so audit trail and request logs never get mixed into
    generic app logs: 'shopsphere.app' (general), 'shopsphere.requests'
    (every request, see middleware/request_logger.py), 'shopsphere.audit'
    (admin actions — who changed what).

    Writes to console always; add file/JSON handlers here when deploying
    behind a log aggregator instead of changing call sites elsewhere.
    """
    log_level = logging.DEBUG if app.debug else logging.INFO

    formatter = logging.Formatter("[%(asctime)s] %(levelname)s in %(name)s: %(message)s")
    handler = logging.StreamHandler()
    handler.setFormatter(formatter)

    for name in ("shopsphere.app", "shopsphere.requests", "shopsphere.audit"):
        logger = logging.getLogger(name)
        logger.setLevel(log_level)
        logger.addHandler(handler)
        logger.propagate = False

    app.logger.setLevel(log_level)
